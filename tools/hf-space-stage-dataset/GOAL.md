# Goal

Step goal: build tools/hf-space-stage-dataset/ only — a stdlib-only
Python tool converting embedded/sample Hugging Face Space
runtime-stage JSON fixtures (running, runtime_error, sleeping,
unknown/missing) into a tidy CSV/JSONL dataset with columns
space_id,stage,classification,restart_recommended,source_shape,
with self_test.py (runnable alone in the folder, no network,
verifying row counts, classifications, deterministic ordering and
CLI exit codes), README.md with usage/example/untested limits,
and this GOAL.md/ARTIFACTS entry. self_test.py expectations were
not weakened to mask bugs; the tool was written to satisfy them as
originally specified. Nothing was published outside this repository.

Prior context: sibling tool space-health-check classifies live
Space stages as healthy / restart_needed / unknown; this tool
reuses that classification offline as a dataset builder and never
contacts the Hub API or restarts a Space.

## ARTIFACTS

- hf_space_stage_dataset.py — converter CLI plus embedded
  SAMPLE_FIXTURES (7 payloads). Deterministic sort; exit 0/2.
- self_test.py — no-network checks of row counts (7 samples:
  2 healthy, 3 restart_needed, 2 unknown), per-fixture
  classifications and source shapes, sorted/deterministic output,
  CSV header and true/false spelling, JSONL column order and
  boolean flags, --input/--output via temp files, and CLI exit
  code 2 for bad flags and invalid inputs. Prints
  "self-test: all checks passed" only when every check passes.
- README.md — usage, flags, worked CSV example, untested limits.
- GOAL.md — this file.

Unconfirmed: nothing was run in the writing step. The post-commit
runner result for `python3 self_test.py` in this folder is
recorded by HivemindOS in SELFTEST_OUTPUT.md and is authoritative.
Left for owner/runner: confirm that runner result; optionally feed
real captured runtime JSON via --input once available.
