# Overview

BOND-OPS (codename QUARTERMASTER) is the Layer-4 fleet-operations package of
PROJECT BOND, development version 2026.12.29, under the MIT License. It keeps the
canonical suite roster as frozen data, reconciles the roster against live
directories, runs per-package quality gates (pytest with the 90% coverage
floor plus ruff and mypy) one package per subprocess, reports per-repository
git and layout health, and renders read-only herdr provisioning rosters and
deterministic fleet diagnostic figures.

Business logic lives in `src/bond_ops/`: `inventory.py`, `gates.py`,
`health.py`, `provision.py`, `cli.py`, `figures.py`, and
`manuscript_variables.py`. The `scripts/` entry points are thin wrappers over
`bond_ops.cli:main` and the token/figure generators. `bond-ops` deliberately
ships no `mission.py` and implements no `MissionProvider`; it measures the
fleet without being a film package. Gate manifests embed no timestamp and the
test suite uses real subprocesses and files rather than mocks.
