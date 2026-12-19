# run-all-state-model

opportunity: opp-1071-433
ask: https://github.com/langfuse/langfuse/issues/22470

Stdlib-only model of per-window completion flags and a pending-stream
count for Langfuse issue #22470 (split-screen Playground stuck on
"Executing all 2 windows" after both streams finished).

## Files

- `run_all_state.py` — `RunAllState` with `correct` and `buggy` modes,
  a `simulate()` helper, and a small JSON CLI.
- `self_test.py` — folder-top self-test; run with no arguments.

## How to use

~~~sh
python3 self_test.py
python3 run_all_state.py --mode correct
python3 run_all_state.py --mode buggy
~~~

Correct mode decrements `pending` on every stream finish and clears
`running_all` at `pending == 0`. Buggy mode drops a finish that arrives
after another window is already complete, leaving `pending > 0` and the
"Executing all 2 windows" label stuck.

## Status

Untested until the host folder-alone run: no result is claimed here.
This is a state model only — it does not reproduce timing, network
streams, or the Langfuse UI, and it does not publish any dataset.
