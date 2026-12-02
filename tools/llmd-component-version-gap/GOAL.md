# GOAL - llmd-component-version-gap

Checkable goal: a small self-tested offline script in tools/
reads user-supplied KServe and llm-d component pin files and
reports every pin that differs between the two sources, so a
version gap between the two projects is visible in one run.

Done criteria:
- [x] scan_llmd_pins.py: stdlib only, no network, no subprocess,
      no system changes; parses YAML-style, JSON/JSONL,
      Makefile/env-style and plain `component version` pins and
      image references (`repo:tag` / `repo@sha256:...`).
- [x] Components are matched across sources by their final path
      segment (e.g. `ghcr.io/llm-d/llm-d-router` and a KServe pin
      for `llm-d-router` are the same component); version keys
      such as `llm-d-router_VERSION` are normalised the same way.
- [x] Report lists every different-version pin and every pin
      present in only one source, with both versions shown.
- [x] self_test.py: offline, no args, no network, temp files only.
- [ ] Owner/runner run of `python3 self_test.py` pasted with exact
      stdout/exit in README.md (UNRUN in build step; prior
      runner record for this folder showed 15/15 on an earlier
      version - not a run of this rewritten version).
- [ ] Run against real KServe/llm-d pin files from the two
      projects (UNTESTED: no real pin files supplied in build step).

Tasks:
1. Pin parser for common file shapes - done.
2. Cross-source comparison + only-in-one reporting - done.
3. Single-file `--expected` mode - done.
4. Real-project pin files check - awaiting owner.
