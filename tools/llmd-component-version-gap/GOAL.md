# GOAL - llmd-component-version-gap

Checkable goal: a small self-tested offline tool in tools/
llmd-component-version-gap/ compares a user-supplied list of
component versions against a pinned expected-version table
and produces dataset rows (one row per component) that can be
regenerated deterministically from the same supplied input,
with the source stated in every row.

Pinned expected table (SYNTHETIC EXAMPLE ONLY - not a claim
about any real llm-d / llmd release):
- gateway-api        = 1.2.0-example
- inference-scheduler = 0.9.0-example
- llm-d-deployer      = 0.5.0-example
- metrics-collector   = 2.0.0-example

These values are fixtures for gap logic only. No real upstream
version is asserted; replace --expected-file values with real
saved reads before using rows as evidence about a real release.

Done criteria:
- [x] llmd_component_version_gap.py: stdlib only, no network,
      no subprocess, no system changes; reads only the supplied
      components file and an optional supplied expected file.
- [x] Parses JSON (list/object) or key=value / name: version
      text lines; ignores comments and blank lines.
- [x] Classifies each component: match / mismatch / missing
      (expected, not supplied) / extra (supplied, not expected)
      / unknown (supplied version not parseable as a version).
- [x] Produces dataset rows: one JSON object per component with
      component, expected, observed, status, and source fields
      (source_file, source_kind, source_note) stated per row.
      Rows sorted by component name for deterministic output.
- [x] Text, --json and --dataset (JSONL) output; exit 0 all
      match, 1 any gap, 2 usage/unreadable.
- [x] self_test.py: offline, no args, no network, temp files
      only, runs standalone in this folder with stdlib only.
- [x] README.md: usage, dataset-row format, worked example,
      and per-row source rule.
- [ ] Owner/runner run of `python3 self_test.py; echo exit=$?`
      pasted with exact stdout/exit (UNRUN locally in this
      step; no pass claimed without logged output). Previous
      runner run was 25/26: the --dataset check expected 6
      rows but the gap fixture has 5 distinct components;
      self_test.py was corrected to 5, awaiting re-run.
- [ ] Owner run of `python3 llmd_component_version_gap.py
      --dataset supplied_components.txt; echo exit=$?` pasted
      with exact stdout/exit and rows checked by hand
      (UNRUN locally in this step; no dataset output claimed).
- [ ] Real expected-version table supplied and reviewed
      (UNTESTED: current table is synthetic example data).
- [x] ARTIFACTS.md with files present, UNRUN/no-pass record,
      live/unpublished status, and exact owner commands.
      Not published to Hugging Face yet.

Tasks:
1. Component parser (JSON + key=value text) - done.
2. Gap classification (match/mismatch/missing/extra/unknown) - done.
3. Dataset row generation with per-row sources - done.
4. Text/JSON/--dataset output + exit codes - done.
5. Standalone self-test - done, corrected dataset-row count
   (6->5) after runner 25/26, awaiting runner re-run.
6. Real expected table - awaiting owner.
7. ARTIFACTS.md - done (UNRUN locally, no pass claimed).
