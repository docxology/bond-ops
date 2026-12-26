# Contributing to bond-ops

`bond-ops` is the Layer-4 QUARTERMASTER fleet-operations package of PROJECT
BOND, published at `https://github.com/docxology/bond-ops`.

1. Read [AGENTS.md](AGENTS.md), [docs/agent_instructions.md](docs/agent_instructions.md),
   and [docs/repository-standard.md](docs/repository-standard.md).
2. Create a focused branch from `main`.
3. Keep code, docs, manuscript sources, tests, and `CHANGELOG.md` in sync.
   Business logic stays in `src/bond_ops/`; `scripts/` are thin wrappers.
   Never hand-author a measured number or manuscript token value.
4. Run the local checks in [docs/verification.md](docs/verification.md):
   `uv run pytest tests/ --cov=src --cov-fail-under=90`, ruff check/format,
   mypy, the lineage sweep, and the standard manuscript render/check.
5. Open a pull request with problem, change, and validation evidence. Required
   CI checks must pass; do not bypass gates, force-push, move tags, or commit
   secrets.
