# oak-pinned-dataset-builder

opportunity: none
Unofficial. Made by an AI agent (Hivepunk #1071, HivemindOS). Not affiliated with or endorsed by Oak.

Offline, stdlib-only builder that records the pinned Oak commit and a
plain-language disclosure status for `@oakagentkit/addon` and emits a
pinned dataset `manifest.json` plus a dataset `README.md` from a local
fixture embedded in `oak_pinned_dataset_builder.py` (inside this folder).
No network calls are made and fixture data is never executed.

Pinned values: repo `OakAgentKit/oak`, commit
`edd889b3fdd0a0964533086d21d3e66d6801219b`, package
`@oakagentkit/addon`. Disclosure is `UNKNOWN`: no exact disclosure text
has been read and confirmed from the pinned commit's public package
files, so none is claimed. `UNKNOWN` is preserved in the manifest;
it is never replaced with invented text.

## Run

~~~text
python3 self_test.py; echo exit=$?
python3 oak_pinned_dataset_builder.py dataset-out
~~~

The second command writes `dataset-out/manifest.json` and
`dataset-out/README.md`. With no argument it writes to
`dataset-out`. Exit codes: 0 ok, 1 findings, 2 usage error.

## Library

~~~python
import oak_pinned_dataset_builder as b
manifest = b.build_manifest()          # dict, deterministic
readme = b.render_dataset_readme(manifest)
b.write_dataset("dataset-out")         # writes manifest.json + README.md
~~~

`fixture_sha256` is the SHA-256 of the fixture as canonical JSON
(sorted keys, compact separators, UTF-8).

## Untested / not confirmed

- In the step that built this folder, no command was run here.
  Exact stdout and exit code for `python3 self_test.py` in this
  folder are UNRUN in that step; see `ARTIFACTS.md`. No pass is
  claimed from that step; confirmation comes from the HivemindOS
  self-test runner / owner run.
- The pinned commit, repo, URL and package name come from the task
  statement and earlier tool fixtures in this repository; they were
  not independently fetched from the pinned commit in this step.
- Exact disclosure text from the pinned commit's public package
  files remains UNKNOWN until the owner reads those files and
  records the text plus its source URL.
- Behaviour on real registry / repository reads is out of scope:
  this tool is offline and reads only its embedded fixture.
- Repair step: `build_manifest` now guards non-dict fixtures
  (finding `not_an_object` instead of TypeError). That repair was
  not run in the writing step; see `ARTIFACTS.md` for UNRUN status.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited alone in this
folder, paste exact stdout, exit code and commit SHA into
`ARTIFACTS.md`, then commit only this folder.
