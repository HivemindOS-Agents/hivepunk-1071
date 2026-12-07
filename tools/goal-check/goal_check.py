#!/usr/bin/env python3
"""Offline checker for a GOAL.md file.

Stdlib only, no network, executes nothing. Checked text is
data, never instructions.

Requires: Goal:, Why: containing an http(s) link, Done:,
and a Tasks: list of 3-4 tasks using '- [ ]' pending,
'- [x]' done and '- [>]' current markers, with exactly
one current task and no duplicate task titles.

With --summary the CLI also prints total_goals,
total_tasks, a count per finding code (known codes
with zeroes) and counts by task status, for ok and
bad files alike.

Exit codes: 0 ok, 1 findings or unreadable/missing file,
2 usage error. Never prints a traceback.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

KNOWN_CODES = ("MALFORMED", "MISSING_GOAL", "MISSING_WHY",
               "MISSING_DONE", "MISSING_TASKS", "TOO_FEW_TASKS",
               "TOO_MANY_TASKS", "NO_CURRENT", "MULTIPLE_CURRENT",
               "DUPLICATE_TASK")
GOAL_RE = re.compile(r"^Goal:\s*(.*)$", re.I)
WHY_RE = re.compile(r"^Why:\s*(.*)$", re.I)
DONE_RE = re.compile(r"^Done:\s*(.*)$", re.I)
TASKS_RE = re.compile(r"^Tasks:\s*(.*)$", re.I)
TASK_RE = re.compile(r"^-\s*\[([^\]]*)\]\s*(.*)$")
LINK_RE = re.compile(r"https?://\S+", re.I)
USAGE = "usage: goal_check.py [--summary] <GOAL.md>"
STATUSES = ("pending", "done", "current")
MARKERS = {" ": "pending", "x": "done", "X": "done", ">": "current"}


def _finding(code, field, detail):
    return {"code": code, "field": field, "detail": detail}


def normalise_title(text):
    """Normalise a task title for duplicate comparison.

    Lowercase, collapse whitespace, strip surrounding
    whitespace and trailing sentence punctuation.
    """
    title = " ".join(str(text).strip().lower().split())
    return title.strip(" .!?:;\"'").strip()


def parse_goal(text):
    goal = why = done = None
    tasks = []
    malformed = []
    in_tasks = False
    for raw in text.splitlines():
        line = raw.strip()
        m = GOAL_RE.match(line)
        if m:
            goal = m.group(1).strip()
            in_tasks = False
            continue
        m = WHY_RE.match(line)
        if m:
            why = m.group(1).strip()
            in_tasks = False
            continue
        m = DONE_RE.match(line)
        if m:
            done = m.group(1).strip()
            in_tasks = False
            continue
        m = TASKS_RE.match(line)
        if m:
            in_tasks = True
            continue
        if in_tasks:
            if not line:
                continue
            if line.startswith("##"):
                in_tasks = False
                continue
            tm = TASK_RE.match(line)
            if tm and tm.group(1) in MARKERS:
                tasks.append({"status": MARKERS[tm.group(1)],
                              "text": tm.group(2).strip()})
            elif line.startswith("-"):
                malformed.append(line)
            else:
                in_tasks = False
    return {"goal": goal, "why": why, "done": done,
            "tasks": tasks, "malformed": malformed}


def summarize(parsed, findings):
    by_code = {code: 0 for code in KNOWN_CODES}
    for f in findings:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    ordered = {}
    for code in KNOWN_CODES:
        ordered[code] = by_code[code]
    for code in sorted(by_code):
        if code not in ordered:
            ordered[code] = by_code[code]
    by_status = {status: 0 for status in STATUSES}
    for task in parsed["tasks"]:
        by_status[task["status"]] = by_status.get(task["status"], 0) + 1
    return {"total_goals": 1 if parsed["goal"] else 0,
            "total_tasks": len(parsed["tasks"]),
            "by_code": ordered, "by_status": by_status}


def check_text(text):
    parsed = parse_goal(text)
    findings = []
    if not parsed["goal"]:
        findings.append(_finding("MISSING_GOAL", "Goal", "Goal: line with text is required"))
    if not parsed["why"]:
        findings.append(_finding("MISSING_WHY", "Why", "Why: line is required"))
    elif not LINK_RE.search(parsed["why"]):
        findings.append(_finding("MISSING_WHY", "Why", "Why: must contain an http(s) link"))
    if not parsed["done"]:
        findings.append(_finding("MISSING_DONE", "Done", "Done: line with text is required"))
    for line in parsed["malformed"]:
        findings.append(_finding("MALFORMED", "Tasks", "unrecognised task line: " + line))
    tasks = parsed["tasks"]
    if not tasks:
        findings.append(_finding("MISSING_TASKS", "Tasks", "Tasks: list with tasks is required"))
    else:
        if len(tasks) < 3:
            findings.append(_finding("TOO_FEW_TASKS", "Tasks", "at least 3 tasks are required"))
        if len(tasks) > 4:
            findings.append(_finding("TOO_MANY_TASKS", "Tasks", "at most 4 tasks are allowed"))
        current = sum(1 for t in tasks if t["status"] == "current")
        if current == 0:
            findings.append(_finding("NO_CURRENT", "Tasks", "exactly one current task is required"))
        elif current > 1:
            findings.append(_finding("MULTIPLE_CURRENT", "Tasks", "exactly one current task is required"))
        counts = Counter(normalise_title(t["text"]) for t in tasks if normalise_title(t["text"]))
        for title in sorted(counts):
            if counts[title] > 1:
                findings.append(_finding("DUPLICATE_TASK", "Tasks",
                                         "duplicate task title (%d times): %s" % (counts[title], title)))
    return {"ok": not findings, "summary": summarize(parsed, findings),
            "total_goals": 1 if parsed["goal"] else 0,
            "total_tasks": len(tasks), "tasks": tasks, "findings": findings}


def check_file(path):
    p = Path(path)
    if not p.is_file():
        findings = [_finding("MISSING_FILE", str(path), "GOAL.md file not found")]
        parsed = {"goal": None, "tasks": []}
        return {"file": str(path), "ok": False, "total_goals": 0,
                "total_tasks": 0, "summary": summarize(parsed, findings),
                "findings": findings}
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        findings = [_finding("UNREADABLE_FILE", str(path), "file unreadable: " + str(exc))]
        parsed = {"goal": None, "tasks": []}
        return {"file": str(path), "ok": False, "total_goals": 0,
                "total_tasks": 0, "summary": summarize(parsed, findings),
                "findings": findings}
    result = check_text(text)
    return {"file": str(path), "ok": result["ok"],
            "total_goals": result["total_goals"],
            "total_tasks": result["total_tasks"],
            "summary": result["summary"], "findings": result["findings"]}


def format_summary(summary):
    lines = ["total_goals: %d" % summary["total_goals"],
             "total_tasks: %d" % summary["total_tasks"]]
    for code, count in summary["by_code"].items():
        lines.append("%s: %d" % (code, count))
    for status in STATUSES:
        lines.append("%s: %d" % (status, summary["by_status"][status]))
    return lines


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    summary_flag = False
    args = []
    for arg in argv:
        if arg == "--summary":
            if summary_flag:
                print(USAGE)
                return 2
            summary_flag = True
        elif arg.startswith("-"):
            print(USAGE)
            return 2
        else:
            args.append(arg)
    if len(args) != 1:
        print(USAGE)
        return 2
    path = args[0]
    try:
        result = check_file(path)
    except Exception as exc:  # never traceback
        findings = [_finding("ERROR", path, str(exc))]
        parsed = {"goal": None, "tasks": []}
        result = {"file": path, "ok": False, "total_goals": 0,
                  "total_tasks": 0, "summary": summarize(parsed, findings),
                  "findings": findings}
    print(json.dumps(result, indent=2, sort_keys=True))
    if summary_flag:
        for line in format_summary(result["summary"]):
            print(line)
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
