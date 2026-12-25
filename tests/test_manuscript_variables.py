"""Tests for src/bond_ops/manuscript_variables.py — token map + config hydration."""

from __future__ import annotations

import json
import os
import re

import pytest
from conftest import PROJECT_ROOT

from bond_ops import manuscript_variables as mv


def test_build_tokens_values():
    tokens = mv.build_tokens(PROJECT_ROOT)
    assert tokens["PACKAGE_NAME"] == "bond-ops"
    assert tokens["CODENAME"] == "QUARTERMASTER"
    assert tokens["SUITE_NAME"] == "PROJECT BOND"
    assert tokens["SUITE_SIZE"] == "33"
    assert tokens["FILM_COUNT"] == "27"
    assert tokens["INFRA_COUNT"] == "6"


def test_read_identity_default_when_absent(tmp_path):
    ident = mv.read_identity(tmp_path)
    assert ident["package_name"] == "bond-ops"
    assert ident["codename"] == "QUARTERMASTER"


def test_read_identity_from_config(tmp_path):
    cfg = tmp_path / "docs" / "manuscript"
    cfg.mkdir(parents=True)
    (cfg / "config.yaml").write_text("package:\n  name: foo\n  codename: BAR\n", encoding="utf-8")
    ident = mv.read_identity(tmp_path)
    assert ident == {"package_name": "foo", "codename": "BAR"}


def test_read_identity_non_dict(tmp_path):
    cfg = tmp_path / "docs" / "manuscript"
    cfg.mkdir(parents=True)
    (cfg / "config.yaml").write_text("- just\n- a list\n", encoding="utf-8")
    assert mv.read_identity(tmp_path)["package_name"] == "bond-ops"  # default fallback


def test_read_identity_non_mapping_package_falls_back(tmp_path):
    """A mapping config whose ``package`` is not a mapping degrades safely.

    Regression for issue #15: ``package: bond-ops`` (scalar), a list, or null
    used to raise ``AttributeError`` on ``.get`` instead of falling back.
    """
    cfg = tmp_path / "docs" / "manuscript"
    cfg.mkdir(parents=True)
    for body in (
        "package: bond-ops\n",
        "package:\n  - bond-ops\n",
        "package: null\n",
        "package: 42\n",
    ):
        (cfg / "config.yaml").write_text(body, encoding="utf-8")
        ident = mv.read_identity(tmp_path)
        assert ident == {"package_name": "bond-ops", "codename": "QUARTERMASTER"}


def test_generate_variables_writes(tmp_path):
    tokens = mv.generate_variables(tmp_path)
    assert tokens["CODENAME"] == "QUARTERMASTER"
    path = tmp_path / "output" / "variables" / "manuscript_variables.json"
    assert path.exists()
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["CODENAME"] == "QUARTERMASTER"


def test_load_generated(tmp_path):
    assert mv.load_generated(tmp_path) == {}  # absent -> empty
    mv.generate_variables(tmp_path)
    loaded = mv.load_generated(tmp_path)
    assert loaded["CODENAME"] == "QUARTERMASTER"


def test_all_manuscript_tokens_generated():
    """Every {{TOKEN}} in the numbered prose sections resolves in build_tokens()."""
    tokens = mv.build_tokens(PROJECT_ROOT)
    assert tokens  # non-empty
    numbered = sorted(PROJECT_ROOT.glob("docs/manuscript/[0-9]*.md"))
    assert numbered, "expected numbered manuscript sections"
    for md in numbered:
        text = md.read_text(encoding="utf-8")
        for tok in re.findall(r"\{\{([A-Z_][A-Z0-9_]*)\}\}", text):
            assert tok in tokens, f"{md.name}: unresolved token {{{{tok}}}}"


def test_read_identity_malformed_yaml_falls_back(tmp_path):
    """A malformed config must degrade to the built-in identity, not crash."""
    cfg = tmp_path / "docs" / "manuscript"
    cfg.mkdir(parents=True)
    (cfg / "config.yaml").write_text("package: [unclosed\n", encoding="utf-8")
    ident = mv.read_identity(tmp_path)
    assert ident["package_name"] == "bond-ops"
    assert ident["codename"] == "QUARTERMASTER"


def test_load_generated_corrupt_file_reads_as_empty(tmp_path):
    path = tmp_path / "output" / "variables" / "manuscript_variables.json"
    path.parent.mkdir(parents=True)
    path.write_text("{not json", encoding="utf-8")
    assert mv.load_generated(tmp_path) == {}


def test_derived_tokens_track_code_constants():
    """Every non-identity token is derived from a live constant, not typed in."""
    from bond_ops import gates, health, provision
    from bond_ops.cli import COMMANDS

    tokens = mv.build_tokens(PROJECT_ROOT)
    assert tokens["COVERAGE_FLOOR"] == str(gates.COVERAGE_FLOOR)
    assert tokens["GATE_MANIFEST"] == gates.GATE_MANIFEST_NAME
    assert tokens["GATE_TIMEOUT_S"] == str(gates.DEFAULT_TIMEOUT)
    assert tokens["CLI_COMMAND_COUNT"] == str(len(COMMANDS))
    assert tokens["REQUIRED_FILE_COUNT"] == str(len(health.REQUIRED_FILES))
    assert tokens["AGENT_START_TIMEOUT_MS"] == str(provision.AGENT_START_TIMEOUT_MS)


def test_config_token_list_matches_generated_map():
    """docs/manuscript/config.yaml's declared token list must match build_tokens()."""
    import yaml

    config = yaml.safe_load(
        (PROJECT_ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    )
    assert sorted(config["tokens"]) == sorted(mv.build_tokens(PROJECT_ROOT))


@pytest.mark.parametrize("payload", ["[]", '"x"', "42", "null"])
def test_load_generated_non_mapping_json_returns_empty(tmp_path, payload):
    """Valid JSON that is not an object reads as empty, not AttributeError (#22)."""
    path = tmp_path / "output" / "variables" / "manuscript_variables.json"
    path.parent.mkdir(parents=True)
    path.write_text(payload, encoding="utf-8")
    assert mv.load_generated(tmp_path) == {}


def _write_minimal_manuscript(root):
    docs = root / "docs" / "manuscript"
    docs.mkdir(parents=True)
    (docs / "config.yaml").write_text(
        "package:\n  name: demo-pkg\n  codename: DEMO\n", encoding="utf-8"
    )
    (docs / "01_intro.md").write_text(
        "# Intro\n\n{{PACKAGE_NAME}} {{CODENAME}}\n", encoding="utf-8"
    )
    (docs / "preamble.md").write_text(
        "# Preamble\n\n```latex\n\\usepackage{amsmath}\n```\n", encoding="utf-8"
    )
    return docs


def test_extract_preamble_tex():
    assert mv.extract_preamble_tex("```latex\n\\usepackage{x}\n```\n") == "\\usepackage{x}\n"
    with pytest.raises(ValueError, match="fenced"):
        mv.extract_preamble_tex("# no fence here\n")


def test_hydrate_manuscript_writes_tokens_and_preamble(tmp_path):
    _write_minimal_manuscript(tmp_path)
    written = mv.hydrate_manuscript(tmp_path)
    assert [path.name for path in written] == ["01_intro.md"]
    hydrated = (tmp_path / "output" / "manuscript" / "01_intro.md").read_text(encoding="utf-8")
    assert "demo-pkg DEMO" in hydrated
    assert "{{" not in hydrated
    preamble = (tmp_path / "output" / "manuscript" / "preamble.tex").read_text(encoding="utf-8")
    assert preamble == "\\usepackage{amsmath}\n"


def test_hydrate_manuscript_rejects_unresolved_token(tmp_path):
    docs = _write_minimal_manuscript(tmp_path)
    (docs / "02_bad.md").write_text("{{NOT_A_TOKEN}}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="NOT_A_TOKEN"):
        mv.hydrate_manuscript(tmp_path)


def _install_fake_pandoc(root, monkeypatch):
    bindir = root / "bin"
    bindir.mkdir()
    log = root / "pandoc.log"
    for tool in ("pandoc-crossref", "xelatex"):
        script = bindir / tool
        script.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        script.chmod(0o755)
    pandoc = bindir / "pandoc"
    pandoc.write_text(
        "#!/bin/sh\n"
        'printf "%s\\n" "$@" > "$PANDOC_LOG"\n'
        'if [ "${FAKE_PANDOC_FAIL:-0}" = "1" ]; then\n'
        '  echo "simulated pandoc warning" >&2\n'
        "  exit 43\n"
        "fi\n"
        'out=""\n'
        "while [ $# -gt 0 ]; do\n"
        '  if [ "$1" = "-o" ]; then shift; out="$1"; fi\n'
        "  shift\n"
        "done\n"
        'printf "%s" "%PDF-1.4" > "$out"\n',
        encoding="utf-8",
    )
    pandoc.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bindir}:{os.environ.get('PATH', '')}")
    monkeypatch.setenv("PANDOC_LOG", str(log))
    return log


def test_render_manuscript_runs_pandoc_with_filters(tmp_path, monkeypatch):
    _write_minimal_manuscript(tmp_path)
    (tmp_path / "docs" / "manuscript" / "formalism.lua").write_text("-- filter\n", encoding="utf-8")
    log = _install_fake_pandoc(tmp_path, monkeypatch)
    pdf = mv.render_manuscript(tmp_path)
    assert pdf == tmp_path.resolve() / "output" / "pdf" / "bond-ops.pdf"
    assert pdf.exists()
    args = log.read_text(encoding="utf-8").splitlines()
    assert "--fail-if-warnings" in args
    assert "--filter=pandoc-crossref" in args
    assert any(arg.startswith("--lua-filter=") and arg.endswith("formalism.lua") for arg in args)
    assert any(
        arg.startswith("--include-in-header=") and arg.endswith("preamble.tex") for arg in args
    )
    assert any(arg.endswith("01_intro.md") for arg in args)


def test_render_manuscript_raises_on_pandoc_failure(tmp_path, monkeypatch):
    _write_minimal_manuscript(tmp_path)
    _install_fake_pandoc(tmp_path, monkeypatch)
    monkeypatch.setenv("FAKE_PANDOC_FAIL", "1")
    with pytest.raises(RuntimeError, match="pandoc exited 43"):
        mv.render_manuscript(tmp_path)


def test_render_manuscript_missing_prerequisite(tmp_path, monkeypatch):
    empty = tmp_path / "empty-bin"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    with pytest.raises(RuntimeError, match="missing manuscript render prerequisite"):
        mv.render_manuscript(tmp_path)
