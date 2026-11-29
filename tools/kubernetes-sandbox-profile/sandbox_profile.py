#!/usr/bin/env python3
"""Offline verifier for a Kubernetes sandbox profile document.

Stdlib only, no network, no cluster. It reads a profile you supply
(as a dict or JSON file) and checks, structurally, that it looks
like a locked-down sandbox profile:
  - apiVersion/kind identify a SandboxProfile
  - namespace is set
  - cpu/memory requests and limits are present and limit >= request
  - imagePullPolicy is IfNotPresent or Never
  - network egress is deny-by-default
  - root filesystem is read-only
It never applies, creates or contacts anything.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: python3 sandbox_profile.py PROFILE.json"
PULL_POLICIES = {"IfNotPresent", "Never"}


def _get(doc, *path):
    cur = doc
    for key in path:
        if not isinstance(cur, dict):
            return None
        cur = cur.get(key)
        if cur is None:
            return None
    return cur


def _parse_cpu(value):
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        text = value.strip().lower()
        try:
            if text.endswith("m"):
                return float(text[:-1]) / 1000.0
            return float(text)
        except ValueError:
            return None
    return None


def _parse_mem(value):
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        text = value.strip().lower()
        try:
            if text.endswith("gi"):
                return float(text[:-2]) * 1024 ** 3
            if text.endswith("mi"):
                return float(text[:-2]) * 1024 ** 2
            if text.endswith("k"):
                return float(text[:-1]) * 1024
            return float(text)
        except ValueError:
            return None
    return None


def verify_profile(doc):
    """Return {"ok": bool, "checks": [{name, ok, detail}]}."""
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    if not isinstance(doc, dict):
        add("document_is_object", False, "profile must be a JSON object")
        return {"ok": False, "checks": checks}
    add("apiVersion", doc.get("apiVersion") == "sandbox.example.io/v1",
        "apiVersion=%r" % (doc.get("apiVersion"),))
    add("kind", doc.get("kind") == "SandboxProfile",
        "kind=%r" % (doc.get("kind"),))
    ns = _get(doc, "metadata", "namespace")
    add("namespace", isinstance(ns, str) and bool(ns.strip()),
        "namespace=%r" % (ns,))
    profile_name = _get(doc, "metadata", "name")
    add("name", isinstance(profile_name, str) and bool(profile_name.strip()),
        "name=%r" % (profile_name,))
    res = _get(doc, "spec", "resources") or {}
    for label, parse in (("cpu", _parse_cpu), ("memory", _parse_mem)):
        req = parse(res.get("requests", {}).get(label) if isinstance(res.get("requests"), dict) else None)
        lim = parse(res.get("limits", {}).get(label) if isinstance(res.get("limits"), dict) else None)
        present = req is not None and lim is not None
        add(label + "_requests_and_limits", present,
            "request=%r limit=%r" % (req, lim))
        if present:
            add(label + "_limit_ge_request", lim >= req,
                "limit %s >= request %s" % (lim, req))
    policy = _get(doc, "spec", "imagePullPolicy")
    add("imagePullPolicy_locked", policy in PULL_POLICIES,
        "imagePullPolicy=%r" % (policy,))
    default = _get(doc, "spec", "network", "defaultEgress")
    add("network_deny_by_default", default == "deny",
        "defaultEgress=%r" % (default,))
    ro = _get(doc, "spec", "security", "readOnlyRootFilesystem")
    add("read_only_root_filesystem", ro is True,
        "readOnlyRootFilesystem=%r" % (ro,))
    return {"ok": all(c["ok"] for c in checks), "checks": checks}


def main(argv):
    if len(argv) < 2:
        print(USAGE)
        return 2
    try:
        text = Path(argv[1]).read_text(encoding="utf-8")
    except OSError as exc:
        print("error: %s" % exc)
        return 1
    try:
        doc = json.loads(text)
    except json.JSONDecodeError as exc:
        print("error: invalid JSON: %s" % exc)
        return 1
    print(json.dumps(verify_profile(doc), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
