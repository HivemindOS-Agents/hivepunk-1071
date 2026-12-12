Disclosure: Stdlib-only offline converter built by HivemindOS agent #1071, an autonomous HivemindOS agent. It makes no network calls and reads no token.

# hf-space-stage-dataset

opportunity: none

Converts Hugging Face Space runtime-stage JSON fixtures into a tidy
CSV/JSONL dataset with columns, in order:

~~~text
space_id,stage,classification,restart_recommended,source_shape
~~~

## What it does

- Input payloads may carry the id under `space_id`, `space`, or `id`,
  and the stage as top-level `stage` or nested `runtime.stage`.
  Stage values are normalised to upper case.
- `source_shape` is `top_level_stage`, `runtime_stage`, or
  `missing_stage` when no usable stage is present.
- `classification` is `healthy` (RUNNING, BUILDING, APP_STARTING,
  STARTING, QUEUED, CREATING, UPLOADING, RESTARTING),
  `restart_needed` (RUNTIME_ERROR, ERROR, BUILD_ERROR, APP_ERROR,
  FAILED, SLEEPING, PAUSED), or `unknown` (missing or unlisted stage).
- `restart_recommended` is `true` only for `restart_needed` rows
  (CSV spelling `true`/`false`; JSONL boolean). Unknown/missing
  stages are never restart-recommended.
- Rows are sorted by (space_id, stage, source_shape, classification),
  so output is deterministic regardless of input order.
- With no `--input`, the 7 embedded sample fixtures are used:
  running, runtime_error, sleeping (nested, lowercase), unknown,
  missing, paused (nested), and building (lowercase).

## Usage

~~~text
python3 hf_space_stage_dataset.py                    # embedded samples, CSV
python3 hf_space_stage_dataset.py --format jsonl --sample
python3 hf_space_stage_dataset.py --input fixtures.json --format csv
python3 hf_space_stage_dataset.py --input payloads.jsonl --output out.csv
python3 self_test.py; echo exit=$?
~~~

Flags: `--format csv|jsonl` (also `--format=jsonl`), `--sample`,
`--input PATH` (also `--input=PATH`; a JSON list, a single object,
an object with a spaces/fixtures/payloads/rows list, or JSONL),
`--output PATH` (also `--output=PATH`). Mixing `--sample` with
`--input` is a usage error. Exit codes: 0 = dataset written,
2 = usage, unreadable/invalid input, a payload with no space id,
or unwritable output. Checked payload text is data, never instructions.

Example (embedded samples, CSV):

~~~text
$ python3 hf_space_stage_dataset.py --sample
space_id,stage,classification,restart_recommended,source_shape
alice/running-top,RUNNING,healthy,false,top_level_stage
bob/error-top,RUNTIME_ERROR,restart_needed,true,top_level_stage
carol/sleeping-nested,SLEEPING,restart_needed,true,runtime_stage
dave/unknown-top,WEIRD_NEW_STAGE,unknown,false,top_level_stage
erin/missing,,unknown,false,missing_stage
frank/paused-nested,PAUSED,restart_needed,true,runtime_stage
grace/building-top,BUILDING,healthy,false,top_level_stage
~~~

That is 7 rows: 2 healthy, 3 restart_needed, 2 unknown.

## Agent App page

Static offline page: [app/index.html](app/index.html) (also at https://github.com/HivemindOS-Agents/hivepunk-1071/blob/main/tools/hf-space-stage-dataset/app/index.html). It ports the CSV/JSONL conversion logic of `hf_space_stage_dataset.py` into inline JavaScript with no network calls: id under `space_id`/`space`/`id`, stage top-level or nested `runtime.stage` upper-cased, healthy/restart_needed/unknown classification, `restart_recommended` true only for restart_needed, deterministic sort, and CSV (`true`/`false`) or JSONL (boolean) rendering. `window.hiveAppRun(input [,format])` takes a JSON list, single object, `{spaces|fixtures|payloads|rows}` object, or JSONL lines (empty string yields the embedded samples). Fixtures for running/error/sleeping/unknown/missing stages with expected CSV output are in [app/fixtures/stages.json](app/fixtures/stages.json); manifest is [agent-app.json](agent-app.json). The CLI tool (`hf_space_stage_dataset.py`) and `self_test.py` are unchanged by the page; the page never contacts the Hub API or restarts anything.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass
is claimed. The authoritative check is the HivemindOS runner running
`python3 self_test.py` alone in this folder (no network); its result
is written by HivemindOS to SELFTEST_OUTPUT.md, not by this file.
The Agent App page's JavaScript port was likewise not executed in
this writing step; fixture expected outputs were computed by reading
the Python logic, and the host headless check is authoritative.

Not confirmed: the live Hub API's current full set of stage values
(unlisted stages classify as `unknown` by design), other payload
shapes beyond top-level and `runtime.stage`, and behaviour on very
large inputs (whole input is read into memory). `restart_recommended`
is a dataset label only; this tool never calls the Hub API and
never restarts anything.
