"""MCP server for the daf-jev toolkit.

Exposes the TypeSafe Jev (System One) client and decision toolkit as MCP
tools over the official SDK (:mod:`mcp.server.fastmcp`). Every tool
returns a JSON-safe dict/list/float/str; every tool but
``jev_posteriors_load`` (sidecar ingest, no API call) and
``jev_reask_plan`` (posteriors sidecar re-ask plan, no API call) takes
an optional ``provider`` argument (default ``jev``) validated against
``daf_jev.providers``; keys, base URL and default model resolve once
per call via :func:`daf_jev.config.load_settings` for that provider (a
missing API key raises ``ValueError``, which MCP surfaces as a tool
error). Client,
compose and evaluate modules are imported lazily inside the tools,
mirroring :mod:`daf_jev.cli`; question inputs normalize through the shared
:mod:`daf_jev.questions` module, and scientific result/error records through
:mod:`daf_jev._records`. Docs verification and posteriors sidecar ingest
retain their shared domain implementations.

Safeguards for the inter-agent surface: API-calling tools are disabled by
default and require an explicit operator opt-in
(``DAF_JEV_MCP_ALLOW_PAID_EGRESS=1``), with bounded states, questions,
request bytes, concurrency and billed calls. Local-file tools accept only
regular files under the repository root unless the operator authorizes
additional roots through ``DAF_JEV_MCP_ALLOWED_ROOTS``; symlinks and
traversal outside the allowed roots are refused.

Run with ``daf-jev serve`` (stdio transport, the default and only
supported transport).
"""

from __future__ import annotations

import dataclasses
import json
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Any, Literal
from urllib.parse import urlparse

from mcp.server.fastmcp import FastMCP

from daf_jev import config
from daf_jev._json import strict_json_loads
from daf_jev._records import (
    error_record,
    posteriors_record,
    reask_record,
    response_record,
)
from daf_jev._types import JSONContent, Question
from daf_jev.bayesnet_posteriors import load_posteriors
from daf_jev.docs_verify import DEFAULT_MANIFEST, verify_manifest
from daf_jev.questions import question_from_value
from daf_jev.reask import reask_plan

__all__ = [
    "build_server",
    "jev_ask",
    "jev_composite_score",
    "jev_confidence_gate",
    "jev_docs_verify",
    "jev_evaluate",
    "jev_models",
    "jev_posteriors_load",
    "jev_reask_plan",
    "jev_tiered_gate",
    "main",
]

_INSTRUCTIONS = (
    "daf-jev: a modular, composable client and decision toolkit for the "
    "TypeSafe Jev (System One) API. Use jev_ask to ask named questions "
    "(noul / choice / score) about a state in a single call, jev_evaluate "
    "to run a fixed question set over many states concurrently, and "
    "jev_models to list or pick models. Deterministic decision helpers "
    "(jev_composite_score, jev_confidence_gate, jev_tiered_gate) combine "
    "answers locally with no API call. jev_docs_verify checks the "
    "docs/reference snapshot against its manifest; the jev://docs/snapshot "
    "resource summarizes it. Question specs follow the daf-jev CLI grammar "
    "(noul:<instructions>, choice:<instructions>:k=desc,..., "
    "score:<instructions>:l1,l2,...) or native "
    "{type, instructions, criteria} dicts. API-calling tools are disabled "
    "unless the operator sets DAF_JEV_MCP_ALLOW_PAID_EGRESS=1 and are "
    "bounded in states, payload, concurrency and billed calls. Local-file "
    "tools are confined to the repository root unless the operator sets "
    "DAF_JEV_MCP_ALLOWED_ROOTS."
)


# ------------------------------------------------------------------ helpers

_REPO_ROOT = Path(__file__).resolve().parents[2]
_PAID_EGRESS_ENV = "DAF_JEV_MCP_ALLOW_PAID_EGRESS"
_ALLOWED_PROVIDERS_ENV = "DAF_JEV_MCP_ALLOWED_PROVIDERS"
_ALLOWED_ROOTS_ENV = "DAF_JEV_MCP_ALLOWED_ROOTS"
_MAX_STATES_ENV = "DAF_JEV_MCP_MAX_STATES"
_MAX_CONCURRENCY_ENV = "DAF_JEV_MCP_MAX_CONCURRENCY"
_MAX_REQUEST_BYTES_ENV = "DAF_JEV_MCP_MAX_REQUEST_BYTES"
_MAX_BILLED_CALLS_ENV = "DAF_JEV_MCP_MAX_BILLED_CALLS"

_DEFAULT_MAX_STATES = 32
_HARD_MAX_STATES = 256
_DEFAULT_MAX_CONCURRENCY = 8
_HARD_MAX_CONCURRENCY = 32
_DEFAULT_MAX_REQUEST_BYTES = 128 * 1024
_HARD_MAX_REQUEST_BYTES = 16 * 1024 * 1024
_DEFAULT_MAX_BILLED_CALLS = 100
_HARD_MAX_BILLED_CALLS = 10_000
_MAX_QUESTIONS = 64
_MAX_FILE_BYTES = 16 * 1024 * 1024

_BILLED_CALLS_USED = 0


def _env_setting(name: str) -> str | None:
    """Read an operator setting with the repository's env > .env precedence."""
    raw = os.environ.get(name)
    if raw is not None and raw.strip():
        return raw.strip()
    value = config.load_dotenv().get(name)
    if value is not None and value.strip():
        return value.strip()
    return None


def _bounded_int_setting(name: str, default: int, maximum: int) -> int:
    raw = _env_setting(name)
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer, got {raw!r}") from exc
    if value < 1 or value > maximum:
        raise ValueError(f"{name} must be between 1 and {maximum}, got {value}")
    return value


def _require_paid_egress_enabled(tool: str) -> None:
    if _env_setting(_PAID_EGRESS_ENV) != "1":
        raise ValueError(
            f"MCP API egress is disabled by default for {tool}; set "
            f"{_PAID_EGRESS_ENV}=1 in the server environment to explicitly "
            "authorize external provider calls"
        )


def _validate_mcp_provider(provider: str) -> str:
    """Validate the provider key and apply the optional MCP allowlist."""
    key = _validate_provider(provider)
    allowlist = _env_setting(_ALLOWED_PROVIDERS_ENV)
    if allowlist is not None:
        allowed = {
            item.strip().lower() for item in allowlist.split(",") if item.strip()
        }
        if key not in allowed:
            raise ValueError(
                f"provider {key!r} is not allowed by {_ALLOWED_PROVIDERS_ENV}; "
                f"allowed: {', '.join(sorted(allowed))}"
            )
    return key


def _require_allowed_base_url(settings: config.Settings, tool: str) -> None:
    parsed = urlparse(settings.base_url)
    host = (parsed.hostname or "").lower()
    loopback = host in {"localhost", "127.0.0.1", "::1"}
    if parsed.scheme == "https" and host:
        return
    if parsed.scheme == "http" and loopback:
        return
    raise ValueError(
        f"{tool}: base URL {settings.base_url!r} must use https or loopback http; "
        "refusing MCP external egress to this endpoint"
    )


def _json_bytes(value: Any, field: str) -> int:
    try:
        encoded = json.dumps(
            value, ensure_ascii=False, separators=(",", ":"), allow_nan=False
        )
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be finite JSON-serializable data: {exc}") from exc
    return len(encoded.encode("utf-8"))


def _check_request_size(fields: Mapping[str, Any]) -> None:
    limit = _bounded_int_setting(
        _MAX_REQUEST_BYTES_ENV, _DEFAULT_MAX_REQUEST_BYTES, _HARD_MAX_REQUEST_BYTES
    )
    total = sum(_json_bytes(value, name) for name, value in fields.items())
    if total > limit:
        raise ValueError(
            f"MCP request payload is {total} bytes; limit is {limit} "
            f"({_MAX_REQUEST_BYTES_ENV})"
        )


def _check_question_count(questions: dict[str, Any]) -> None:
    if len(questions) > _MAX_QUESTIONS:
        raise ValueError(
            f"MCP question set has {len(questions)} questions; limit is {_MAX_QUESTIONS}"
        )


def _reserve_billed_calls(count: int) -> None:
    global _BILLED_CALLS_USED
    if count <= 0:
        return
    budget = _bounded_int_setting(
        _MAX_BILLED_CALLS_ENV, _DEFAULT_MAX_BILLED_CALLS, _HARD_MAX_BILLED_CALLS
    )
    if _BILLED_CALLS_USED + count > budget:
        raise ValueError(
            f"MCP billed-call budget exceeded: {_BILLED_CALLS_USED} used + "
            f"{count} requested > {budget} ({_MAX_BILLED_CALLS_ENV}); restart the "
            "server or raise the configured limit"
        )
    _BILLED_CALLS_USED += count


def _allowed_roots() -> tuple[Path, ...]:
    raw = _env_setting(_ALLOWED_ROOTS_ENV)
    if raw is None:
        return (_REPO_ROOT.resolve(),)
    roots: list[Path] = []
    for part in raw.split(os.pathsep):
        candidate = part.strip()
        if not candidate:
            continue
        try:
            root = Path(candidate).expanduser().resolve(strict=True)
        except OSError as exc:
            raise ValueError(
                f"{_ALLOWED_ROOTS_ENV} entry {candidate!r} does not resolve: {exc}"
            ) from exc
        if not root.is_dir():
            raise ValueError(f"{_ALLOWED_ROOTS_ENV} entry {candidate!r} is not a directory")
        roots.append(root)
    if not roots:
        raise ValueError(f"{_ALLOWED_ROOTS_ENV} is set but has no usable roots")
    return tuple(roots)


def _confined_path(value: str, field: str) -> Path:
    """Require a non-symlink regular file inside an operator-allowed root."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty path string")
    raw = Path(value).expanduser()
    if raw.is_symlink():
        raise ValueError(f"{field} must not be a symlink: {value}")
    try:
        resolved = raw.resolve(strict=False)
    except OSError as exc:
        raise ValueError(f"{field} cannot be resolved: {exc}") from exc
    roots = _allowed_roots()
    if not any(resolved == root or resolved.is_relative_to(root) for root in roots):
        allowed = ", ".join(str(root) for root in roots)
        raise ValueError(
            f"{field} {value!r} is outside the allowed MCP roots [{allowed}]; "
            f"set {_ALLOWED_ROOTS_ENV} to authorize an additional root"
        )
    if resolved.exists():
        if not resolved.is_file():
            raise ValueError(f"{field} must be a regular file: {value}")
        size = resolved.stat().st_size
        if size > _MAX_FILE_BYTES:
            raise ValueError(
                f"{field} is {size} bytes; MCP file limit is {_MAX_FILE_BYTES}"
            )
    return raw


def _require_api_key(provider: str = "jev") -> config.Settings:
    """Resolve settings for ``provider``; raise ``ValueError`` when no API
    key is available."""
    settings = config.load_settings(provider=provider)
    if settings.api_key is None:
        from daf_jev.providers import get_provider

        spec = get_provider(provider)
        fallback = (
            f" (or {spec.api_key_vars[1]})" if len(spec.api_key_vars) > 1 else ""
        )
        raise ValueError(
            f"No API key found: set {spec.api_key_vars[0]}{fallback} so "
            f"daf-jev can reach the {spec.display_name} API"
        )
    return settings


def _validate_provider(provider: str) -> str:
    """Validate ``provider`` against the registry; return the canonical key.

    Raises ``ValueError`` listing the available keys for an unknown
    provider (MCP surfaces it as a JSON-safe tool error).
    """
    from daf_jev.providers import get_provider

    return get_provider(provider).key


def _questions_from_mapping(questions: dict[str, Any]) -> dict[str, Question]:
    return {
        str(qid): question_from_value(
            spec, context=f"question {str(qid)!r}"
        )
        for qid, spec in questions.items()
    }


# -------------------------------------------------------------------- tools


async def jev_ask(
    state: JSONContent,
    questions: dict[str, str | dict],
    model: str | None = None,
    provider: str = "jev",
) -> dict:
    """Ask named questions about one state in a single API call.

    ``questions`` maps question id to either a CLI ask-spec string
    (``noul:<instructions>``, ``choice:<instructions>:k=desc,...``,
    ``score:<instructions>:l1,l2,...``) or a native
    ``{type, instructions, criteria}`` dict. Returns
    ``{model, answers: {id: answer dict with type}, usage, request_id}``;
    ``request_id`` is omitted when the API did not return one.
    ``provider`` selects the registered API provider (default ``jev``).
    Requires the explicit MCP paid-egress opt-in and a bounded payload.
    """
    provider = _validate_mcp_provider(provider)
    questions_obj = _questions_from_mapping(questions)
    _check_question_count(questions)
    _check_request_size({"state": state, "questions": questions})
    _require_paid_egress_enabled("jev_ask")
    settings = _require_api_key(provider)
    _require_allowed_base_url(settings, "jev_ask")
    _reserve_billed_calls(1)
    from daf_jev.client import open_async_client

    async with open_async_client(
        provider=provider,
        api_key=settings.api_key,
        base_url=settings.base_url,
        model=settings.model,
        timeout=settings.timeout,
    ) as client:
        response = await client.ask(state, questions_obj, model=model)

    return response_record(response)


async def jev_evaluate(
    states: list[str | dict],
    questions: dict[str, str | dict],
    concurrency: int = 4,
    model: str | None = None,
    provider: str = "jev",
) -> dict:
    """Evaluate a fixed question set over many states, concurrently.

    Returns the aggregate summary only (no per-state records):
    ``{n_states, n_errors, total_input_tokens, total_output_tokens,
    mean_latency_s, p95_latency_s, questions}``. Raises ``ValueError``
    on an empty ``states`` list or a state that is neither a string nor
    a JSON object/array. The MCP surface additionally requires the paid
    egress opt-in and applies bounded state count, concurrency, payload
    size and billed-call budget.
    ``provider`` selects the registered API provider (default ``jev``).
    """
    provider = _validate_mcp_provider(provider)
    if not states:
        raise ValueError("states must be a non-empty list of states to evaluate")
    questions_obj = _questions_from_mapping(questions)
    # Evaluator accepts bare str states only; object/array states must be
    # (state_id, state) tuples. Mirror its state_0000-style id assignment.
    items: list[tuple[str, JSONContent]] = []
    for index, state in enumerate(states):
        if not isinstance(state, (str, dict, list)):
            raise ValueError(
                f"states[{index}] must be a string or a JSON object/array, "
                f"got {type(state).__name__}"
            )
        items.append((f"state_{index:04d}", state))
    _check_question_count(questions)
    max_states = _bounded_int_setting(
        _MAX_STATES_ENV, _DEFAULT_MAX_STATES, _HARD_MAX_STATES
    )
    if len(states) > max_states:
        raise ValueError(
            f"MCP jev_evaluate accepts at most {max_states} states; got {len(states)} "
            f"({_MAX_STATES_ENV})"
        )
    max_concurrency = _bounded_int_setting(
        _MAX_CONCURRENCY_ENV, _DEFAULT_MAX_CONCURRENCY, _HARD_MAX_CONCURRENCY
    )
    if isinstance(concurrency, bool) or not isinstance(concurrency, int) or not (
        1 <= concurrency <= max_concurrency
    ):
        raise ValueError(
            f"concurrency must be an integer between 1 and {max_concurrency} "
            f"({_MAX_CONCURRENCY_ENV}), got {concurrency!r}"
        )
    _check_request_size({"states": states, "questions": questions})
    _require_paid_egress_enabled("jev_evaluate")
    settings = _require_api_key(provider)
    _require_allowed_base_url(settings, "jev_evaluate")
    _reserve_billed_calls(len(states))
    from daf_jev.client import open_async_client
    from daf_jev.evaluate import Evaluator

    # Drive the Evaluator's public async entry point (asyncio.Semaphore
    # over AsyncJevClient) directly on the serving loop, like jev_ask, so a
    # long batch never blocks the other tools. evaluate_async() closes the
    # client session when the batch completes; the async-with below only
    # covers error paths.
    async with open_async_client(
        provider=provider,
        api_key=settings.api_key,
        base_url=settings.base_url,
        model=settings.model,
        timeout=settings.timeout,
    ) as client:
        evaluator = Evaluator(
            client,
            questions_obj,
            concurrency=concurrency,
            model=model,
        )
        records = await evaluator.evaluate_async(items)
        return evaluator.summary(records)


async def jev_models(
    pick: Literal["latest", "first", "last"] | None = None,
    contains: str | None = None,
    provider: str = "jev",
) -> list[dict]:
    """List available model cards as dicts.

    When ``pick`` (``latest`` | ``first`` | ``last``) or ``contains``
    (case-insensitive substring filter on the model name; the empty
    string is no filter) is given, one card is selected via
    :func:`daf_jev.models.pick_model` and returned as a single-element
    list. Raises ``ValueError`` when nothing matches. Requires the
    explicit MCP paid-egress opt-in because it performs external network
    egress.
    ``provider`` selects the registered API provider (default ``jev``).
    """
    provider = _validate_mcp_provider(provider)
    _require_paid_egress_enabled("jev_models")
    settings = _require_api_key(provider)
    _require_allowed_base_url(settings, "jev_models")
    from daf_jev.client import open_async_client

    async with open_async_client(
        provider=provider,
        api_key=settings.api_key,
        base_url=settings.base_url,
        model=settings.model,
        timeout=settings.timeout,
    ) as client:
        cards = await client.models()

    if pick is not None or contains:
        from daf_jev.models import pick_model

        card = pick_model(cards, contains=contains, prefer=pick or "latest")
        return [dataclasses.asdict(card)]
    return [dataclasses.asdict(card) for card in cards]


async def jev_composite_score(
    probabilities: dict[str, float],
    weights: list[float] | None = None,
    provider: str = "jev",
) -> float:
    """Expected value of a score distribution over its level indices.

    ``probabilities`` maps level index (as a string) to probability. With
    ``weights`` (one per level, positional order matching the sorted level
    indices) the distribution is re-weighted as in
    :func:`daf_jev.compose.composite_score`. Requires at least 2 levels;
    probabilities must be finite and non-negative and keys integer level
    indices (ValueError otherwise).
    ``provider`` is validated against the registry; local math is
    provider-agnostic.
    """
    _validate_provider(provider)
    from daf_jev._types import ScoreAnswer
    from daf_jev.compose import composite_score

    if len(probabilities) < 2:
        raise ValueError(
            f"probabilities must cover at least 2 levels, got "
            f"{len(probabilities)}"
        )
    try:
        probs = {str(int(key)): float(value) for key, value in probabilities.items()}
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"probabilities keys must be level indices and values numbers: {exc}"
        ) from exc
    indices = sorted(int(key) for key in probs)
    answer = ScoreAnswer(
        score=0.0,
        legend={str(index): str(index) for index in indices},
        probabilities=probs,
        confidence=0.0,
    )
    return composite_score(answer, weights=weights)


async def jev_confidence_gate(
    choice: str,
    confidence: float,
    threshold: float,
    below: str = "review",
    provider: str = "jev",
) -> str:
    """Return ``choice`` when ``confidence >= threshold``, else ``below``.

    Local deterministic routing over a synthesized choice answer — no API
    call.
    ``provider`` is validated against the registry; the gate is
    provider-agnostic.
    """
    _validate_provider(provider)
    from daf_jev._types import ChoiceAnswer
    from daf_jev.compose import confidence_gate

    return confidence_gate(
        ChoiceAnswer(choice=choice, probabilities={}, confidence=confidence),
        threshold=threshold,
        below=below,
    )


async def jev_tiered_gate(
    choice: str,
    confidence: float,
    high: float = 0.85,
    low: float = 0.6,
    high_label: str = "automate",
    middle_label: str = "review",
    low_label: str = "escalate",
    provider: str = "jev",
) -> str:
    """Two-threshold confidence routing (automate / review / escalate).

    ``confidence >= high`` -> ``high_label``, ``>= low`` -> ``middle_label``,
    otherwise ``low_label``. Non-finite thresholds raise ``ValueError``;
    a NaN confidence escalates (fail closed). Local and deterministic — no
    API call.
    ``provider`` is validated against the registry; the gate is
    provider-agnostic.
    """
    _validate_provider(provider)
    from daf_jev._types import ChoiceAnswer
    from daf_jev.compose import tiered_gate

    return tiered_gate(
        ChoiceAnswer(choice=choice, probabilities={}, confidence=confidence),
        high=high,
        low=low,
        high_label=high_label,
        middle_label=middle_label,
        low_label=low_label,
    )


async def jev_docs_verify(
    manifest: str | None = None, provider: str = "jev"
) -> dict:
    """Verify the docs/reference snapshot against its manifest.
    ``manifest`` selects an explicit manifest path; ``None`` (default)
    verifies the shipped snapshot manifest
    (``daf_jev.docs_verify.DEFAULT_MANIFEST``).

    Same verifier as the ``daf-jev docs-verify`` CLI command
    (:func:`daf_jev.docs_verify.verify_manifest`). On success returns
    ``{manifest, pages, missing, drifted, added, ok}``; when the manifest
    cannot be read or parsed, returns
    ``{error, message, ok: false}`` instead.
    An unknown ``provider`` returns the ``{error, message, ok: false}``
    shape instead of raising.
    """
    try:
        _validate_provider(provider)
        manifest_path = _confined_path(manifest, "manifest") if manifest is not None else None
        return verify_manifest(manifest_path)
    except ValueError as exc:
        return {**error_record(exc), "ok": False}


async def jev_posteriors_load(
    path: str, graphspec_path: str | None = None
) -> dict:
    """Load and validate a bayesnet posteriors sidecar document.
    ``path`` selects the sidecar JSON file; ``graphspec_path`` optionally
    supplies a ``dafjev.bayesnet/1`` GraphSpec document to cross-check
    the sidecar's variables and states against.

    Same loader as the ``daf-jev posteriors-load`` CLI command
    (:func:`daf_jev.bayesnet_posteriors.load_posteriors`). On success
    returns ``{ok, format, evidence_count, variable_count,
    min_row_sum_deviation, max_row_sum_deviation}``; when the document
    fails validation, returns ``{error, message, ok: false}`` instead.
    """
    try:
        sidecar_path = _confined_path(path, "path")
        graph_path = (
            _confined_path(graphspec_path, "graphspec_path")
            if graphspec_path is not None
            else None
        )
        sidecar = load_posteriors(sidecar_path, graphspec=graph_path)
    except ValueError as exc:
        return {**error_record(exc), "ok": False}
    return posteriors_record(sidecar)

async def jev_reask_plan(
    path: str, graphspec_path: str | None = None, asked: list[str] | None = None
) -> dict:
    """Build the max-entropy re-ask plan from a posteriors sidecar.
    ``path`` selects the sidecar JSON file; ``graphspec_path`` optionally
    supplies a ``dafjev.bayesnet/1`` GraphSpec document to cross-check
    the sidecar's variables and states against; ``asked`` lists
    variables already asked (excluded from the plan).

    Same policy as the ``daf-jev posteriors-reask`` CLI command
    (:mod:`daf_jev.reask`): next variable = max entropy among
    not-yet-asked posterior rows, ties broken by the sidecar's
    insertion order. Only ``dafjev.bayesnet-posteriors/1`` sidecars are
    accepted. On success returns ``{next_question, entropy, queue,
    evidence}``; when the document fails validation, returns
    ``{error, message, ok: false}`` instead.
    """
    try:
        sidecar_path = _confined_path(path, "path")
        graph_path = (
            _confined_path(graphspec_path, "graphspec_path")
            if graphspec_path is not None
            else None
        )
        sidecar = load_posteriors(sidecar_path, graphspec=graph_path)
        plan = reask_plan(sidecar, asked=asked or ())
    except ValueError as exc:
        return {**error_record(exc), "ok": False}
    return reask_record(plan)

# ------------------------------------------------------------- server setup


def _snapshot_summary(manifest_path: Path | None = None) -> dict[str, Any]:
    """Summarize a docs snapshot manifest (``jev://docs/snapshot`` body).

    ``manifest_path=None`` (the default) resolves to the shipped
    :data:`DEFAULT_MANIFEST`; pass an explicit path to summarize another
    manifest — the parameterized seam the tests use instead of patching.
    """
    if manifest_path is None:
        manifest_path = DEFAULT_MANIFEST
    try:
        manifest = strict_json_loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {**error_record(exc), "ok": False}
    return {
        "page_count": manifest.get("page_count", len(manifest.get("pages", {}))),
        "snapshot_id": manifest.get("snapshot_id"),
        "scraped_at": manifest.get("scraped_at_utc"),
        "index_sha256": manifest.get("index_sha256"),
    }


def _docs_snapshot() -> dict[str, Any]:
    """Resource body for ``jev://docs/snapshot`` (the shipped snapshot)."""
    return _snapshot_summary()


def build_server() -> FastMCP:
    """Build the daf-jev MCP server (stdio transport via ``main()``)."""
    mcp = FastMCP("daf-jev", instructions=_INSTRUCTIONS)
    mcp.tool()(jev_ask)
    mcp.tool()(jev_evaluate)
    mcp.tool()(jev_models)
    mcp.tool()(jev_composite_score)
    mcp.tool()(jev_confidence_gate)
    mcp.tool()(jev_tiered_gate)
    mcp.tool()(jev_docs_verify)
    mcp.tool()(jev_posteriors_load)
    mcp.tool()(jev_reask_plan)
    mcp.resource("jev://docs/snapshot")(_docs_snapshot)
    return mcp


def main(transport: str = "stdio") -> None:
    """Run the MCP server over the given (stdio-only) transport."""
    if transport != "stdio":
        raise ValueError(
            f"unsupported transport {transport!r}; daf-jev serves stdio only"
        )
    build_server().run(transport="stdio")
