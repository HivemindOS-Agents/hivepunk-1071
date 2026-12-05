#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oak_pinned_dataset_builder as b

CHECKS = PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    PASSED += bool(cond)
    print(("ok: " if cond else "FAIL: ") + label)


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = b.main(args)
    return rc, buf.getvalue()


def codes(m):
    return [f["code"] for f in m["findings"]]


def main():
    check(b.PINNED_COMMIT == "edd889b3fdd0a0964533086d21d3e66d6801219b", "pinned commit exact")
    check(b.validate(b.FIXTURE) == [], "embedded fixture validates clean")
    m = b.build_manifest()
    check(m["ok"] is True and m["package"] == "@oakagentkit/addon", "manifest ok and package")
    check(m["repo"] == "OakAgentKit/oak" and m["commit"] == b.PINNED_COMMIT and m["url"] == b.URL, "manifest repo/commit/url pinned")
    check(m["disclosure"] == "UNKNOWN" and m["disclosure_status"] == "UNKNOWN", "disclosure UNKNOWN preserved, not invented")
    check(len(m["fixture_sha256"]) == 64, "fixture sha256 is 64 hex")
    check(b.build_manifest() == m, "build is deterministic")
    check(b.fixture_sha256(dict(b.FIXTURE)) == m["fixture_sha256"], "sha256 matches fixture")
    readme = b.render_dataset_readme(m)
    check("edd889b3fdd0a0964533086d21d3e66d6801219b" in readme and "UNKNOWN" in readme, "dataset README names pin and UNKNOWN")
    check(b.DISCLOSURE_LINE in readme, "dataset README carries disclosure line")
    bad = dict(b.FIXTURE, commit="0" * 40)
    check("wrong_commit" in codes(b.build_manifest(bad)), "wrong commit flagged")
    bad2 = {k: v for k, v in b.FIXTURE.items() if k != "disclosure"}
    check("missing_field" in codes(b.build_manifest(bad2)), "missing disclosure flagged")
    check(codes(b.build_manifest([1])) == ["not_an_object"], "non-object flagged")
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "ds"
        written = b.write_dataset(out)
        check(written == m, "write_dataset returns manifest")
        on_disk = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        check(on_disk == m, "manifest.json on disk matches")
        check((out / "README.md").read_text(encoding="utf-8") == readme, "README.md on disk matches rendered")
        rc, txt = cli([str(Path(td) / "cli-out")])
        check(rc == 0 and "ok: true" in txt, "CLI writes dataset exit 0")
        check((Path(td) / "cli-out" / "manifest.json").is_file(), "CLI manifest file exists")
        rc, txt = cli([])
        check(rc == 0, "CLI with no args uses dataset-out under cwd-relative path")
        rc, txt = cli(["a", "b"])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 on two args")
        rc, txt = cli(["--json"])
        check(rc == 2, "CLI exits 2 on unknown flag")
    # CLI no-arg run created dataset-out in cwd; clean it if present.
    stray = HERE / "dataset-out"
    if stray.is_dir():
        import shutil
        shutil.rmtree(stray)
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
