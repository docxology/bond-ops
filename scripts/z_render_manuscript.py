#!/usr/bin/env python3
"""Thin orchestrator: hydrate the manuscript sections and render the PDF.

Delegates to :func:`bond_ops.manuscript_variables.render_manuscript`, which
writes token-resolved sections and the LaTeX preamble under
``output/manuscript/`` and then runs Pandoc + XeLaTeX with the
``pandoc-crossref`` filter and ``docs/manuscript/formalism.lua``.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))  # noqa: E402

from bond_ops.manuscript_variables import render_manuscript  # noqa: E402


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    try:
        pdf = render_manuscript(project_root)
    except (RuntimeError, ValueError) as exc:
        print(f"render failed: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
