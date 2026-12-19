"""Stdlib-only model of Playground 'Run All' completion state.

Context: Langfuse issue #22470 reports split-screen Playground showing
'Executing all 2 windows' after both streams have finished.

This module models that defect in state terms only: per-window flags
plus a pending-stream count. It does not model network, timing, or UI.

Modes:
  correct - every stream finish decrements pending, marks its window
            complete, and clears running state when pending reaches 0.
  buggy   - a finish arriving after another window is already complete
            is dropped (no decrement, no flag change), so pending
            stays > 0 and the running label stays stuck.
"""
from __future__ import annotations

import argparse
import json


class Window:
    def __init__(self, name: str) -> None:
        self.name = name
        self.status = "idle"  # idle | running | complete

    @property
    def complete(self) -> bool:
        return self.status == "complete"

    def snapshot(self) -> dict:
        return {"name": self.name, "status": self.status, "complete": self.complete}


class RunAllState:
    def __init__(self, mode: str = "correct", window_names=("A", "B")) -> None:
        if mode not in ("correct", "buggy"):
            raise ValueError("mode must be 'correct' or 'buggy'")
        if not window_names:
            raise ValueError("at least one window is required")
        self.mode = mode
        self.windows = {name: Window(name) for name in window_names}
        self.pending = 0
        self.running_all = False
        self.dropped_finishes = 0

    @property
    def pending_stream_count(self) -> int:
        return self.pending

    def start_all(self) -> None:
        for window in self.windows.values():
            window.status = "running"
        self.pending = len(self.windows)
        self.running_all = True
        self.dropped_finishes = 0

    def finish_window(self, name: str) -> bool:
        """Record one stream finish. Returns False if the finish was dropped."""
        if name not in self.windows:
            raise KeyError(name)
        window = self.windows[name]
        if not self.running_all or window.complete:
            return False
        if self.mode == "buggy" and any(w.complete for w in self.windows.values()):
            # Buggy guard: a later finish is ignored once any window is
            # already complete, so its pending slot is never released.
            self.dropped_finishes += 1
            return False
        window.status = "complete"
        self.pending = max(0, self.pending - 1)
        if self.pending == 0:
            self.running_all = False
        return True

    def label(self) -> str:
        if self.running_all:
            return "Executing all %d windows" % len(self.windows)
        return "Run All"

    def snapshot(self) -> dict:
        return {
            "mode": self.mode,
            "pending": self.pending,
            "pending_stream_count": self.pending_stream_count,
            "running_all": self.running_all,
            "label": self.label(),
            "dropped_finishes": self.dropped_finishes,
            "windows": [w.snapshot() for w in self.windows.values()],
        }


def simulate(mode: str, window_names=("A", "B")) -> RunAllState:
    state = RunAllState(mode=mode, window_names=window_names)
    state.start_all()
    for name in window_names:
        state.finish_window(name)
    return state


def main() -> int:
    parser = argparse.ArgumentParser(description="Model Run All completion state")
    parser.add_argument("--mode", choices=("correct", "buggy"), default="correct")
    args = parser.parse_args()
    print(json.dumps(simulate(args.mode).snapshot(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
