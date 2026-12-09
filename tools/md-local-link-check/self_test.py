"""Self-test for md_local_link_check on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import md_local_link_check as m


def main():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "other.md").write_text("# Other\n", encoding="utf-8")
        (root / "pic.png").write_bytes(b"x")
        (root / "sub").mkdir()
        (root / "sub" / "deep.md").write_text("# Deep\n", encoding="utf-8")
        clean = "# A\n[other](other.md) [ext](https://example.com/x) [a](#sec) ![p](pic.png) [deep](sub/deep.md#top) [mail](mailto:a@example.com)\n[ref]: other.md\n"
        p = m.check_text(clean, root)
        assert p["link_count"] == 7, p
        assert p["checked_count"] == 4 and p["skipped_count"] == 3, p
        assert p["findings"] == [] and p["ok"] is True, p
        assert [x["kind"] for x in p["links"]] == ["link", "link", "link", "image", "link", "link", "reference"], p
        # Missing, empty, angle-bracket and %-encoded targets.
        p = m.check_text("[x](nope.md) [y]() [z](<other.md>) [w](my%20file.md)\n", root)
        assert p["findings"] == ["line 1: empty target", "line 1: missing local target: nope.md", "line 1: missing local target: my%20file.md"], p
        assert p["ok"] is False, p
        p = m.check_text("", root)
        assert p["findings"] == ["empty file"] and p["ok"] is False, p
        good = root / "good.md"
        good.write_text(clean, encoding="utf-8")
        bad = root / "bad.md"
        bad.write_text("[x](missing.md)\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.md"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.md")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["link_count"] == 7 and out["checked_count"] == 4, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
