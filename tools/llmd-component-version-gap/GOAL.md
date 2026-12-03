# GOAL - llmd-component-version-gap

Why chosen: llm-d component versions drift across gateway,
scheduler, deployer and metrics components, and a version gap
is easy to miss when each component is checked alone. This
tool compares a supplied component list against a supplied
expected-version file offline and reports the gap, with the
expected file stated per row, so a mismatch is traceable to
the exact expected value rather than a guessed one.

Checkable goal: a small self-tested offline tool in
tools/llmd-component-version-gap/ that reads a components
file, compares each component against expected versions from
a supplied expected file, and emits a verdict (JSON/JSONL)
showing per-row source and expected value.

Done criteria:
- [x] Tool reads only files the caller passes; no network,
      no fetched registry data, no invented versions. Expected
      versions come only from the supplied expected file.
- [x] Per-row output states the supplied expected file/value
      and the source component line.
- [x] CLI usage/exit behaviour covered by the self-test
      (exit 2 without a file, as logged by the runner).
- [x] self_test.py: supplied runner record state=passed,
      2026-12-02 22:35 UTC, run 46986518715, tail ending
      'Results: 26/26 checks passed'. Full stdout, numeric
      exit, and tested-commit hash were not in the supplied
      output and are not invented. See ARTIFACTS.md.
- [x] supplied_components.txt present in this folder
      (example component list, carried over unedited).
- [ ] Owner run of `python3 self_test.py; echo exit=$?`
      recorded with exact stdout/exit and tested commit
      (UNRUN locally in this step; no local pass claimed).
- [ ] No dataset published until the owner-recorded local
      self-test passes.

Tasks (4):
1. Component-vs-expected comparison with per-row source - done.
2. JSON/JSONL output with verdict and expected file per row - done.
3. Standalone self-test; runner pass 26/26 recorded - done.
4. Owner local run with exact stdout/exit and commit - pending.
