# Verification

Run the repository gate offline from the repository root with `uv`:

```bash
uv sync --extra dev
uv run pytest tests/ --cov=src --cov-fail-under=90
uv run ruff check src/ scripts/ tests/
uv run ruff format --check src/ scripts/ tests/
uv run mypy src/ scripts/
rg -n "template[_]code_project" . --glob '!uv.lock' --glob '!.git/**' || echo clean
```

The manuscript and repository-standard checks are:

```bash
uv run python scripts/check_versioning.py
uv run python scripts/z_generate_manuscript_variables.py
uv run python scripts/z_generate_figures.py
uv run python scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
uv run python scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript --check
```

The default pytest gate is standalone and deselects the `live_fleet` marker;
run the sibling-inspecting checks with `uv run pytest tests/ -m live_fleet`
where the full fleet checkout is present. These commands exercise the coverage
floor, lint, format, typing, lineage sweep, token hydration for the original
numbered design record, figure generation, version consistency, and the
deterministic offline manuscript render manifest. Exact commands and expected
outcomes are recorded in `docs/verification.md`.
