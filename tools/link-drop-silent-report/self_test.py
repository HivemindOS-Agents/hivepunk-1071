#!/usr/bin/env python3
"""Offline self-test for link_drop_report.py: no args, no network.

Runs the tool's own code on its sample graph and compares each
result with what should come out. Exits 0 only when every check
passes."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import link_drop_report as r

CHECKS = 0
PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    if cond:
        PASSED += 1
        print("ok: %s" % label)
    else:
        print("FAIL: %s" % label)


def main():
    legacy = r.run_scenarios("legacy")
    check(legacy["issue"] == r.ISSUE_URL, "report cites the issue URL")
    check(legacy["mode"] == "legacy", "legacy mode recorded")
    silent = legacy["scenarios"]["drop_on_body_no_fitting_slot"]
    check(silent["outcome"] == "rejected_silent", "issue case is a silent rejection")
    check(silent["announcements"] == [] and silent["silent"] is True,
          "issue case emits no announcement")
    check(silent["slot"] is None, "issue case connects to no slot")
    fitting = legacy["scenarios"]["drop_on_body_fitting_slot"]
    check(fitting["outcome"] == "connected" and fitting["slot"] == "image",
          "fitting slot connects to Resize Image.image")
    check(len(fitting["announcements"]) == 1, "a successful drop announces once")
    wrong = legacy["scenarios"]["drop_on_body_wrong_kind"]
    check(wrong["outcome"] == "rejected_silent" and wrong["silent"] is True,
          "wrong-kind drop is also silently rejected in legacy")
    check(legacy["summary"] == {"silent_drops": 2, "announcements_total": 1},
          "legacy summary counts 2 silent drops, 1 announcement")

    fixed = r.run_scenarios("announce")
    fsilent = fixed["scenarios"]["drop_on_body_no_fitting_slot"]
    check(fsilent["outcome"] == "rejected_announced" and fsilent["silent"] is False,
          "announce mode reports the rejection")
    check(len(fsilent["announcements"]) == 1
          and "no slot" in fsilent["announcements"][0],
          "announcement names the missing slot")
    check(fixed["summary"] == {"silent_drops": 0, "announcements_total": 3},
          "announce summary counts 0 silent drops, 3 announcements")

    graph = r.make_graph()
    resize = graph["resize"]
    fits = resize.fitting_slots({"kind": "INT", "target_direction": "input"})
    check([s.name for s in fits] == ["width"], "fitting_slots matches INT input only")
    check(resize.fitting_slots({"kind": "IMAGE", "target_direction": "output"}) == [],
          "fitting_slots rejects the wrong direction")
    check(graph["resize"].slots[0].link is None, "fresh graph starts unlinked")

    try:
        r.drop_link(r.make_graph(), {"kind": "IMAGE", "target_direction": "input",
                                     "source_node": "loader", "source_slot": "image"},
                    "missing_node")
        check(False, "unknown node raises KeyError")
    except KeyError:
        check(True, "unknown node raises KeyError")
    try:
        r.run_scenarios("loud")
        check(False, "bad mode raises ValueError")
    except ValueError:
        check(True, "bad mode raises ValueError")

    check(r.main(["link_drop_report.py", "bogus"]) == 2,
          "CLI exits 2 on a bad mode")
    check(r.main(["link_drop_report.py", "legacy"]) == 0,
          "CLI exits 0 on legacy mode")
    payload = json.loads(json.dumps(legacy))
    check(payload["summary"]["silent_drops"] == 2,
          "report survives a JSON round-trip")

    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
