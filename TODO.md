# TODO — bond-ops (QUARTERMASTER)

`bond-ops` is Layer 4 of PROJECT BOND: it owns the canonical 33-slug fleet roster
as data, runs the per-package quality gate one subprocess at a time, probes every
sibling repository's health, and renders the herdr provisioning roster — while
implementing no mission logic of its own, so the gate runner is never a member of
the population it grades. **Verified state.** Live measured counts (tests
passed, statements/branches, line+branch coverage) and the environment they
were measured in live only in
[`docs/_generated/COUNTS.md`](docs/_generated/COUNTS.md) — the single receipt,
never restated here. The six findings in `output/verify/bond-ops.json` were all
closed by commit `12f3098`; none of them is restated below.

Remaining work only. Completed phases are not archived here — the code, tests and
manuscript are the record of what shipped.

---

## Open work

### Correctness — things that are wrong

#### C4. 63 stray herdr workspaces on the live daemon — needs a human

The pre-existing daemon-guard test created workspaces on Daniel's live herdr
daemon before the leak was fixed (the test now uses the `no_herdr_path` fixture,
`tests/test_provision.py:67`, so nothing new leaks). **Verified still present
today:** 63 workspaces labelled `bond-utilities`, ids `wAS`..`wD6`, `agent_status`
mostly `unknown`. Deleting them is a destructive action on the user's live
environment and outside this package's scope — recorded, not performed.
*(Carried from `output/verify/bond-ops.unresolved.json`.)*

*Done looks like:* Daniel decides; if the decision is "remove", the workspaces are
closed and `herdr workspace list` shows only intentional labels.

*Demonstrate with:*

```bash
herdr workspace list | python3 -c "import sys,json;w=json.load(sys.stdin)['result']['workspaces'];print(sum(1 for x in w if x['label']=='bond-utilities'))"
# currently prints 63; done when it prints 0 (or the surviving count Daniel intends)
```

---

### Verification — claims not yet bound by a test that can fail

#### V1. "Byte-deterministic figures" is asserted only within one process

`tests/test_figures.py:38` (and the three sibling assertions) render twice **in the
same interpreter, same matplotlib, same fonts** and compare bytes. Matplotlib
version, font availability and platform can all move PNG bytes, and this test
cannot see any of that. Meanwhile `docs/testing_philosophy.md:44` and
`docs/manuscript/05_experimental_setup.md:16` state the claim unqualified
("byte-deterministic for fixed inputs").

*Done looks like:* the documented claim and the enforced claim are the same claim —
either the docs and manuscript are narrowed to *same-environment* determinism (with
the environment pinned in `docs/_generated/COUNTS.md`), or a cross-environment
check exists (e.g. compare against a checked-in digest produced under a pinned
matplotlib) that can actually fail when the toolchain moves.

*Demonstrate with:* `uv run pytest tests/test_figures.py -v` plus
`rg -n "byte-deterministic|byte-identical" docs/` showing every site
carries the same scope word.

#### V2. The manuscript has never been rendered end-to-end

`docs/manuscript/` declares auto-numbered formalisms, `@fig:` / `@prop:` cross-references
(`docs/manuscript/03_results.md:24,43,45,47`) and `{{TOKEN}}` substitution.
`tests/test_manuscript_formalisms.py` proves every label resolves **textually**; no
PDF has ever been produced from this package (`find . -name '*.pdf'` → nothing), so
the pandoc-crossref + `formalism.lua` path is unverified here. Note the render
precondition: the manuscript points at `../../output/figures/*.png` and `output/` is
gitignored (`.gitignore`, last line), so `scripts/z_generate_figures.py` and
`scripts/z_generate_manuscript_variables.py` must run first or the figures silently
do not embed.

*Done looks like:* a rendered PDF with **zero** unresolved `??` references, all four
figures visibly embedded, and no literal `{{` surviving in the text.

*Demonstrate with:*

```bash
uv run python scripts/z_generate_manuscript_variables.py
uv run python scripts/z_generate_figures.py
# render through the template pipeline, then:
pdftotext output/pdf/bond-ops.pdf - | rg -n '\?\?|\{\{' || echo clean
```

---

### Documentation

#### D1. README's exit-code list omits the one non-gate failure path

`README.md:81-82` states "Exit codes: `0` success, `1` a failed gate verdict, `2`
usage error". `scripts/AGENTS.md:27-28` documents one more case that is real in the
code: `roster --execute` returns `1` when the provisioning script fails
(`src/bond_ops/cli.py:215`). A reader who trusts only the README would conclude no
command but `gate` can exit non-zero.

*Done looks like:* `README.md` names the `roster --execute` case and states that
`inventory` / `health` / read-only `roster` always exit `0`, matching
`scripts/AGENTS.md` and `docs/manuscript/02_methodology.md:98`.

*Demonstrate with:*
`rg -n "roster --execute" README.md scripts/AGENTS.md` returning both files.

---

### Extension — genuine future work

#### E1. Consume a shared suite registry from `bond-coordinator`

`src/bond_ops/inventory.py` carries the 33-slug roster as local data. As of today
`bond-coordinator` does have a registry module
(`bond-coordinator/src/bond_coordinator/registry.py`, 27 film rows) but exposes no
machine-readable export — no JSON emitter, no entry point. When it does, reconcile
against it and treat a mismatch as *fleet drift* rather than picking a winner.
**Read the Round-2 codename-coherence row first:** the coordinator's rows
historically carried 13 stale codenames, and `declared_film_codename()` now
binds each film package's own declaration to the roster. Naively adopting the
coordinator's rows today would re-import that drift.

*Done looks like:* `ops inventory` still reports 33 present against the live fleet;
a deliberately mismatched registry produces a non-zero verdict in a test.
*Constraint:* bind through data, not a hard import — `src/bond_ops/` must keep
importing nothing from sibling packages.

*Demonstrate with:* `uv run python scripts/ops_gate.py inventory` and
`uv run pytest tests/test_inventory.py -k registry -v`.

#### E2. `--require-complete` for the aggregate gate

`AggregateGateReport.all_pass` is true when every *present* package passes; packages
missing from disk are counted but do not fail the verdict. That is the right default
(gate what is here), but a half-checked-out fleet exits `0`. Add an opt-in
`--require-complete` that folds `missing_count == 0` into the exit code.

*Done looks like:* default behaviour byte-identical to today; with the flag, a root
missing any roster slug exits `1` and names which slugs. *Constraint:* do not change
`all_pass` itself — it is a published manifest field
(`AGENTS.md`, "Verdicts are frozen").

*Demonstrate with:*
`uv run python scripts/ops_gate.py gate --only dr_no --require-complete; echo $?`
against a root missing a slug (expect `1`), and `uv run pytest tests/test_gates.py -k require_complete -v`.

#### E3. Write the gate manifest from the CLI (`ops gate --out PATH`)

`gates.write_manifest()` exists and is tested, but `_cmd_gate` in
`src/bond_ops/cli.py` only prints to stdout (no `--out` anywhere in the parser), so
CI-style use needs a shell redirect.

*Done looks like:* `--out` writes the same bytes `--json` prints plus a trailing
newline; the parent directory is created; a test round-trips through
`parse_manifest`.

*Demonstrate with:*

```bash
uv run python scripts/ops_gate.py gate --only bond-ops --out output/reports/gate.json
uv run python scripts/ops_gate.py gate --only bond-ops --json | diff - <(head -c -1 output/reports/gate.json)
```

---

## Known limitations (not bugs)

Recorded so a later pass does not mistake them for gaps and "fix" them.

- **The suite must be run as a non-root user.**
  `tests/test_health.py:240-260` reaches the unreadable-file branch with a real
  `chmod 000` file. Root can read such a file, so under root the test **raises
  `AssertionError` rather than skipping** — deliberate, and documented in
  `tests/AGENTS.md:36-38`: a skip would quietly drop a covered line and re-open the
  coverage-pragma question that this package refuses to reopen. The honest scope:
  the suite is **not portable to a root-run environment**. If bond-ops ever gains a
  root CI lane, that branch needs a different real trigger, and this becomes work.
  *(Carried from `output/verify/bond-ops.unresolved.json`.)*
- **No `mission.py`, no `MissionProvider`, no `GADGETS`.** The gate runner must not
  be a member of the population it grades; a provider fault would otherwise be
  indistinguishable from a gate fault. Rationale in `docs/architecture.md` and
  `README.md`.
- **`layout_ok` is not folded into `healthy`.** Probes are additive diagnostics;
  `HealthReport.healthy` is a published contract consumed through the JSON manifest.
- **Gate manifests carry no timestamp.** That absence is what makes the two-run
  byte-identical assertion meaningful
  (`tests/test_gates.py::test_two_live_gate_runs_produce_byte_identical_manifests`).
- **`health` / `inventory` / read-only `roster` always exit `0`.** They are reporting
  commands; the verdict is read from `--json`, not from `$?`. Pinned by
  `tests/test_cli.py::test_health_exit_code_is_zero_even_when_packages_are_unhealthy`.
- **Measured numbers are never manuscript tokens.** Coverage and test counts are
  runtime diagnostics recorded in `docs/_generated/COUNTS.md`, never hand-authored
  into prose.
- **`uv` cannot write `~/.cache/uv` under a restrictive sandbox.**
  `Failed to initialize cache` is an environment restriction, not a package failure.

---

## Verification

The gates for this package, and what each should print:

```bash
uv run pytest tests/ --cov=src --cov-fail-under=90
#   -> green; live counts and coverage live in docs/_generated/COUNTS.md

uv run ruff check src/ scripts/ tests/ && uv run ruff format --check src/ scripts/ tests/
#   -> "All checks passed!" and "N files already formatted"

uv run mypy src/ scripts/
#   -> "Success: no issues found"

rg -n "template[_]code_project" . --glob '!uv.lock' --glob '!.git/**' || echo clean
#   -> clean   (zero-tolerance lineage sweep)

git status --short
#   -> empty after a path-scoped commit
```

Live measured counts and the environment they were measured in:
[`docs/_generated/COUNTS.md`](docs/_generated/COUNTS.md). The floor is the
contract (90 %); the measured value is only a receipt.


---

## Round-2 (2026-08-06)

Committed as `1ce5bb8`. Baseline 133 -> 145 tests.

Round-2 improvement pass: deep code review, verified fixes with regression
tests, manuscript deepened, gates re-run green.

### Baseline (start of round-2)

`uv run pytest tests/ --cov=src --cov-fail-under=90` → **133 passed, 0 failed,
0 skipped**, **100.00 %** line+branch (669 stmts / 140 branches); `ruff check`
clean; `ruff format --check` clean (31 files); `mypy` clean (12 files). Recorded
in `docs/_generated/COUNTS.md`.

### Findings closed this round

| ID | Finding | Fix (test evidence) |
|---|---|---|
| C2 | `--pytest-cmd` / `--ruff-cmd` / `--mypy-cmd` used `nargs="+"`, so a value with a `-`-prefixed token was unusable. | Options are now single `shlex.split` strings (`cli.py`). `tests/test_cli.py::test_gate_pytest_cmd_accepts_dash_arguments` drives `gate --pytest-cmd "uv run pytest tests/ -q"` and asserts `-q` reached the subprocess. |
| C1 | 13 film codenames historically diverged from `bond-coordinator`'s registry and nothing detected a film renaming itself. | New data-driven resolver `inventory.declared_film_codename()` reads each film package's mission codename as data (literal → module constant → `config.yaml` fallback), never importing a sibling — verified 27/27 against the live fleet. `tests/test_real_fleet.py::test_real_fleet_film_codenames_match_roster` fails loudly on any divergence; 7 positive/negative-control unit tests in `tests/test_inventory.py`. |
| C3 | The declared pre-3.12 floor had never been executed; a hand-rolled `[project] name` parser existed solely to avoid `tomllib` (3.11+), while `mypy` was already pinned to 3.12. | Floor raised to `>=3.12` in `pyproject.toml` (`requires-python`, ruff `target-version = "py312"`), `_read_project_name` rewritten on stdlib `tomllib`, prose updated (`manuscript/05_experimental_setup.md`, `docs/architecture.md`). Malformed-TOML branch covered by `tests/test_health.py::test_probe_layout_malformed_pyproject`. |
| (new) | `bond_ops.__version__` (`"3.0.0"`) disagreed with `[project] version` (`0.1.0`). | Unified on `0.1.0`; bound by new guardrail `tests/test_guardrails.py::test_version_matches_pyproject`. |
| (new) | `declared_film_codename` joined sibling source files with no separator, so the constant `^` anchor failed if a preceding file lacked a trailing newline (invisible live, where files end in newlines; caught by the synthetic apostrophe test). | Join now newline-terminates each file so constant definitions always sit at a line start. `test_declared_film_codename_constant_apostrophe` pins it. |

### Manuscript

- New honest `manuscript/08_limitations_and_uncertainty.md` (gate verdicts are
  necessary-not-sufficient; verdicts narrower than diagnostics; identity is a
  reflection; determinism is same-environment; non-root-portability scope;
  no-wall-clock trade-off; coordinator-registry drift risk).
- `02_methodology.md` / `03_results.md` now describe the codename-coherence
  check and the full-command gate overrides.
- Outputs regenerated (`output/variables/manuscript_variables.json`, four
  figures under `output/figures/`) from the live engine/scripts.
- All numbers stay token-injected; no hand-authored constants added.

### Final gate numbers (this round, historical)

`uv run pytest tests/ --cov=src --cov-fail-under=90` → **145 passed, 0 failed,
0 skipped**, **100.00 %** line+branch over 696 stmts / 146 branches
(Python 3.14.6). `ruff check` clean; `ruff format --check` clean (31 files);
`mypy src/ scripts/` clean (12 files). `rg template[_]code_project` clean.
Live counts for the current tree are in `docs/_generated/COUNTS.md`.

### Left for a future round

- `C4` — 63 stray herdr workspaces on the live daemon (needs a human decision).
- `E2` — opt-in `--require-complete` for `ops gate`.
- `E3` — `ops gate --out PATH` manifest writer.
- `V2` — end-to-end manuscript PDF render (pandoc pipeline) with no `??`/`{{`.

## Workflowz review — 2026-11-10

### Correctness — things that are wrong

#### WR1. P1 — Reconcile the stale Python-floor finding with the current 3.12 contract

**Resolved 2026-12-23.** The stale C1-C3 open-work text that prompted this
finding has been removed from `## Open work` (it duplicated the Round-2
closures). Current state, verified against the tree:

- `pyproject.toml:19` declares `requires-python = ">=3.12"`; mypy pins
  `python_version = "3.12"` and Ruff `target-version = "py312"`.
  `.python-version:1` selects the developer interpreter (3.15), which the
  3.12 floor permits; no 3.10 claim survives in `TODO.md`, `docs/` or the
  manuscript.
- `src/bond_ops/health.py` reads `[project] name` with stdlib `tomllib`
  (3.11+); the hand-rolled parser is gone.
- `src/bond_ops/cli.py:127-131` applies `shlex.split` to the
  `--pytest-cmd` / `--ruff-cmd` / `--mypy-cmd` string overrides, and
  `tests/test_cli.py::test_gate_pytest_cmd_accepts_dash_arguments` drives a
  `-`-prefixed token through them (C2 revalidated).

Still open: the supported-floor probe `uv run --python 3.12 pytest tests/
--cov=src --cov-fail-under=90` has not been run under a real 3.12 interpreter
in this workspace; record the result in `docs/_generated/COUNTS.md` when it is.

### Documentation

#### WR2. P2 — Make the figure determinism claim match its environment scope in the package's own docstring

**Evidence:** Existing V1 at `TODO.md:142-159` covers documentation and manuscript claims, but the current production docstring still says unqualifiedly that every figure is byte-deterministic for the same inputs at `src/bond_ops/figures.py:12-14`. The same module selects Agg at `src/bond_ops/figures.py:21-25`, which supports deterministic rendering within a fixed environment but does not establish identical PNG bytes across matplotlib/font/platform changes. `scripts/z_generate_figures.py:31-47` also feeds live fleet health and a live self-gate into two figures, so “same inputs” must mean the same report data as well as the same rendering environment.

**Observable outcome:** Narrow `src/bond_ops/figures.py` and the already-listed V1 prose sites to “byte-identical for fixed input data within the same pinned rendering environment” (or equivalent precise wording), unless a checked-in cross-environment digest test is added. Record the actual matplotlib/Python/platform environment used for any digest in `docs/_generated/COUNTS.md`; do not claim cross-platform byte identity without evidence.

**Acceptance probe (from repo root):** `uv run pytest tests/test_figures.py -v` must pass, and a documentation review of the four public plotting entry points must show the same same-environment qualification in the module documentation and V1-listed prose. If a digest approach is chosen instead, `uv run pytest tests/test_figures.py -v` must include a digest comparison that fails after an intentional fixture-byte change and passes after restoring it.

**Dependencies/constraints:** Documentation-only narrowing is independently closable and does not require changing figure bytes. A digest alternative requires a deliberate pinned matplotlib/font/platform fixture policy; do not check in host-specific PNGs as universal truth.

#### WR3. P2 — Remove or explicitly scope the silent manuscript-identity fallback

**Evidence:** `read_identity()` falls back to built-in `bond-ops` identity when config is absent at `src/bond_ops/manuscript_variables.py:39-51`, on YAML/read errors at `src/bond_ops/manuscript_variables.py:53-59`, and for non-mapping YAML at `src/bond_ops/manuscript_variables.py:61-62`. It also substitutes defaults for missing/empty package fields at `src/bond_ops/manuscript_variables.py:63-69`. The production generator calls this path and writes the resulting token map at `src/bond_ops/manuscript_variables.py:92-109`, while `scripts/z_generate_manuscript_variables.py:21-27` prints the tokens but emits no warning that fallback identity was used. Thus malformed production config can silently yield a plausible manuscript instead of failing validation. The comments call this recovery intentional and tested, so this is not flagged as an accidental keyword hit; the concrete improvement is to distinguish an explicit draft/test fallback from production generation.

**Observable outcome:** `generate_variables()` (the production persistence path) must fail loudly on malformed/unreadable or wrong-shaped `docs/manuscript/config.yaml`, and on missing required identity fields, with an error naming the config path and problem. If absent-config defaults are required for drafts/tests, keep them only behind an explicit opt-in or in `build_tokens()` with a documented contract; do not silently use them for a real manuscript generation. Add behavior tests for malformed YAML, non-mapping YAML, and missing identity fields; retain a separate explicit test for the intentional draft fallback if kept.

**Acceptance probe (from repo root):** `uv run pytest tests/test_manuscript_variables.py -v` must pass with new cases proving malformed and wrong-shaped configs raise a clear exception rather than writing fallback tokens. From a temporary copy of the repo, corrupt `docs/manuscript/config.yaml`, run `uv run python scripts/z_generate_manuscript_variables.py`, and expect a non-zero exit plus a path-specific error and no newly written fallback token map; restore the config and expect success with `PACKAGE_NAME=bond-ops` and the configured codename.

**Dependencies/constraints:** Preserve the intentional offline/test-mode fallback only where explicitly requested. This changes error behavior for invalid production config, not the valid-config token schema. No sibling imports or new dependencies are needed.
