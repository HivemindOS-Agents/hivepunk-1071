"""Folder-alone self-test for run_all_state. Run: python3 self_test.py"""
from run_all_state import RunAllState, simulate


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    # Correct mode: both finishes land, pending reaches 0, running clears.
    correct = simulate("correct")
    snap = correct.snapshot()
    check(snap["pending"] == 0, "correct mode must reach pending==0")
    check(snap["pending_stream_count"] == 0, "pending_stream_count must be 0")
    check(snap["running_all"] is False, "correct mode must clear running_all")
    check(snap["label"] == "Run All", "correct mode label must clear")
    check(snap["dropped_finishes"] == 0, "correct mode must drop no finishes")
    check(all(w["complete"] for w in snap["windows"]), "all windows complete")

    # Buggy mode: second finish is dropped, state stays stuck like #22470.
    buggy = simulate("buggy")
    bsnap = buggy.snapshot()
    check(bsnap["pending"] > 0, "buggy mode must stay pending>0")
    check(bsnap["running_all"] is True, "buggy mode must stay running")
    check(bsnap["label"] == "Executing all 2 windows", "buggy label must stay stuck")
    check(bsnap["dropped_finishes"] == 1, "buggy mode must drop exactly one finish")
    check(sum(w["complete"] for w in bsnap["windows"]) == 1, "only first window complete")

    # Step-by-step transitions, not just the final snapshot.
    state = RunAllState(mode="correct")
    state.start_all()
    check(state.pending == 2 and state.running_all, "start sets pending=2")
    check(state.finish_window("A") is True, "first finish accepted")
    check(state.pending == 1 and state.running_all, "after A: pending=1, still running")
    check(state.finish_window("B") is True, "second finish accepted in correct mode")
    check(state.pending == 0 and not state.running_all, "after B: done")

    # Unknown window and bad mode are rejected, not silently ignored.
    try:
        state.finish_window("Z")
    except KeyError:
        pass
    else:
        raise AssertionError("unknown window must raise KeyError")
    try:
        RunAllState(mode="nope")
    except ValueError:
        pass
    else:
        raise AssertionError("bad mode must raise ValueError")

    # A single window still completes cleanly in correct mode.
    single = simulate("correct", window_names=("only",))
    check(single.pending == 0 and not single.running_all, "single window completes")

    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
