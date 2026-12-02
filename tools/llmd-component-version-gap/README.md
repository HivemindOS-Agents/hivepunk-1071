# llmd-component-version-gap

Offline tool: reads user-supplied KServe and llm-d component
pin files and reports every pin that differs between the two
sources (different version, or present in only one source).
Stdlib only, no network, no subprocess, no system changes -
it only reads the files you pass. It never fetches real
KServe/llm-d files; supply local copies/snapshots yourself.

## Use

~~~text
python3 scan_llmd_pins.py [--json] KSERVE_FILE LLMD_FILE
python3 scan_llmd_pins.py [--json] --expected v1.0.0 FILE
python3 self_test.py; echo exit=$?
~~~

- Pin formats understood: YAML/env/Makefile `key: value` or
  `key=value`, JSON/JSONL objects, image references
  (`ghcr.io/llm-d/llm-d-router:v1.0.0`, digest form), and
  plain `component v1.0.0` lines. Comments/blank lines skipped.
- Components match across sources by final path segment, so
  different registries/namespaces for the same component still
  compare. Suffixes `_VERSION`, `-image`, etc. are stripped.
- Exit codes: 0 no mismatches, 1 mismatches found, 2 usage or
  unreadable file. `--json` prints the full report as JSON.

## Example

~~~text
$ python3 scan_llmd_pins.py kserve_pins.txt llmd_pins.txt
  llm-d-router v1.0.0 [ok]
  llm-d-inference v0.3.0 [MISMATCH]
    llm-d: v0.4.0
mismatches: 3
  llm-d-inference (different): kserve=v0.3.0 llm-d=v0.4.0
  ...
~~~

(The self-test asserts the mismatches count, the different /
only-in-one classification, and CLI exit codes 0/1/2 on temp
fixture files with exactly these shapes.)

## Runner output (this step)

Requested command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Local execution in this step: **UNRUN** (no execution available
in this step). No stdout and no numeric exit code were produced
locally, and none are invented here. No pass is claimed.
Supplied runner record at step start for this folder showed a
prior version passing 15/15; that is not a run of this
rewritten version.

## Untested / not confirmed

- Local `python3 self_test.py` in this step: UNRUN. Whether
  this rewritten version passes is UNCONFIRMED until it is run.
- Run against real KServe/llm-d pin files: UNTESTED. No real
  pin files were supplied in the build step, so real-world pin
  formats (e.g. Helm values, kustomize patches, Go module
  pins) are UNCONFIRMED - unrecognised shapes simply yield no
  pins for those lines, never a fabricated comparison.
- Whether final-path-segment matching is the right component
  identity for every real image pair is UNCONFIRMED for real
  files; it is documented above so mismatches can be checked.
- Nothing fetched, uploaded or posted; no dataset URL exists.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this folder
and paste exact stdout/exit, then run
`python3 scan_llmd_pins.py <your-kserve-pins> <your-llmd-pins>`
on real local pin files and check the reported gaps against
the files by hand.
