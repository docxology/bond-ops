# Manuscript Status

- **Project:** bond-ops
- **Manuscript title:** BOND-OPS: Fleet Health, Aggregate Gates, and Provisioning for PROJECT BOND
- **Location:** `docs/manuscript/` (canonical source). `output/manuscript/` holds token-resolved copies produced by `scripts/z_generate_manuscript_variables.py`; it is generated, never edited by hand.
- **Type:** Maintained infrastructure-package manuscript (10 section files: `00_abstract.md` … `07_scope_and_related_work.md`, `08_limitations_and_uncertainty.md`, `99_references.md`), plus `config.yaml`, `preamble.md`, `references.bib`, `layer_contract.yaml` and the `AGENTS.md` / `SYNTAX.md` sidecars.
- **Status file purpose:** Tracks publication-readiness of the content in this directory. The numbered sections are the maintained source; every metric in them is a `{{TOKEN}}` hydrated from `config.yaml` and `src/bond_ops/manuscript_variables.py`, so no result is hand-authored.
- **Current revision:** `HEAD d75258ad9517ea8263c6b241560d64be8481d4ae` (`git rev-parse HEAD` when this file was written).
- **Publication decision / evidence boundary:** `config.yaml` carries the package identity, codename, title/subtitle and token list only — no venue, repository record or DOI. Nothing beyond that is claimed here.
