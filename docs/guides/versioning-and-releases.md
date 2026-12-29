# Versioning and releases — bond-ops

Use calendar versions (`YYYY.MM.DD`) for development. A planned changelog entry identifies a development version. Publish release notes and a date only when the release ships. Keep earlier tags and release identifiers unchanged.

Keep development version `2026.12.29` in all the following records.

- `pyproject.toml` → `[project].version`
- `src/bond_ops/__init__.py` → `__version__`
- `CITATION.cff` → `version`
- first version heading in `CHANGELOG.md`
- `docs/manuscript/config.yaml`, `codemeta.json` and `.zenodo.json`

The historical citation for `0.1.0` records `2026-08-04`. The repository-standard snapshot in the changelog is dated `2026-12-26`. Leave `date-released` unset for the new development version until publication.

Run the consistency check from the project root.

```bash
uv run python scripts/check_versioning.py
```

## Release checklist

1. Run the gates in [../verification.md](../verification.md).
2. Update `CHANGELOG.md` under a new released heading and add
   `docs/releases/v<version>.md` with validation evidence (current:
   [v0.1.0](../releases/v0.1.0.md)).
3. Tag and publish only with maintainer authorization. Never move or delete
   tags. No DOI or archival release has been minted for this package; do not
   invent one.
