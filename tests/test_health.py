"""Tests for src/bond_ops/health.py — per-repo git health + lineage sweep.

Git state is exercised through real repositories created under tmp_path.
"""

from __future__ import annotations

import os
import shutil
import subprocess

import pytest

from bond_ops import health as h

# Built by concatenation so this test file never contains the contiguous
# literal (which would trip the fleet-wide lineage gate); the payload is the
# exact runtime marker the sweep searches for.
MARKER = "template" + "_code_project"


def _git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def _init_repo(root):
    root.mkdir(parents=True, exist_ok=True)
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.com")
    _git(root, "config", "user.name", "Test")
    for name in ("README.md", "AGENTS.md", "TODO.md", "pyproject.toml"):
        (root / name).write_text(f"# {name} content\n", encoding="utf-8")
    (root / ".gitignore").write_text("output/\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "init")


def test_git_health_clean(tmp_path):
    pkg = tmp_path / "pkg"
    _init_repo(pkg)
    gh = h.git_health(pkg)
    assert gh.is_repo is True
    assert gh.clean is True
    assert gh.modified == 0 and gh.untracked == 0
    assert gh.branch == "main"
    assert gh.sha is not None
    assert gh.ahead is None and gh.behind is None  # no upstream configured


def test_git_health_dirty(tmp_path):
    pkg = tmp_path / "pkg"
    _init_repo(pkg)
    (pkg / "untracked.txt").write_text("x", encoding="utf-8")
    gh = h.git_health(pkg)
    assert gh.clean is False
    assert gh.untracked == 1
    (pkg / "README.md").write_text("changed\n", encoding="utf-8")
    gh2 = h.git_health(pkg)
    assert gh2.clean is False
    assert gh2.modified == 1


def test_git_health_not_repo(tmp_path):
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    gh = h.git_health(pkg)
    assert gh.is_repo is False
    assert gh.clean is None
    assert gh.ahead is None and gh.behind is None
    assert gh.branch is None and gh.sha is None


def test_git_health_ahead_behind(tmp_path):
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)
    work = tmp_path / "work"
    _init_repo(work)
    _git(work, "remote", "add", "origin", str(remote))
    _git(work, "push", "-q", "-u", "origin", "main")
    gh = h.git_health(work)
    assert gh.ahead == 0 and gh.behind == 0
    (work / "extra.txt").write_text("e", encoding="utf-8")
    _git(work, "add", "-A")
    _git(work, "commit", "-qm", "ahead one")
    gh2 = h.git_health(work)
    assert gh2.ahead == 1 and gh2.behind == 0


def test_required_files(tmp_path):
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "README.md").write_text("x", encoding="utf-8")
    files = h.required_files(pkg)
    assert files["README.md"] is True
    assert files["AGENTS.md"] is False
    assert len(files) == 4


@pytest.mark.parametrize(
    ("slug", "backlog", "expected"),
    [
        pytest.param("bond-utilities", "docs/backlog.md", True, id="canonical"),
        pytest.param("bond-utilities", "TODO.md", True, id="legacy"),
        pytest.param("bond-utilities", None, False, id="missing"),
        pytest.param("another-package", "docs/backlog.md", False, id="other-package"),
    ],
)
def test_required_files_utilities_backlog(tmp_path, slug, backlog, expected):
    package = tmp_path / "checkout"
    package.mkdir()
    for name in ("README.md", "AGENTS.md", "pyproject.toml"):
        (package / name).touch()
    if backlog is not None:
        path = package / backlog
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()

    assert h.required_files(package, slug=slug) == {
        "README.md": True,
        "AGENTS.md": True,
        "TODO.md": expected,
        "pyproject.toml": True,
    }


def test_lineage_sweep(tmp_path):
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "a.py").write_text(f"import os\n{MARKER} here\n", encoding="utf-8")
    (pkg / "docs").mkdir()
    (pkg / "docs" / "b.md").write_text(f"docs {MARKER}\n", encoding="utf-8")
    (pkg / "output").mkdir()
    (pkg / "output" / "gen.txt").write_text(f"{MARKER}\n", encoding="utf-8")
    hits = h.lineage_sweep(pkg)
    assert "a.py" in hits
    assert "docs/b.md" in hits
    assert not any("output" in hit for hit in hits)  # regenerable artifacts skipped


def test_lineage_sweep_clean(tmp_path):
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "a.py").write_text("clean\n", encoding="utf-8")
    assert h.lineage_sweep(pkg) == []


def test_lineage_sweep_reports_hits_under_skip_token_ancestor(tmp_path):
    """A skip-token component *above* the package must not blind the sweep.

    Regression for issue #14: skip tokens were matched against the absolute
    path, so a checkout under a parent directory named ``output`` reported
    clean even when the package contained a lineage marker.
    """
    pkg = tmp_path / "output" / "fleet" / "pkg"
    pkg.mkdir(parents=True)
    (pkg / "leak.md").write_text(MARKER + "\n", encoding="utf-8")
    (pkg / "output").mkdir()
    (pkg / "output" / "generated.txt").write_text(MARKER + "\n", encoding="utf-8")
    assert h.lineage_sweep(pkg) == ["leak.md"]


def test_health_present_healthy(tmp_path):
    pkg = tmp_path / "pkg"
    _init_repo(pkg)
    report = h.health(pkg)
    assert report.present is True
    assert report.files_complete is True
    assert report.lineage_clean is True
    assert report.git is not None and report.git.is_repo is True
    assert report.healthy is True


def test_health_not_present(tmp_path):
    report = h.health(tmp_path / "nope", slug="nope")
    assert report.present is False
    assert report.healthy is False
    assert report.files_complete is False


def test_health_unhealthy_missing_file(tmp_path):
    pkg = tmp_path / "pkg"
    _init_repo(pkg)
    (pkg / "README.md").unlink()
    report = h.health(pkg)
    assert report.healthy is False
    assert report.files_complete is False


def test_sweep_over_roster(tmp_path):
    root = tmp_path / "fleet"
    root.mkdir()
    _init_repo(root / "bond-ops")
    _init_repo(root / "goldfinger")
    (root / "goldfinger" / "leak.txt").write_text(f"{MARKER}\n", encoding="utf-8")
    reports = h.sweep(root)
    assert len(reports) == 33  # full canonical roster
    by = {r.slug: r for r in reports}
    assert by["bond-ops"].healthy is True
    assert by["goldfinger"].healthy is False  # lineage hit
    assert by["moonraker"].present is False  # not created -> missing


def test_probe_layout_ok(tmp_path):
    pkg = tmp_path / "bond-ops"
    (pkg / "src").mkdir(parents=True)
    (pkg / "tests").mkdir()
    (pkg / "pyproject.toml").write_text(
        '[project]\nname = "bond-ops"\nversion = "0.1.0"\n', encoding="utf-8"
    )
    expected = {
        "has_pyproject": True,
        "pyproject_matches_slug": True,
        "has_tests_dir": True,
        "has_src_dir": True,
    }
    assert h.probe_layout(pkg, "bond-ops") == expected
    rep = h.health(pkg, slug="bond-ops")
    assert rep.probes == expected
    assert rep.layout_ok is True


def test_probe_layout_drift(tmp_path):
    pkg = tmp_path / "dr_no"
    pkg.mkdir()
    (pkg / "pyproject.toml").write_text('[project]\nname = "bond-ops"\n', encoding="utf-8")
    probes = h.probe_layout(pkg, "dr_no")
    assert probes["has_pyproject"] is True
    assert probes["pyproject_matches_slug"] is False
    assert probes["has_tests_dir"] is False and probes["has_src_dir"] is False
    assert h.health(pkg, slug="dr_no").layout_ok is False


def test_probe_layout_reads_only_project_section(tmp_path):
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "pyproject.toml").write_text(
        '[build-system]\nname = "ignored"\n\n[project]\nname = "pkg"\nversion = "1"\n',
        encoding="utf-8",
    )
    assert h.probe_layout(pkg, "pkg")["pyproject_matches_slug"] is True
    (pkg / "pyproject.toml").write_text('[tool.pytest]\nname = "pkg"\n', encoding="utf-8")
    assert h.probe_layout(pkg, "pkg")["pyproject_matches_slug"] is False


def test_tool_versions_real_environment():
    versions = h.tool_versions()
    assert set(versions) == {"git", "uv", "python"}
    assert versions["git"] is not None
    assert "git version" in versions["git"]
    assert versions["uv"] is not None
    assert versions["python"] is not None


def test_health_report_probes_default():
    rep = h.HealthReport(slug="x", present=True, git=None, files={"a": True})
    assert rep.probes == {}
    assert rep.layout_ok is False


def test_lineage_sweep_on_absent_directory(tmp_path):
    """An absent package sweeps clean rather than raising."""
    assert h.lineage_sweep(tmp_path / "does-not-exist") == []


def test_binary_version_missing_binary():
    assert h._binary_version("definitely-not-a-real-binary-zzz") is None


def test_read_project_name_skips_non_name_lines():
    text = '[build-system]\nrequires = ["setuptools"]\n\n[project]\ndynamic = ["version"]\nname = "goldfinger"\n'
    assert h._read_project_name(text) == "goldfinger"


def test_read_project_name_absent():
    assert h._read_project_name('[project]\ndescription = "x"\n') is None


def test_parse_porcelain_counts_and_ignores_blank_lines():
    status = " M src/a.py\n?? new.txt\nA  staged.py\n\n"
    assert h.parse_porcelain(status) == (2, 1)
    assert h.parse_porcelain("") == (0, 0)


def test_lineage_sweep_skips_unreadable_file(tmp_path):
    """A file that cannot be read is skipped, not raised on.

    Uses a real ``chmod 000`` file (no mock); the sweep must still report the
    lineage hit in the sibling file it *can* read.
    """
    if os.geteuid() == 0:
        raise AssertionError(
            "run this suite as a non-root user: root can read a chmod-000 file, "
            "so the unreadable-file branch of lineage_sweep would go unexercised"
        )
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    unreadable = pkg / "locked.txt"
    unreadable.write_text(MARKER + "\n", encoding="utf-8")
    unreadable.chmod(0o000)
    (pkg / "visible.md").write_text(MARKER + "\n", encoding="utf-8")
    try:
        hits = h.lineage_sweep(pkg)
    finally:
        unreadable.chmod(0o600)
    assert hits == ["visible.md"]  # locked.txt skipped, sweep did not raise


def test_binary_version_unexecutable_binary(tmp_path, monkeypatch):
    """A binary that resolves on PATH but cannot be exec'd reports ``None``.

    A real file with the executable bit set but an invalid executable format
    makes the kernel return ``ENOEXEC``, which surfaces as ``OSError``.
    """
    bindir = tmp_path / "bin"
    bindir.mkdir()
    broken = bindir / "brokenbin"
    broken.write_bytes(b"\x00\x01\x02\x03 not an executable")
    broken.chmod(0o755)
    monkeypatch.setenv("PATH", str(bindir))
    assert shutil.which("brokenbin") == str(broken)  # it really does resolve
    assert h._binary_version("brokenbin") is None


def test_probe_layout_malformed_pyproject(tmp_path):
    """A pyproject that is not valid TOML degrades to ``name unknown``, not a raise.

    The hand-rolled parser could never trip here; switching to ``tomllib``
    introduced a decode-failure branch that this pins (TODO C3 floor work).
    """
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "pyproject.toml").write_text("[project\nname = 'unclosed quote\n", encoding="utf-8")
    assert h._read_project_name('[project\nname = "unclosed\n') is None
    probes = h.probe_layout(pkg, "pkg")
    assert probes["has_pyproject"] is True
    assert probes["pyproject_matches_slug"] is False


def test_probe_layout_invalid_utf8_pyproject(tmp_path):
    """A non-UTF-8 pyproject degrades to name-unknown instead of aborting health."""
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "pyproject.toml").write_bytes(b"\xff\xfe[project]\nname = 'pkg'\n")
    probes = h.probe_layout(pkg, "pkg")
    assert probes["has_pyproject"] is True
    assert probes["pyproject_matches_slug"] is False
    report = h.health(pkg, slug="pkg")
    assert report.probes["has_pyproject"] is True
    assert report.probes["pyproject_matches_slug"] is False
    assert report.layout_ok is False


def test_probe_layout_unreadable_pyproject(tmp_path):
    """An unreadable pyproject degrades to name-unknown instead of aborting health."""
    if os.geteuid() == 0:
        raise AssertionError(
            "run this suite as a non-root user: root can read a chmod-000 file, "
            "so the unreadable-pyproject branch would go unexercised"
        )
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    pyproject = pkg / "pyproject.toml"
    pyproject.write_text('[project]\nname = "pkg"\n', encoding="utf-8")
    pyproject.chmod(0o000)
    try:
        probes = h.probe_layout(pkg, "pkg")
    finally:
        pyproject.chmod(0o600)
    assert probes["has_pyproject"] is True
    assert probes["pyproject_matches_slug"] is False


def test_probe_layout_without_pyproject(tmp_path):
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    probes = h.probe_layout(pkg, "pkg")
    assert probes["has_pyproject"] is False
    assert probes["pyproject_matches_slug"] is False
