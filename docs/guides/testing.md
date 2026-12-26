# Testing — bond-ops

Tests live under `tests/` and run offline with:

```bash
uv sync --extra dev
uv run pytest tests/ --cov=src --cov-fail-under=90
```

The suite uses real subprocesses, real temporary git repositories and package
trees, and real files rather than mocks; it enforces the 90% line+branch
coverage floor and keeps the measured counts in
[`../_generated/COUNTS.md`](../_generated/COUNTS.md). The default gate is
standalone and deselects the `live_fleet` marker; run sibling-inspecting tests
with `uv run pytest tests/ -m live_fleet` where the fleet checkout is present.
`.github/workflows/ci.yml` runs the tests plus ruff, format, mypy, lineage
sweep, version check, and standard manuscript render/check. See
[../testing_philosophy.md](../testing_philosophy.md) for the doctrine.
