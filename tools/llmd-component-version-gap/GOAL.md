# GOAL - llmd-component-version-gap

Checkable goal: a local scanner finds every llm-d component pin
(image tag, LLMD_*_VERSION, llm-d-*:vX.Y.Z) in given text files,
deduplicates per file, and lists those not at the unified v1.0.0.

Why: llm-d components pin versions independently; a unified
release needs every pin aligned. Context:
https://github.com/kserve/kserve/issues/6699

Done criteria:
- [x] Scanner (scan_llmd_pins.py) + offline self-test (self_test.py).
- [x] Fix 'four pins found' failure in scanner, not test (self_test.py
      and fixture restored to the original version).
- [ ] Runner/owner run of `python3 self_test.py` pasted with exact
      stdout/exit in README.md (UNRUN at time of writing).

Tasks:
1. Patterns for tag/env pins, incl. registry prefix - done.
2. Per-file deduplication - done.
3. Text/JSON mismatch report vs expected - done.
4. Verify by running self-test - CURRENT, awaiting runner/owner.
