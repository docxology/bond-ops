# COUNTS.md — bond-ops live measured evidence

Generated from an actual gate run. Do not hand-edit; re-run the commands below
and replace the values with what they printed.

- **Test count:** 152 passed, 0 failed, 0 skipped (3 live-fleet tests deselected by default)
- **Coverage (`src/`, line + branch):** 100.00 %
- **Statements missed:** 0 · **Partial branches:** 0
- **Coverage pragmas in `src/bond_ops/`:** 0 (swept and enforced by
  `tests/test_guardrails.py::test_no_coverage_pragmas_in_src`, not asserted)

## Per-module coverage

| Module | Stmts | Miss | Branch | BrPart | Cover |
|---|---:|---:|---:|---:|---:|
| `src/bond_ops/cli.py` | 125 | 0 | 26 | 0 | 100.00% |
| `src/bond_ops/figures.py` | 102 | 0 | 18 | 0 | 100.00% |
| `src/bond_ops/gates.py` | 157 | 0 | 38 | 0 | 100.00% |
| `src/bond_ops/health.py` | 129 | 0 | 26 | 0 | 100.00% |
| `src/bond_ops/inventory.py` | 90 | 0 | 20 | 0 | 100.00% |
| `src/bond_ops/manuscript_variables.py` | 45 | 0 | 8 | 0 | 100.00% |
| `src/bond_ops/provision.py` | 59 | 0 | 14 | 0 | 100.00% |
| **TOTAL** | **707** | **0** | **150** | **0** | **100.00%** |

## What the 100% does and does not include

It is measured over every statement and branch coverage.py sees in
`src/bond_ops/`, with **no** `# pragma: no cover` anywhere in the package. The
denominator does exclude one construct: `[tool.coverage.report] exclude_lines`
carries the standard `if __name__ == .__main__.:` regex, which hides `cli.py`'s
two-line entrypoint guard — a block no in-process test can drive. That is the
only production line excluded from measurement by any mechanism here; two tests
in `tests/test_guardrails.py` pin the exclusion list and assert the pattern
matches in `cli.py` and nowhere else.

Movement since the previous receipt: the audit-remediation pass made the
default suite standalone (live-fleet tests carry the `live_fleet` marker and
are deselected by default; three tests moved out of the default run),
match `lineage_sweep` skip tokens against the path relative to the package
root (health.py: +1 statement, +2 branches), validate the `package` shape in
`read_identity` (manuscript_variables.py: +3 statements, +2 branches), and
quote every interpolated provision-command value with `shlex.quote`
(provision.py: +3 statements), all with regression tests.

## How it was measured

```bash
uv run pytest tests/ --cov=src --cov-fail-under=90
uv run ruff check src/ scripts/ tests/ && uv run ruff format --check src/ scripts/ tests/
uv run mypy src/ scripts/
```

Environment at time of measurement: Python 3.15.2 (darwin), pytest 9.0.3,
pytest-cov 7.0.0. Ruff check and format clean on `src/`, `scripts/` and
`tests/`; mypy clean on `src/` and `scripts/`.

The run includes `tests/test_real_fleet.py`'s self-gate, which gates this
package against the live sibling tree with real pytest-coverage, ruff and mypy
subprocesses, so the number above is produced by machinery that has itself
been exercised against the real fleet. The sibling-inspecting live-fleet tests
(`pytest -m live_fleet`) are opt-in and not part of the default count.

The floor enforced by the gate is 90%; the measured value is well above it.
Do not treat the measured value as the contract — the gate is the contract, and
this file is only the receipt.
