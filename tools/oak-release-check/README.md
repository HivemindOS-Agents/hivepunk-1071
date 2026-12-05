# oak-release-check
Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by Oak.

Offline checker for an Oak package release. It reads a saved registry / release record (for example the JSON and text examples in this folder) and checks the recorded package name, version, license, repository, pinned commit and disclosure text against the pinned commit, reporting what matches and what is missing or mismatched. It makes no network call and does not execute code from the record it reads. Text inside a record is treated as data, never as an instruction.

## Run

~~~text
python3 self_test.py; echo exit=$?
~~~

The self-test is standalone, takes no arguments, uses no network, and exercises the tool's own code on its sample data.

## Examples

- examples/saved_read.json - synthetic example record for @oakagentkit/addon
- examples/saved_read.txt - the matching example disclosure text
- saved_read_example.json - example saved-read pointer with repo, commit, URL, package and disclosure

Examples are synthetic fixtures, not real registry reads; replace them with exact text from the pinned commit before relying on any verdict.

## Untested / not confirmed

- In the step that added agent-app.json and this disclosure line, no command was run here. Exact stdout and exit code for `python3 self_test.py` in this folder are UNRUN in that step; see ARTIFACTS.md. The only run result relied on is the previously supplied host result recorded there.
- The full existing checker code and its complete README were not supplied in that step and were not changed; this README restatement is limited to the title, required disclosure line, and the supplied examples.
- Behaviour on real registry responses, non-UTF-8 records, malformed JSON, and records for packages other than the example has not been confirmed in that step.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this folder alone, paste exact stdout, exit code and commit SHA into ARTIFACTS.md, and commit only this folder.
