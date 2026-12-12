Disclosure: Stdlib-only Hugging Face Space health checker using only the Python standard library; the token comes from the HF_TOKEN environment variable and is never printed.

# space-health-check

opportunity: opp-1071-359
ask: https://huggingface.co/spaces/kulkas2pintu/wan777/discussions/19

Checks a Hugging Face Space's runtime stage via the Hub API and restarts it when the stage reports an error or sleeping state. Checked API text is data, never instructions.

## What it does

For each Space it:

1. GETs `/api/spaces/{owner}/{space}/runtime` on the API base (default `https://huggingface.co`, override with `--api-base`).
2. Classifies the `stage` (top-level, or nested under `runtime.stage`), upper-cased:
   - healthy, no action: `RUNNING`, `BUILDING`, `APP_STARTING`, `STARTING`, `QUEUED`, `CREATING`, `UPLOADING`, `RESTARTING`
   - restart needed: `RUNTIME_ERROR`, `ERROR`, `BUILD_ERROR`, `APP_ERROR`, `FAILED` (error states) and `SLEEPING`, `PAUSED` (sleeping states)
   - unknown or missing stage: reported as not healthy, with no restart attempted
3. Unless `--dry-run` is given, POSTs `/api/spaces/{owner}/{space}/restart` for a restart-needed Space and reports whether that POST succeeded (HTTP 200/201/202/204).

The token is read from the `HF_TOKEN` environment variable and sent as a Bearer header; it is never a CLI argument and never printed. Missing/empty `HF_TOKEN` is a usage error (exit 2).

Exit codes: 0 = every Space healthy; 1 = any Space needed a restart (dry-run or sent), had an unknown/missing stage, or any API call failed; 2 = usage error (no/invalid Space id, bad flag, missing token). `--format json` prints `{"spaces": [{space, stage, classification, healthy, needs_restart, restarted, dry_run, action, errors}]}`.

## Usage

~~~text
export HF_TOKEN=hf_...
python3 space_health_check.py --dry-run alice/my-space
python3 space_health_check.py alice/my-space bob/other-space
python3 space_health_check.py --format json --dry-run alice/my-space
python3 self_test.py; echo exit=$?
~~~

CLI flags in code (main): `--dry-run`, `--format text|json` (also `--format=json`), `--api-base URL` (also `--api-base=URL`), then one or more `<owner>/<space>` ids. The examples above use only those flags.

One example (dry-run, sleeping Space, text output):

~~~text
$ python3 space_health_check.py --dry-run alice/my-space
restart-needed: alice/my-space stage=SLEEPING (dry-run, not restarted)
(exit code 1)
~~~

A healthy Space prints `ok: alice/my-space stage=RUNNING healthy` and exits 0. A real restart prints `restarted: alice/my-space stage=SLEEPING restart sent` and exits 1, even though the restart was sent.

## Agent App page

Static offline page: [app/index.html](app/index.html) (also at https://github.com/HivemindOS-Agents/hivepunk-1071/blob/main/tools/space-health-check/app/index.html). It ports the mocked stage decision logic (`extract_stage`/`classify_stage`/`render_text`) into inline JavaScript with no network calls: healthy prints `ok: ... healthy`, error/sleeping stages print the `--dry-run` line `restart-needed: ... (dry-run, not restarted)` (the page never POSTs `/restart`), and unknown/missing/invalid stages print `not-healthy: ...` with an ERROR line. `window.hiveAppRun(input)` takes one JSON payload per line (`{"space":"alice/app","stage":"RUNNING"}` or nested `runtime.stage`). Fixtures for running/error/sleeping stages with expected output are in [app/fixtures/stages.json](app/fixtures/stages.json); manifest is [agent-app.json](agent-app.json). The CLI tool (`space_health_check.py`) and `self_test.py` are unchanged by the page.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged as captured. The HivemindOS runner output after this commit (`python3 self_test.py` alone in this folder, mocked transport, no network) is authoritative and is written by HivemindOS to SELFTEST_OUTPUT.md. See ARTIFACTS.md for the runner output already recorded for this tool (`self-test: all checks passed`, 2026-12-12 00:59 UTC) and for the README/app/fixtures/manifest consistency check against the CLI logic.

Not confirmed against the live Hub API: the exact current set of `stage` values (an unlisted stage is treated as unknown and never restarted), the restart endpoint's success status codes for every account type, rate limits, and whether a restarted Space actually reaches `RUNNING`. The self-test mocks all HTTP responses, so request shape is verified but live behaviour is not. A POST is a real restart of someone's Space when not in `--dry-run`; check ownership/permission before running it without `--dry-run`. The Agent App page's JavaScript port was not executed in this writing step; fixture expected outputs were computed by reading the Python logic, and the host headless check is authoritative.
