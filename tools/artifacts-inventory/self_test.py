#!/usr/bin/env python3
"""Folder-alone self-test for artifacts_inventory.py (temp fixtures only)."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from artifacts_inventory import OAK_DISCLOSURE, check_folder, scan, render_text  # noqa: E402

SCRIPT = HERE / "artifacts_inventory.py"


def make(root, name, self_test=True, readme="oak", output=True):
    d = root / "tools" / name
    d.mkdir(parents=True)
    if self_test:
        (d / "self_test.py").write_text("print('PASS')\n")
    if readme == "oak":
        (d / "README.md").write_text(OAK_DISCLOSURE + "\n\n# " + name + "\n")
    elif readme == "plain":
        (d / "README.md").write_text("# " + name + "\n")
    elif readme == "empty":
        (d / "README.md").write_text("")
    elif readme == "binary":
        (d / "README.md").write_bytes(b"\xff\xfe\x00bad")
    elif readme == "dir":
        (d / "README.md").mkdir()
    if output:
        (d / "SELFTEST_OUTPUT.md").write_text("# Self-test output\n")
    return d


def cli(*args, cwd=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=str(cwd or HERE), capture_output=True, text=True, timeout=60)


def main():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td) / "repo"
        (root / "tools").mkdir(parents=True)
        make(root, "complete")
        make(root, "missing-test", self_test=False)
        make(root, "missing-disclosure", readme="plain")
        make(root, "malformed-empty", readme="empty")
        make(root, "malformed-binary", readme="binary")
        make(root, "missing-output", output=False)
        make(root, "missing-readme", readme="none")
        (root / "tools" / "a-file.txt").write_text("ignored\n")
        result = scan(root)
        by = {r["tool"]: r for r in result["tools"]}
        assert [r["tool"] for r in result["tools"]] == sorted(by), result
        assert by["complete"]["clean"] and by["complete"]["findings"] == [], by["complete"]
        assert by["missing-test"]["findings"] == ["missing_self_test"], by["missing-test"]
        assert by["missing-disclosure"]["findings"] == ["missing_oak_disclosure"], by["missing-disclosure"]
        assert "missing_oak_disclosure" in by["malformed-empty"]["findings"], by["malformed-empty"]
        assert by["malformed-binary"]["readme_malformed"] is True, by["malformed-binary"]
        assert "malformed_readme" in by["malformed-binary"]["findings"], by["malformed-binary"]
        assert by["missing-output"]["findings"] == ["missing_selftest_output"], by["missing-output"]
        assert by["missing-readme"]["findings"] == ["missing_readme"], by["missing-readme"]
        assert result["clean"] is False and result["summary"]["total"] == 7, result
        assert result["summary"]["clean"] == 1 and result["summary"]["with_findings"] == 6, result
        text = render_text(result)
        assert "complete self_test=yes readme=yes oak_first_line=yes selftest_output=yes [clean]" in text, text
        assert "malformed-binary" in text and "malformed_readme" in text, text
        p = cli("--root", str(root))
        assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        assert "summary: total=7 clean=1 with_findings=6" in p.stdout, p.stdout
        p = cli("--root", str(root), "--json")
        assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
        obj = json.loads(p.stdout)
        assert obj == result, obj
        # Clean repo, default-root cwd behaviour, and usage errors.
        clean_root = Path(td) / "clean-repo"
        make(clean_root, "only-tool")
        p = cli("--root", str(clean_root))
        assert p.returncode == 0 and "[clean]" in p.stdout, (p.returncode, p.stdout, p.stderr)
        p = cli("--json", cwd=clean_root)
        assert p.returncode == 0 and json.loads(p.stdout)["clean"] is True, (p.returncode, p.stdout, p.stderr)
        empty_root = Path(td) / "empty"; (empty_root / "tools").mkdir(parents=True)
        p = cli("--root", str(empty_root), "--json")
        assert p.returncode == 1 and json.loads(p.stdout)["findings"] == ["no_tools_folders"], (p.returncode, p.stdout)
        no_tools = Path(td) / "no-tools"; no_tools.mkdir()
        p = cli("--root", str(no_tools))
        assert p.returncode == 1 and "missing_tools_dir" in p.stdout, (p.returncode, p.stdout)
        for args in [("--root", str(Path(td) / "ghost")), ("--nope",), ("positional",)]:
            p = cli(*args)
            assert p.returncode == 2, (args, p.returncode, p.stdout, p.stderr)
        # This tool's own folder is complete on the README/test/output axes except SELFTEST_OUTPUT may be written by host runner.
        own = check_folder(HERE)
        assert own["has_self_test"] and own["has_readme"] and own["readme_oak_first_line"], own
    print("PASS")


if __name__ == "__main__":
    main()
