#!/usr/bin/env python3
"""Reproduce a ComfyUI-style silent link-drop, offline and stdlib-only.

Case modelled from https://github.com/Comfy-Org/ComfyUI_frontend/issues/24317
(a link dropped on a node body where no slot fits): the drop is
rejected, yet nothing is announced to the user. This module models
nodes, slots, links and an announcement channel; it never touches
the real ComfyUI frontend, a browser, or the network.

Modes:
  legacy   - a rejected drop emits no announcement (the bug case).
  announce - a rejected drop emits one user-visible announcement.
"""
import json
import sys

ISSUE_URL = "https://github.com/Comfy-Org/ComfyUI_frontend/issues/24317"
MODES = ("legacy", "announce")


class Slot:
    def __init__(self, name, kind, direction, link=None):
        self.name = name
        self.kind = kind            # e.g. "IMAGE", "MODEL", "*" wildcard
        self.direction = direction  # "input" or "output"
        self.link = link            # linked slot name or None


class Node:
    def __init__(self, node_id, title, slots=()):
        self.id = node_id
        self.title = title
        self.slots = list(slots)

    def fitting_slots(self, link):
        """Slots on this node the link could legally connect to."""
        out = []
        for slot in self.slots:
            if slot.direction != link["target_direction"]:
                continue
            if slot.kind not in (link["kind"], "*") and link["kind"] != "*":
                continue
            out.append(slot)
        return out


class AnnouncementLog:
    """Records every user-visible announcement emitted by a drop."""
    def __init__(self):
        self.entries = []

    def announce(self, message):
        self.entries.append(message)

    def __len__(self):
        return len(self.entries)


def make_graph():
    """Small sample graph used by the CLI and the self-test."""
    return {
        "loader": Node("loader", "Load Image", [
            Slot("image", "IMAGE", "output"),
            Slot("mask", "MASK", "output"),
        ]),
        "resize": Node("resize", "Resize Image", [
            Slot("image", "IMAGE", "input"),
            Slot("width", "INT", "input"),
        ]),
        "model_loader": Node("model_loader", "Load Model", [
            Slot("model", "MODEL", "output"),
        ]),
    }


def drop_link(graph, link, target_node_id, on_body=True, mode="legacy"):
    """Drop `link` aimed at `target_node_id`; return a verdict dict.

    link: {kind, target_direction, source_node, source_slot}
    on_body=True means the pointer lands on the node body (not on a
    specific slot), so only fitting_slots() can rescue the drop.
    A drop with no fitting slot is rejected; `mode` decides whether
    that rejection is announced.
    """
    if mode not in MODES:
        raise ValueError("mode must be one of %r" % (MODES,))
    if target_node_id not in graph:
        raise KeyError("unknown node: %s" % target_node_id)
    log = AnnouncementLog()
    node = graph[target_node_id]
    fitting = node.fitting_slots(link)
    if fitting:
        slot = fitting[0]
        slot.link = link["source_node"] + ":" + link["source_slot"]
        message = "Connected %s to %s.%s" % (
            link["kind"], node.title, slot.name)
        log.announce(message)
        return {"outcome": "connected", "node": node.id,
                "slot": slot.name, "announcements": list(log.entries),
                "silent": False}
    reason = "%s has no slot that fits a %s %s link" % (
        node.title, link["kind"], link["target_direction"])
    if mode == "announce":
        log.announce("Could not connect: " + reason)
        return {"outcome": "rejected_announced", "node": node.id,
                "slot": None, "announcements": list(log.entries),
                "silent": False, "reason": reason}
    return {"outcome": "rejected_silent", "node": node.id,
            "slot": None, "announcements": [],
            "silent": True, "reason": reason}


def run_scenarios(mode="legacy"):
    """The issue case plus two controls, each on a fresh graph."""
    image_link = {"kind": "IMAGE", "target_direction": "input",
                  "source_node": "loader", "source_slot": "image"}
    model_link = {"kind": "MODEL", "target_direction": "input",
                  "source_node": "model_loader", "source_slot": "model"}
    silent = drop_link(make_graph(), image_link, "model_loader",
                       on_body=True, mode=mode)
    fitting = drop_link(make_graph(), image_link, "resize",
                        on_body=True, mode=mode)
    wrong_kind = drop_link(make_graph(), model_link, "resize",
                           on_body=True, mode=mode)
    return {"issue": ISSUE_URL, "mode": mode,
            "scenarios": {
                "drop_on_body_no_fitting_slot": silent,
                "drop_on_body_fitting_slot": fitting,
                "drop_on_body_wrong_kind": wrong_kind,
            },
            "summary": {
                "silent_drops": sum(1 for s in (silent, fitting, wrong_kind)
                                   if s["silent"]),
                "announcements_total": sum(len(s["announcements"])
                                           for s in (silent, fitting, wrong_kind)),
            }}


def main(argv):
    mode = argv[1] if len(argv) > 1 else "legacy"
    if mode not in MODES:
        print("usage: python3 link_drop_report.py [legacy|announce]")
        return 2
    print(json.dumps(run_scenarios(mode), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
