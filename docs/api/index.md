# API index — `bond_ops` (QUARTERMASTER, v2026.12.29)

Top-level package: `bond_ops` (`src/bond_ops/__init__.py`). It exports
`__version__ = "2026.12.29"`, `BOND_OPS_CODENAME`, `SUITE_NAME`, `FILM_COUNT`,
`INFRA_COUNT`, and `SUITE_SIZE`.

## Core modules

| Module | Public surface |
| --- | --- |
| [`bond_ops.inventory`](../../src/bond_ops/inventory.py) | `SUITE_NAME`, `BOND_OPS_CODENAME`, `INFRA_COUNT`, `FILM_COUNT`, `SUITE_SIZE`, `DEFAULT_SUITE_ROOT`, `PackageRecord`, `roster()`, `slugs()`, `package_record()`, `is_known_slug()`, `InventoryReport`, `reconcile()`, `package_dir()`, `declared_film_codename()` |
| [`bond_ops.gates`](../../src/bond_ops/gates.py) | `COVERAGE_FLOOR`, `DEFAULT_PYTEST_CMD`, `DEFAULT_RUFF_CMD`, `DEFAULT_MYPY_CMD`, `DEFAULT_TIMEOUT`, `GATE_MANIFEST_NAME`, `WALLCLOCK_REDACTION`, `scrub_wallclock()`, `CommandResult`, `run_command()`, `parse_coverage()`, `parse_coverage_failure()`, `coverage_stats()`, `PackageGateResult`, `gate_one()`, `AggregateGateReport`, `run_aggregate_gate()`, `build_manifest()`, `manifest_to_json()`, `write_manifest()`, `parse_manifest()`, `format_report()` |
| [`bond_ops.health`](../../src/bond_ops/health.py) | `REQUIRED_FILES`, `GitHealth`, `parse_porcelain()`, `git_health()`, `required_files()`, `lineage_sweep()`, `probe_layout()`, `tool_versions()`, `HealthReport`, `health()`, `sweep()` |
| [`bond_ops.provision`](../../src/bond_ops/provision.py) | `PROVISION_HEADER`, `HEDR_BIN`, `AGENT_START_TIMEOUT_MS`, `RosterEntry`, `resolve_prompt()`, `build_roster()`, `render_provision_script()`, `format_provision()`, `roster_report()`, `execute_script()` |
| [`bond_ops.cli`](../../src/bond_ops/cli.py) | `COMMANDS`, `build_parser()`, `main(argv=None)` — subcommands `inventory`, `gate`, `health`, `roster` with human and `--json` output; exit codes 0/1/2 |
| [`bond_ops.figures`](../../src/bond_ops/figures.py) | `DEFAULT_FIGURE_DIR`, `ROSTER_COMPOSITION`, `FLEET_HEALTH`, `GATE_COVERAGE`, `GATE_VERDICTS`, `plot_roster_composition()`, `plot_fleet_health()`, `plot_gate_coverage()`, `plot_gate_verdicts()` |
| [`bond_ops.manuscript_variables`](../../src/bond_ops/manuscript_variables.py) | `read_identity()`, `build_tokens()`, `generate_variables()`, `load_generated()`, `extract_preamble_tex()`, `hydrate_manuscript()`, `render_manuscript()` |

## Entry points

| Entry point | Purpose |
| --- | --- |
| `ops` (console script → `bond_ops.cli:main`) | Installed CLI declared in `pyproject.toml` `[project.scripts]` |
| [`scripts/ops_gate.py`](../../scripts/ops_gate.py) | Thin bootstrap for the `ops` CLI |
| [`scripts/z_generate_manuscript_variables.py`](../../scripts/z_generate_manuscript_variables.py) | Read the package identity from [config.yaml](../manuscript/config.yaml) and the roster counts from [inventory.py](../../src/bond_ops/inventory.py). Write the sorted token map to `output/variables/manuscript_variables.json`. |
| [`scripts/z_generate_figures.py`](../../scripts/z_generate_figures.py) | Render the four fleet/manuscript figures to `output/figures/` |
| [`scripts/z_render_manuscript.py`](../../scripts/z_render_manuscript.py) | Hydrate tokens from `docs/manuscript/` and render the PDF under `output/pdf/` |
| [`scripts/render_manuscript.py`](../../scripts/render_manuscript.py) | Render only the standard sections listed in [config.yaml](../manuscript/config.yaml) under `files`. Use `--check` to verify the manifest. For the numbered design record, use `z_render_manuscript.py` above. |
| [`scripts/check_versioning.py`](../../scripts/check_versioning.py) | Check version consistency across metadata files |
