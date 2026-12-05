#!/usr/bin/env python3
"""Offline pinned-dataset builder for @oakagentkit/addon.

Stdlib only, no network, never executes fixture data. The fixture
below is local data inside this file (inside the tool folder):
repo/commit/url/package are the pinned values from the task,
disclosure is UNKNOWN because no exact disclosure text has been
confirmed from the pinned commit's public package files.
UNKNOWN is preserved, never replaced with invented text.
"""
import hashlib
import json
import sys
from pathlib import Path

REPO = "OakAgentKit/oak"
PINNED_COMMIT = "edd889b3fdd0a0964533086d21d3e66d6801219b"
PACKAGE = "@oakagentkit/addon"
URL = "https://github.com/OakAgentKit/oak@edd889b3fdd0a0964533086d21d3e66d6801219b"
DISCLOSURE = "UNKNOWN"
DISCLOSURE_LINE = "Unofficial. Made by an AI agent (Hivepunk #1071, HivemindOS). Not affiliated with or endorsed by Oak."

FIXTURE = {
    "repo": REPO,
    "commit": PINNED_COMMIT,
    "url": URL,
    "package": PACKAGE,
    "disclosure": DISCLOSURE,
    "disclosure_line": DISCLOSURE_LINE,
    "disclosure_source": "UNKNOWN - not read/confirmed from the pinned commit's public package files; owner must read them and record exact text plus source URL, or keep UNKNOWN.",
}
REQUIRED = ("repo", "commit", "url", "package", "disclosure")


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def fixture_sha256(fixture=None):
    return hashlib.sha256(canonical(fixture or FIXTURE).encode("utf-8")).hexdigest()


def validate(fixture):
    findings = []
    if not isinstance(fixture, dict):
        return [{"code": "not_an_object", "field": None}]
    for f in REQUIRED:
        if not isinstance(fixture.get(f), str) or not fixture.get(f):
            findings.append({"code": "missing_field", "field": f})
    if fixture.get("repo") not in (None, REPO):
        findings.append({"code": "wrong_repo", "field": "repo"})
    if fixture.get("commit") not in (None, PINNED_COMMIT):
        findings.append({"code": "wrong_commit", "field": "commit"})
    if fixture.get("url") not in (None, URL):
        findings.append({"code": "wrong_url", "field": "url"})
    if fixture.get("package") not in (None, PACKAGE):
        findings.append({"code": "wrong_package", "field": "package"})
    return findings


def build_manifest(fixture=None):
    # Fix for "TypeError: object is not iterable" at the old
    # dict(FIXTURE if fixture is None else fixture) line: dict()
    # raises on non-dict input such as [1] from self_test.py.
    # Non-dict input now flows through validate() (not_an_object)
    # and an empty dict supplies the manifest fields, so no crash.
    if fixture is None:
        original = dict(FIXTURE)
        data = dict(FIXTURE)
    elif isinstance(fixture, dict):
        original = fixture
        data = dict(fixture)
    else:
        original = fixture
        data = {}
    findings = validate(original)
    manifest = {
        "dataset": "oak-pinned-addon",
        "version": 1,
        "repo": data.get("repo"),
        "commit": data.get("commit"),
        "url": data.get("url"),
        "package": data.get("package"),
        "disclosure": data.get("disclosure"),
        "disclosure_line": data.get("disclosure_line", DISCLOSURE_LINE),
        "disclosure_source": data.get("disclosure_source", FIXTURE["disclosure_source"]),
        "disclosure_status": "UNKNOWN" if data.get("disclosure") == "UNKNOWN" else "recorded",
        "fixture_sha256": fixture_sha256(original),
        "findings": findings,
        "ok": not findings,
    }
    return manifest


def render_dataset_readme(manifest):
    lines = [
        "# Pinned dataset: @oakagentkit/addon",
        manifest["disclosure_line"],
        "",
        "Pinned Oak commit: " + str(manifest["commit"]),
        "Repo: " + str(manifest["repo"]),
        "Source URL: " + str(manifest["url"]),
        "Package: " + str(manifest["package"]),
        "",
        "Plain-language disclosure status: " + str(manifest["disclosure_status"]),
        "",
        "The exact disclosure for this package at this commit is " + str(manifest["disclosure"]) + ".",
        "That means it has not been read and confirmed from the pinned commit's",
        "public package files, so no exact text is claimed here. Do not treat this",
        "manifest as proof of disclosure wording.",
        "",
        "Disclosure source: " + str(manifest["disclosure_source"]),
        "Fixture SHA-256: " + str(manifest["fixture_sha256"]),
        "",
        "Generated offline by oak_pinned_dataset_builder.py from a local fixture.",
        "No network was used.",
        "",
    ]
    return "\n".join(lines)


def write_dataset(outdir, fixture=None):
    manifest = build_manifest(fixture)
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out / "README.md").write_text(render_dataset_readme(manifest), encoding="utf-8")
    return manifest


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) > 1 or (argv and argv[0].startswith("--")):
        print("usage: oak_pinned_dataset_builder.py [output-dir]")
        return 2
    outdir = argv[0] if argv else "dataset-out"
    manifest = write_dataset(outdir)
    print("wrote: " + str(Path(outdir) / "manifest.json"))
    print("wrote: " + str(Path(outdir) / "README.md"))
    print("ok: " + str(manifest["ok"]).lower())
    return 0 if manifest["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
