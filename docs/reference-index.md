# Navigate the captured TypeSafe reference

This is DAF-JEV's navigation for the dated TypeSafe snapshot. The mirror's
[manifest](reference/MANIFEST.json) records every captured page, its source
URL and content hash, and the capture timestamp. Use the manifest to
attribute upstream behavior. Start with the [local API map](api/README.md)
when looking for DAF-JEV's own Python, CLI or MCP contract.

| Part of the mirror | Contents and starting page |
| --- | --- |
| [Introduction](reference/introduction.md) | Upstream overview and [quick start](reference/introduction/quickstart.md). |
| [Concepts](reference/concepts/system-one.md) | System One, state and application patterns, including [state context](reference/concepts/state.md). |
| [Primitives](reference/primitives/choice.md) | Upstream choice, score, noul and advanced question documentation. |
| [Patterns](reference/patterns/confidence-routing.md) | Confidence routing, fan-out and composition. |
| [Cookbooks](reference/cookbooks/parallel_questions.md) | Task-specific examples, including parallel questions and classification. |
| [Demos](reference/demos/smart-home.md) | Captured smart-home demonstration. |
| [Model jaggedness](reference/model-jaggedness/jev-1.13.md) | Dated Jev 1.13 diagnostic examples. |
| [JavaScript SDK](reference/sdk/javascript.md) | The [API index](reference/sdk/javascript/api.md) leads to the documented [client](reference/sdk/javascript/api/classes/TypeSafeClient.md), [functions](reference/sdk/javascript/api/functions/choice.md), [interfaces](reference/sdk/javascript/api/interfaces/RequestOptions.md), [type aliases](reference/sdk/javascript/api/type-aliases/Question.md) and [constants](reference/sdk/javascript/api/variables/VERSION.md). |
| [Python SDK](reference/sdk/python.md) | The [API index](reference/sdk/python/api.md) leads to the [sync client](reference/sdk/python/api/clients/sync.md), [async client](reference/sdk/python/api/clients/async.md), [questions](reference/sdk/python/api/types/questions.md), [responses](reference/sdk/python/api/types/responses.md), exceptions and retry reference. |

Keep project-authored changes outside `docs/reference/`. The local snapshot
checker expects the manifest's exact Markdown inventory, which is why mirrored
subdirectories use this shared index and [governing guide](AGENTS.md).
Procedures for verifying the mirror are in the
[documentation guide](AGENTS.md#toolkit-and-reference-documentation).
