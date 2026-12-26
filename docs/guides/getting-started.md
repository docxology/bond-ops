# Setup and quickstart — bond-ops

Follow the install and usage in [README.md](../../README.md) and
[../package-maintenance.md](../package-maintenance.md). From the repository
root:

```bash
uv sync --extra dev
uv run pytest tests/ --cov=src --cov-fail-under=90
uv run python scripts/ops_gate.py inventory --json
```

Generate manuscript artifacts:

```bash
uv run python scripts/z_generate_manuscript_variables.py
uv run python scripts/z_generate_figures.py
```

See [../verification.md](../verification.md) for every gate command and what it
proves, and [../repository-standard.md](../repository-standard.md) for the
repository contract.
