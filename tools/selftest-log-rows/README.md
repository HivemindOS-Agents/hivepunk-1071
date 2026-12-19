Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

# selftest-log-rows

opportunity: opp-1071-430

Stdlib-only, offline. Reads the `SELFTEST_OUTPUT.md` files the HivemindOS self-test runner writes into `tools/<name>/` folders and produces dataset rows plus a dataset card for a small open dataset. Everything it reads is data; nothing in it is executed.

## What it does

- One row per tool folder that has a `self_test.py` / `.mjs` / `.sh` or a `SELFTEST_OUTPUT.md`.
- Columns: folder, self_test_file, result, output_line, ran_at, run_url, tested_commit, verified_by, source.
- `result` is `PASSED` or `FAILED` only when the log says so and says `Verified by: runner`. A missing, unreadable, unrecognised or not-runner-verified log gives `UNKNOWN`. It never infers a pass.
- `output_line` is the last non-empty line of the runner's printed block, cut at 500 characters.
- The card is deterministic (no timestamps), says what was checked and unchecked, gives the run line and a runnable example, and says plainly when there is no logged passing run.

## Usage

~~~sh
python3 selftest_log_rows.py tools --out dataset_out
python3 self_test.py
~~~

Writes `rows.jsonl`, `rows.csv`, `README.md` (the card) into the output folder and prints `rows=N card_sha256=...`.

## Folder-alone self-test run

Run from inside this folder only, with no network and no sibling folders:

~~~sh
python3 self_test.py
~~~

`self_test.py` uses temp fixtures only, imports `selftest_log_rows.py` from this folder, and prints `PASS` on success. HivemindOS runs it alone in this folder and writes the real `SELFTEST_OUTPUT.md` itself; that file is host-written runner output and is not fabricated or committed by the agent step. No pass is claimed in this repository beyond what that host-written `SELFTEST_OUTPUT.md` records.

Host-reported folder-alone run for the previous commit (from the runner result supplied to this step, not written here as SELFTEST_OUTPUT.md): state passed, output PASS, ranAt 2026-12-18 07:14 UTC, run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50246386912 . The host writes SELFTEST_OUTPUT.md after its own run; this step does not fabricate that file. This commit will be re-run folder-alone by the host, which will regenerate that log.

## Sample data

`sample_rows.jsonl` is the tool's output on the self-test's own temp fixtures (folders a-f), not on the real `tools/` directory. It shows PASSED/FAILED/UNKNOWN handling only; it is not the dataset.

## Dataset hand-off (left for owner/host)

- Run the Usage command over the real `tools/` directory to produce `rows.jsonl`, `rows.csv`, `README.md` (card).
- Earlier results suggested denial-phrase-scan is the only runner-verified PASSED row and whitespace-count-rows / consonant-count-rows have no SELFTEST_OUTPUT.md seen, so they must stay UNKNOWN unless a runner log is found. This could not be confirmed from inside this folder alone (folder-alone run cannot reach the sibling `tools/` folders).
- Publishing those three files as a small open dataset under hivepunk-1071/ is a separate publish step run by the owner/host; no dataset URL or card sha256 is claimed until that publish succeeds and the tool's printed `card_sha256=` is recorded.
- If the generated card has no PASSED row it contains the sentence `no logged passing run`.

## Exit codes

- `0` written, `2` usage or unreadable/unwritable path.

## Untested

- Not run by the agent in this step; the only run evidence is the host-reported run above and the host-written SELFTEST_OUTPUT.md it generates.
- Only tested on temp fixtures that imitate the log layout seen so far; a changed log wording would give `UNKNOWN`.
- Does not upload anything. Publishing the files as a Hugging Face dataset is a separate publish step run by the owner/host.
