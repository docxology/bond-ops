# Changelog

All notable changes to `bond-ops` (PROJECT BOND · QUARTERMASTER) are documented
here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Calendar Versioning](https://calver.org/).

## [Unreleased]

### Fixed

- Clarified that enabled Ruff and mypy checks can fail a package gate.
- Removed completed `ops gate --require-complete` and `--out` work from the
  backlog and documented how the flags interact.

## [2026.12.29] (planned)

### Changed

- Use calendar versions in the form `YYYY.MM.DD`, with an optional same-day revision. Earlier release identifiers remain unchanged.

## [0.1.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/` guides, verification
  record, API reference, release notes, and repository-standard declaration.
- Standard manuscript render contract (`scripts/render_manuscript.py`,
  `scripts/check_versioning.py`) with placeholder-free overview, verification,
  and references sections listed in `docs/manuscript/config.yaml`; the original
  numbered token-driven design record and its token sources are preserved.
- `CONTRIBUTING.md`, `compliance_profile.yaml`, `run.sh`, `docs/manuscript/figures/`,
  and `repository-code` in `CITATION.cff`; CI now checks version consistency and
  the standard manuscript render manifest.
