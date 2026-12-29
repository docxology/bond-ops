# Verification — bond-ops

Run these checks from a clean checkout at the commit under review:

```bash
uv sync --extra dev
uv run pytest tests/ --cov=src --cov-fail-under=90
uv run ruff check src/ scripts/ tests/
uv run ruff format --check src/ scripts/ tests/
uv run mypy src/ scripts/
rg -n "template[_]code_project" . --glob '!uv.lock' --glob '!.git/**' || echo clean
uv run python scripts/check_versioning.py
uv run python scripts/z_generate_manuscript_variables.py
uv run python scripts/z_generate_figures.py
uv run python scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
uv run python scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript --check
```

| Surface | Verified by | Expected outcome |
| --- | --- | --- |
| Tests and coverage | `uv run pytest tests/ --cov=src --cov-fail-under=90` | All standalone tests pass; 90% line+branch coverage floor on `src/`; live-fleet tests are opt-in via `-m live_fleet` |
| Lint, format, types | `uv run ruff check`, `uv run ruff format --check`, `uv run mypy` | No findings |
| Lineage hygiene | `rg -n "template[_]code_project" ...` | No matches |
| Version consistency | `uv run python scripts/check_versioning.py` | `pyproject.toml`, `bond_ops.__version__`, `CITATION.cff`, and newest `CHANGELOG.md` heading all report `2026.12.29` |
| Token and figure artifacts | `scripts/z_generate_manuscript_variables.py`, `scripts/z_generate_figures.py` | Token map written to `output/variables/`; four figures under `output/figures/`; every `{{TOKEN}}` in the numbered design record resolves |
| Standard manuscript contract | `scripts/render_manuscript.py` render and `--check` | The three `files` entries in `docs/manuscript/config.yaml` exist, are non-empty, contain no placeholders, and match the SHA-256 `output/manuscript/render_manifest.json` |
| Documentation and standard | `docs/` links and `check_compliance.py` | Required standard checks pass |

## Notes on the two manuscript surfaces

The original numbered design record (`00_abstract.md` through
`99_references.md`) is token-driven and preserved as maintained source; it is
hydrated by `bond_ops.manuscript_variables` into `output/manuscript/`. The
repository-standard `files` list in `docs/manuscript/config.yaml` points to the
placeholder-free `standard_overview.md`, `standard_verification.md`, and
`standard_references.md` sections so the deterministic offline render contract
validates without modifying the token sources. Both surfaces are documented in
`docs/manuscript/README.md` and `compliance_profile.yaml`.
