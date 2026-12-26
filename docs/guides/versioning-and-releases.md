# Versioning and releases — bond-ops

`bond-ops` uses Semantic Versioning. The current version is `0.1.0`, and it
must agree across:

- `pyproject.toml` → `[project].version`
- `src/bond_ops/__init__.py` → `__version__`
- `CITATION.cff` → `version`
- newest released heading in `CHANGELOG.md`

Check consistency with:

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
