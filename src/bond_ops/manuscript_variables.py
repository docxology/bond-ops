"""Manuscript variable hydration for bond-ops.

Builds the ``{{TOKEN}}`` substitution map referenced by the manuscript prose.
Identity tokens (package name, codename) come from ``docs/manuscript/config.yaml``;
every other token is *derived from a live code constant* — roster sizes from
``inventory``, the coverage floor / gate timeout / manifest name from
``gates``, the required-file count from ``health``, the subcommand count from
``cli``, and the agent-start timeout from ``provision``. Nothing in the
manuscript's quantitative prose is typed by hand, so changing a constant moves
the manuscript with it. No *measured* metric (coverage %, test count) is a
token: fleet gate results are runtime diagnostics, reported by ``ops gate``
and recorded in ``docs/_generated/COUNTS.md``, never frozen into prose.

The output JSON is written under ``output/variables/manuscript_variables.json``
so a static cross-reference test can verify that every ``{{TOKEN}}`` appearing
in the numbered prose sections is generated here.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import yaml

from .cli import COMMANDS
from .gates import COVERAGE_FLOOR, DEFAULT_TIMEOUT, GATE_MANIFEST_NAME
from .health import REQUIRED_FILES
from .inventory import (
    BOND_OPS_CODENAME,
    FILM_COUNT,
    INFRA_COUNT,
    SUITE_NAME,
    SUITE_SIZE,
)
from .provision import AGENT_START_TIMEOUT_MS

#: Defaults used when ``docs/manuscript/config.yaml`` is absent (tests, drafts).
_DEFAULT_IDENTITY = {
    "package_name": "bond-ops",
    "codename": BOND_OPS_CODENAME,
}


def read_identity(project_root: str | Path) -> dict[str, str]:
    """Read the manuscript identity (package name + codename) from
    ``docs/manuscript/config.yaml`` when present, else return defaults."""
    config_path = Path(project_root) / "docs" / "manuscript" / "config.yaml"
    if not config_path.is_file():
        return dict(_DEFAULT_IDENTITY)

    try:
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        # Malformed or unreadable config: fall back to the built-in identity
        # rather than crash the token build. Covered by an explicit test so
        # this recovery path can never rot into a silent failure.
        return dict(_DEFAULT_IDENTITY)

    if not isinstance(raw, dict):
        return dict(_DEFAULT_IDENTITY)
    package = raw.get("package")
    if not isinstance(package, dict):
        # A present config whose ``package`` is a scalar, list or null is
        # malformed in the same way as a non-mapping document; degrade to the
        # built-in identity rather than raise AttributeError on ``.get``.
        return dict(_DEFAULT_IDENTITY)
    return {
        "package_name": str(package.get("name") or _DEFAULT_IDENTITY["package_name"]),
        "codename": str(package.get("codename") or _DEFAULT_IDENTITY["codename"]),
    }


def build_tokens(project_root: str | Path) -> dict[str, str]:
    """Return the full ``{{TOKEN}}`` → value map for the manuscript."""
    identity = read_identity(project_root)
    return {
        "SUITE_NAME": SUITE_NAME,
        "PACKAGE_NAME": identity["package_name"],
        "CODENAME": identity["codename"],
        "SUITE_SIZE": str(SUITE_SIZE),
        "FILM_COUNT": str(FILM_COUNT),
        "INFRA_COUNT": str(INFRA_COUNT),
        "GATE_MANIFEST": GATE_MANIFEST_NAME,
        "COVERAGE_FLOOR": str(COVERAGE_FLOOR),
        "CLI_COMMAND_COUNT": str(len(COMMANDS)),
        "REQUIRED_FILE_COUNT": str(len(REQUIRED_FILES)),
        "GATE_TIMEOUT_S": str(DEFAULT_TIMEOUT),
        "AGENT_START_TIMEOUT_MS": str(AGENT_START_TIMEOUT_MS),
    }


def generate_variables(
    project_root: str | Path, *, require_analysis_outputs: bool = False
) -> dict[str, str]:
    """Generate the token map and persist it to
    ``output/variables/manuscript_variables.json``.

    ``require_analysis_outputs`` is accepted for contract parity with sibling
    packages but bond-ops identity tokens are data-derived and never require a
    prior analysis run, so it has no effect on the non-empty token set.
    """
    del require_analysis_outputs  # identity tokens need no analysis outputs
    tokens = build_tokens(project_root)
    out_dir = Path(project_root) / "output" / "variables"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "manuscript_variables.json").write_text(
        json.dumps(tokens, indent=2, sort_keys=True), encoding="utf-8"
    )
    return tokens


def load_generated(project_root: str | Path) -> dict[str, str]:
    """Read back the generated token map from disk, or ``{}`` if absent."""
    path = Path(project_root) / "output" / "variables" / "manuscript_variables.json"
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        # A corrupt token file reads as "nothing generated yet"; the generator
        # rewrites it. Covered by an explicit test.
        return {}
    if not isinstance(data, dict):
        return {}
    return {str(k): str(v) for k, v in data.items() if isinstance(v, (str, int, float))}


_PREAMBLE_BLOCK = re.compile(r"```latex\s*\n(.*?)```", re.DOTALL)


def extract_preamble_tex(preamble_text: str) -> str:
    """Return the LaTeX payload from the fenced ``latex`` block in preamble.md."""
    match = _PREAMBLE_BLOCK.search(preamble_text)
    if match is None:
        raise ValueError("docs/manuscript/preamble.md has no fenced ```latex block")
    return match.group(1)


def hydrate_manuscript(project_root: str | Path) -> list[Path]:
    """Write token-resolved copies of the manuscript sections to output/.

    Numbered sections are written under ``output/manuscript/`` with every
    ``{{TOKEN}}`` replaced from :func:`build_tokens`; a remaining placeholder
    raises rather than silently shipping an unhydrated draft. The LaTeX
    preamble is extracted from ``docs/manuscript/preamble.md`` into
    ``output/manuscript/preamble.tex`` for Pandoc's ``--include-in-header``.
    """
    root = Path(project_root).resolve()
    tokens = build_tokens(root)
    source_dir = root / "docs" / "manuscript"
    out_dir = root / "output" / "manuscript"
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for md in sorted(source_dir.glob("[0-9]*.md")):
        text = md.read_text(encoding="utf-8")
        for key, value in tokens.items():
            text = text.replace("{{" + key + "}}", value)
        unresolved = sorted(set(re.findall(r"\{\{([A-Z_][A-Z0-9_]*)\}\}", text)))
        if unresolved:
            raise ValueError(f"{md.name}: unresolved manuscript token(s): {', '.join(unresolved)}")
        target = out_dir / md.name
        target.write_text(text, encoding="utf-8")
        written.append(target)
    preamble_text = (source_dir / "preamble.md").read_text(encoding="utf-8")
    (out_dir / "preamble.tex").write_text(extract_preamble_tex(preamble_text), encoding="utf-8")
    return written


_PANDOC_PREREQUISITES = ("pandoc", "pandoc-crossref", "xelatex")


def render_manuscript(project_root: str | Path, *, output_pdf: str | Path | None = None) -> Path:
    """Hydrate the manuscript and render it to PDF with Pandoc + XeLaTeX.

    Prerequisites (resolved through ``PATH``): ``pandoc`` with ``--citeproc``,
    a matching ``pandoc-crossref`` filter, and ``xelatex``. The repository's
    ``docs/manuscript/formalism.lua`` filter resolves the definition and
    proposition references; ``pandoc-crossref`` resolves figures, tables,
    equations and sections.
    """
    missing = [tool for tool in _PANDOC_PREREQUISITES if shutil.which(tool) is None]
    if missing:
        raise RuntimeError("missing manuscript render prerequisite(s): " + ", ".join(missing))

    root = Path(project_root).resolve()
    source_dir = root / "docs" / "manuscript"
    hydrated_dir = root / "output" / "manuscript"
    hydrate_manuscript(root)
    target = (
        Path(output_pdf) if output_pdf is not None else root / "output" / "pdf" / "bond-ops.pdf"
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    sections = sorted(hydrated_dir.glob("[0-9]*.md"))
    cmd = [
        "pandoc",
        "--standalone",
        "--fail-if-warnings",
        "--pdf-engine=xelatex",
        "--number-sections",
        f"--metadata-file={source_dir / 'config.yaml'}",
        f"--include-in-header={hydrated_dir / 'preamble.tex'}",
        f"--resource-path={source_dir}",
        "--filter=pandoc-crossref",
        f"--lua-filter={source_dir / 'formalism.lua'}",
        "--citeproc",
        f"--bibliography={source_dir / 'references.bib'}",
        *[str(section) for section in sections],
        "-o",
        str(target),
    ]
    proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"pandoc exited {proc.returncode}:\n{proc.stdout}{proc.stderr}")
    return target
