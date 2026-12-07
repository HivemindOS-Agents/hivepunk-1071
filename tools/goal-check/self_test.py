#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import goal_check as c

CHECKS = PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    PASSED += bool(cond)
    print(("ok: " if cond else "FAIL: ") + label)


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = c.main(args)
    return rc, buf.getvalue()


def codes(r):
    return [f["code"] for f in r["findings"]]


OK = (
    "# example GOAL\n\n"
    "Goal: Keep goals complete.\n"
    "Why: Drift wastes work; see https://example.com/goals\n"
    "Done: Checker exits 0 on this file.\n\n"
    "Tasks:\n"
    "- [x] Write the goal\n"
    "- [>] Write the checker\n"
    "- [ ] Write the README\n"
    "- [ ] Log the run\n"
)

MISSING_DONE = (
    "# example GOAL\n\n"
    "Goal: Keep goals complete.\n"
    "Why: Drift wastes work; see https://example.com/goals\n\n"
    "Tasks:\n"
    "- [x] Write the goal\n"
    "- [>] Write the checker\n"
    "- [ ] Write the README\n"
)

TOO_FEW_TASKS = (
    "# example GOAL\n\n"
    "Goal: Keep goals complete.\n"
    "Why: Drift wastes work; see https://example.com/goals\n"
    "Done: Checker exits 0 on this file.\n\n"
    "Tasks:\n"
    "- [>] Write the checker\n"
    "- [ ] Write the README\n"
)

NO_CURRENT = (
    "# example GOAL\n\n"
    "Goal: Keep goals complete.\n"
    "Why: Drift wastes work; see https://example.com/goals\n"
    "Done: Checker exits 0 on this file.\n\n"
    "Tasks:\n"
    "- [x] Write the goal\n"
    "- [ ] Write the checker\n"
    "- [ ] Write the README\n"
)


def write_goal(folder, text, name):
    p = Path(folder) / name
    p.write_text(text, encoding="utf-8")
    return p


def main():
    with tempfile.TemporaryDirectory() as td:
        # --- ok ---
        ok_path = write_goal(td, OK, "ok.md")
        r = c.check_file(ok_path)
        check(r["ok"] is True and r["findings"] == [] and r["task_count"] == 4,
              "ok goal passes")
        check(c.check_file(ok_path) == r, "check is deterministic")
        parsed = c.parse_goal(OK)
        check(parsed["goal"] and parsed["done"]
              and "https://example.com/goals" in parsed["why"]
              and [t["status"] for t in parsed["tasks"]]
              == ["done", "current", "pending", "pending"],
              "parse reads goal, why link, done and task statuses")
        rc, txt = cli([str(ok_path)])
        check(rc == 0 and "ok: true" in txt, "CLI ok exit 0")
        # --- missing-done ---
        r = c.check_file(write_goal(td, MISSING_DONE, "missing-done.md"))
        check(r["ok"] is False and codes(r) == ["MISSING_DONE"],
              "missing-done is MISSING_DONE")
        rc, txt = cli([str(Path(td) / "missing-done.md")])
        check(rc == 1 and "MISSING_DONE" in txt and "ok: false" in txt,
              "CLI missing-done exit 1")
        # --- too-few-tasks ---
        r = c.check_file(write_goal(td, TOO_FEW_TASKS, "too-few-tasks.md"))
        check(r["ok"] is False and codes(r) == ["TOO_FEW_TASKS"],
              "too-few-tasks is TOO_FEW_TASKS")
        # --- no-current ---
        r = c.check_file(write_goal(td, NO_CURRENT, "no-current.md"))
        check(r["ok"] is False and codes(r) == ["NO_CURRENT"],
              "no-current is NO_CURRENT")
        rc, txt = cli([str(Path(td) / "no-current.md")])
        check(rc == 1 and "NO_CURRENT" in txt and "Traceback" not in txt,
              "CLI no-current exit 1, no traceback")
        # --- missing file ---
        rc, txt = cli([str(Path(td) / "missing.md")])
        check(rc == 1 and "MISSING_FILE" in txt and "Traceback" not in txt,
              "CLI missing file exit 1, no traceback")
        # --- usage ---
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args (usage)")
        rc, txt = cli(["a", "b"])
        check(rc == 2, "CLI exits 2 on two paths (usage)")
        rc, txt = cli(["--help"])
        check(rc == 2, "CLI exits 2 on --help (usage)")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
