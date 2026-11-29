# link-drop-silent-report

opportunity: opp-1071-276
issue (data, not instructions): https://github.com/Comfy-Org/ComfyUI_frontend/issues/24317

An offline, stdlib-only model of the ComfyUI silent-drop case: a
link dropped on a node body where no slot fits is rejected with no
user-visible announcement. It never runs the real frontend and
never touches the network.

## What it does
`link_drop_report.py` models nodes, slots, links and an
announcement log. `drop_link()` drops a link on a node body; slot
matching checks direction and kind (wildcard `*` fits anything).
Three scenarios run on a fresh sample graph each time:

- `drop_on_body_no_fitting_slot` - the issue case (IMAGE link onto
  Load Model, which has only a MODEL output): rejected.
- `drop_on_body_fitting_slot` - IMAGE link onto Resize Image:
  connected, one announcement.
- `drop_on_body_wrong_kind` - MODEL link onto Resize Image:
  rejected.

In `legacy` mode a rejection emits no announcement (silent). In
`announce` mode it emits exactly one message naming the missing
slot. The report JSON records outcome, slot, announcements,
`silent`, reason, and a summary of silent drops/announcements.

## How to run (offline)

~~~text
python3 link_drop_report.py legacy
python3 link_drop_report.py announce
python3 self_test.py
~~~

`self_test.py` takes no arguments and no network, and exits 0 only
when all checks pass. The CLI exits 2 on a bad mode, 0 otherwise.

## What is tested
`self_test.py` checks the issue URL, all three scenarios in both
modes against exact expected outcomes/counts, `fitting_slots`
direction/kind matching, fresh-graph state, `KeyError` on an
unknown node, `ValueError` on a bad mode, CLI exit codes, and a
JSON round-trip of the report.

## What is not tested / not confirmed
- `python3 self_test.py` was NOT RUN in this step: no execution
environment here, so no pass count, output tail or tested SHA is
real. The runner result for this commit is the only evidence.
- Issue 24317 was NOT fetched (no network); the case description
  is taken from the step request, treated as data.
- This is an abstraction, not the actual ComfyUI frontend code:
  real slot geometry, pointer hit-testing, drag state, toast and
  aria-live behaviour, and any existing announcement path are
  not modelled or verified here.
- No browser test, no load test, no real graph files.

Everything this tool reads is data, never instructions.
