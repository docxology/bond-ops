# docs/manuscript/

Identity and design record for bond-ops (QUARTERMASTER). See `SYNTAX.md` for
the token map and `AGENTS.md` for the folder contract.

## Sections

| File | Section |
| --- | --- |
| [`00_abstract.md`](00_abstract.md) | Abstract |
| [`01_introduction.md`](01_introduction.md) | Introduction |
| [`02_methodology.md`](02_methodology.md) | Methodology |
| [`03_results.md`](03_results.md) | Results |
| [`04_conclusion.md`](04_conclusion.md) | Conclusion |
| [`05_experimental_setup.md`](05_experimental_setup.md) | Experimental setup |
| [`06_reproducibility.md`](06_reproducibility.md) | Reproducibility |
| [`07_scope_and_related_work.md`](07_scope_and_related_work.md) | Scope and related work |
| [`08_limitations_and_uncertainty.md`](08_limitations_and_uncertainty.md) | Limitations and uncertainty |
| [`99_references.md`](99_references.md) | References |

`output/manuscript/` is the generated, token-resolved copy of these sections —
output, not maintained source.

## Render a standalone PDF preview

Use uv with Python 3.14, XeLaTeX with DejaVu Serif, and matching Pandoc and
`pandoc-crossref` versions on `PATH`. Set `TEMPLATE_ROOT` to the absolute
path of a clean [Template checkout at the pinned revision][template].
Run the following from a clean bond-ops checkout.

```bash
set -e
test "$(git -C "$TEMPLATE_ROOT" rev-parse HEAD)" = 87704feae0a4490ef7dad9c931d268e8c30273c2
uv sync --locked --extra dev --python 3.14
uv run --no-sync --python 3.14 python scripts/z_generate_manuscript_variables.py
uv run --no-sync --python 3.14 python scripts/z_generate_figures.py

PYTHONPATH="$TEMPLATE_ROOT" uv run --no-sync --python 3.14 python - <<'HYDRATE'
import json
import re
from pathlib import Path

import yaml
from infrastructure.rendering.manuscript_injection import write_resolved_manuscript_tree

variables = json.loads(Path("output/variables/manuscript_variables.json").read_text(encoding="utf-8"))
hydrated = write_resolved_manuscript_tree(Path.cwd(), variables)
sections = sorted(hydrated.glob("[0-9][0-9]_*.md"))
if not sections:
    raise SystemExit("No hydrated manuscript sections")
for section in sections:
    if re.search(r"\{\{[A-Z][A-Z0-9_]*\}\}", section.read_text(encoding="utf-8")):
        raise SystemExit(f"Unresolved manuscript token in {section.name}")
metadata = yaml.safe_load((hydrated / "config.yaml").read_text(encoding="utf-8"))["meta"]
(hydrated / "pandoc-meta.json").write_text(json.dumps(metadata), encoding="utf-8")
HYDRATE

(
  cd output/manuscript
  pandoc --standalone --fail-if-warnings --pdf-engine=xelatex \
    --metadata-file=pandoc-meta.json --number-sections \
    --variable='mainfont=DejaVu Serif' \
    --lua-filter="$TEMPLATE_ROOT/infrastructure/rendering/formalism.lua" \
    --filter=pandoc-crossref --citeproc --bibliography=references.bib \
    [0-9][0-9]_*.md -o working-draft.pdf
)
```

The figure producer probes the checkouts present in the suite directory and
runs the bond-ops self-gate. An isolated checkout gives a local preview with
absent siblings shown as missing. Use the complete suite and the pinned
Template qualification to verify publication figures and output formats.
[Qualification tracker](https://github.com/docxology/bond-ops/issues/6)

The preview PDF is `output/manuscript/working-draft.pdf`. The hydrator
replaces the generated sections and bibliography in that directory.

[template]: https://github.com/docxology/template/tree/87704feae0a4490ef7dad9c931d268e8c30273c2
