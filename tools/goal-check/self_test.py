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
    "# goal-check - GOAL\n\n"
    "Goal: Ship a tiny checker.\n"
    "Why: Goals drift; see https://example.com/repo for context.\n"
    "Done: checker exits 0 on a complete GOAL.md.\n\n"
    "Tasks:\n"
    "- [x] Write the checker\n"
    "- [>] Add summary flag\n"
    "- [ ] Update README\n"
    "- [ ] Owner runs self_test.py\n"
)

BAD = (
    "# GOAL\n\n"
    "Goal: Ship a tiny checker.\n"
    "Why: Goals drift; see https://example.com/repo for context.\n\n"
    "Tasks:\n"
    "- [ ] Write the checker\n"
    "- [ ] Update README\n"
)

NO_CURRENT = (
    "# GOAL\n\n"
    "Goal: Ship a tiny checker.\n"
    "Why: Goals drift; see https://example.com/repo for context.\n"
    "Done: checker exits 0.\n\n"
    "Tasks:\n"
    "- [x] Write the checker\n"
    "- [ ] Add summary flag\n"
    "- [ ] Update README\n"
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
        check(r["ok"] is True and r["findings"] == [] and r["total_tasks"] == 4,
              "ok goal passes with 4 tasks")
        check(c.check_file(ok_path) == r, "check is deterministic")
        check(r["summary"] == {"total_goals": 1, "total_tasks": 4,
                               "by_code": {"MALFORMED": 0, "MISSING_GOAL": 0, "MISSING_WHY": 0,
                                           "MISSING_DONE": 0, "MISSING_TASKS": 0, "TOO_FEW_TASKS": 0,
                                           "TOO_MANY_TASKS": 0, "NO_CURRENT": 0, "MULTIPLE_CURRENT": 0,
                                           "DUPLICATE_TASK": 0},
                               "by_status": {"pending": 2, "done": 1, "current": 1}},
              "summary on ok file is total_goals 1, total_tasks 4, zero codes, status counts")
        parsed = c.parse_goal(OK)
        check(len(parsed["tasks"]) == 4 and parsed["tasks"][1]["status"] == "current",
              "parse reads task markers")
        rc, txt = cli([str(ok_path)])
        check(rc == 0 and "ok: true" in txt, "CLI ok exit 0")
        # --- summary on ok file ---
        rc, txt = cli(["--summary", str(ok_path)])
        check(rc == 0 and "total_goals: 1" in txt and "total_tasks: 4" in txt
              and "MISSING_DONE: 0" in txt and "MALFORMED: 0" in txt
              and "DUPLICATE_TASK: 0" in txt
              and "pending: 2" in txt and "done: 1" in txt and "current: 1" in txt,
              "CLI --summary on ok file prints totals, zero counts and status counts")
        rc, txt = cli([str(ok_path), "--summary"])
        check(rc == 0 and "total_tasks: 4" in txt, "CLI --summary after path works")
        # --- bad file ---
        bad_path = write_goal(td, BAD, "bad.md")
        r = c.check_file(bad_path)
        check(r["ok"] is False and "MISSING_DONE" in codes(r)
              and "TOO_FEW_TASKS" in codes(r) and "NO_CURRENT" in codes(r),
              "bad file is MISSING_DONE, TOO_FEW_TASKS and NO_CURRENT")
        check(r["summary"]["total_goals"] == 1 and r["summary"]["total_tasks"] == 2
              and r["summary"]["by_code"]["MISSING_DONE"] == 1
              and r["summary"]["by_code"]["TOO_FEW_TASKS"] == 1
              and r["summary"]["by_code"]["NO_CURRENT"] == 1
              and r["summary"]["by_code"]["DUPLICATE_TASK"] == 0
              and r["summary"]["by_status"] == {"pending": 2, "done": 0, "current": 0},
              "summary on bad file counts by finding code and total goals/tasks")
        # --- summary on bad file ---
        rc, txt = cli(["--summary", str(bad_path)])
        check(rc == 1 and "total_goals: 1" in txt and "total_tasks: 2" in txt
              and "MISSING_DONE: 1" in txt and "TOO_FEW_TASKS: 1" in txt
              and "NO_CURRENT: 1" in txt and "MALFORMED: 0" in txt
              and "DUPLICATE_TASK: 0" in txt
              and "pending: 2" in txt and "ok: false" in txt and "Traceback" not in txt,
              "CLI --summary on bad file prints counts, exit 1, no traceback")
        rc, txt = cli(["--summary", str(Path(td) / "missing.md")])
        check(rc == 1 and "total_goals: 0" in txt and "total_tasks: 0" in txt
              and "MISSING_FILE" in txt and "Traceback" not in txt,
              "CLI --summary missing file exit 1, totals 0, no traceback")
        # --- specific codes ---
        r = c.check_file(write_goal(td, NO_CURRENT, "nocurrent.md"))
        check(r["ok"] is False and codes(r) == ["NO_CURRENT"],
              "no-current is NO_CURRENT only")
        r = c.check_text(OK.replace("https://example.com/repo", "the repo page"))
        check("MISSING_WHY" in codes(r), "why without link is MISSING_WHY")
        r = c.check_text(OK.replace("- [>] Add summary flag", "- [>] Add summary flag\n- [>] Extra current"))
        check("MULTIPLE_CURRENT" in codes(r) and "TOO_MANY_TASKS" in codes(r),
              "two current and six tasks flagged")
        r = c.check_text(OK.replace("- [ ] Update README", "- [?] Update README"))
        check("MALFORMED" in codes(r), "bad marker is MALFORMED")
        rc, txt = cli([str(Path(td) / "missing.md")])
        check(rc == 1 and "MISSING_FILE" in txt and "Traceback" not in txt,
              "CLI missing file exit 1, no traceback")
        # --- duplicate task titles ---
        check(c.normalise_title("  Update   README. ") == "update readme",
              "normalise_title lowercases, collapses space, strips punctuation")
        check(c.normalise_title("Update README") != c.normalise_title("Update docs"),
              "normalise_title keeps distinct titles distinct")
        dup = OK.replace("- [ ] Update README", "- [ ] Write the checker")
        r = c.check_text(dup)
        check(r["ok"] is False and codes(r) == ["DUPLICATE_TASK"]
              and r["summary"]["by_code"]["DUPLICATE_TASK"] == 1
              and "write the checker" in r["findings"][0]["detail"],
              "exact duplicate task title is DUPLICATE_TASK once")
        dup2 = OK.replace("- [ ] Update README", "- [ ]  WRITE   THE CHECKER.")
        r = c.check_text(dup2)
        check(codes(r) == ["DUPLICATE_TASK"]
              and r["summary"]["by_code"]["DUPLICATE_TASK"] == 1,
              "case/space/punctuation duplicate is DUPLICATE_TASK")
        dup_path = write_goal(td, dup, "dup.md")
        rc, txt = cli(["--summary", str(dup_path)])
        check(rc == 1 and "DUPLICATE_TASK: 1" in txt and "total_tasks: 4" in txt
              and "ok: false" in txt and "Traceback" not in txt,
              "CLI --summary on duplicate file prints DUPLICATE_TASK: 1, exit 1")
        triple = OK.replace("- [ ] Update README", "- [ ] Write the checker") \
                     .replace("- [ ] Owner runs self_test.py", "- [ ] write the checker")
        r = c.check_text(triple)
        check(codes(r) == ["DUPLICATE_TASK"]
              and r["summary"]["by_code"]["DUPLICATE_TASK"] == 1,
              "three copies of one title is one DUPLICATE_TASK finding")
        two_pairs = ("Goal: G.\nWhy: see https://example.com\nDone: D.\n\nTasks:\n"
                     "- [x] Alpha\n- [>] Beta\n- [ ] alpha\n- [ ] BETA\n")
        r = c.check_text(two_pairs)
        check(codes(r) == ["DUPLICATE_TASK", "DUPLICATE_TASK"]
              and r["summary"]["by_code"]["DUPLICATE_TASK"] == 2,
              "two duplicated titles give two DUPLICATE_TASK findings")
        check("DUPLICATE_TASK" not in codes(c.check_text(OK)),
              "distinct task titles are not DUPLICATE_TASK")
        # --- usage ---
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args (usage)")
        rc, txt = cli(["a", "b"])
        check(rc == 2, "CLI exits 2 on two paths (usage)")
        rc, txt = cli(["--help"])
        check(rc == 2, "CLI exits 2 on --help (usage)")
        rc, txt = cli(["--summary"])
        check(rc == 2, "CLI exits 2 on --summary alone (usage)")
        rc, txt = cli(["--summary", "--summary", str(ok_path)])
        check(rc == 2, "CLI exits 2 on duplicate --summary (usage)")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
