# API reference — bond-ops (`bond_ops`)

This directory documents the public surface of `bond_ops` (Layer-4
QUARTERMASTER under `src/bond_ops/`) and its thin script entry points.

- [index.md](index.md) — module, class, function, CLI, and console-script
  index.
- The module docstrings and type annotations in `src/bond_ops/` are the source
  of truth. `docs/architecture.md` explains module composition and the import
  DAG; `docs/manuscript/SYNTAX.md` documents the token/formalism surface.
- The installed console script `ops` is declared in `[project.scripts]` as
  `bond_ops.cli:main`; `scripts/ops_gate.py` is the equivalent bootstrap.
