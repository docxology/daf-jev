# Contributing to daf-jev

1. Read [AGENTS.md](AGENTS.md) and [docs/repository-standard.md](docs/repository-standard.md).
2. Create a focused branch from `main`; never modify generated artifacts or resolved manuscript snapshots by hand.
3. Keep code, documentation, manuscript sources, tests, and `CHANGELOG.md` in sync.
4. Set up and run the verification commands listed in [docs/verification.md](docs/verification.md).
5. Use the repository's own lint/type/test gates before opening a pull request.
6. In the pull request, describe the problem, the change, and exact validation evidence. Required CI checks must pass; never bypass a failing gate, force-push shared branches, move tags, or commit secrets.
