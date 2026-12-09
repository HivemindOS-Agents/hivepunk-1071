"""Self-test for md_local_link_check on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import md_local_link_check as m
import test_empty_link

CLEAN = "# Doc\nSee [other](other.md) and [site](https://example.invalid/) and [top](#doc).\n"


def main():
    # D22: the previously missing empty-link test module.
    assert test_empty_link.run_tests() >= 10
    p = m.profile_markdown_text(CLEAN)
    assert p == {"total_lines": 2, "link_count": 3, "local_link_count": 1,
                 "external_link_count": 1, "anchor_link_count": 1,
                 "empty_target_count": 0, "empty_target_lines": [],
                 "empty_text_lines": [], "missing_target_lines": [],
                 "findings": [], "ok": True}, p
    # Empty file has no links and no findings.
    p = m.profile_markdown_text("")
    assert p["total_lines"] == 0 and p["link_count"] == 0 and p["ok"] is True, p
    # Missing local target only when base_dir is given.
    p = m.profile_markdown_text("[x](nope.md)\n")
    assert p["local_link_count"] == 1 and p["missing_target_lines"] == [] and p["ok"] is True, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "other.md").write_text("hi\n", encoding="utf-8")
        (root / "my file.md").write_text("hi\n", encoding="utf-8")
        good = root / "good.md"
        good.write_text(CLEAN + "[sp](my%20file.md) ![img](other.md#frag) [q](other.md?x=1)\n", encoding="utf-8")
        bad = root / "bad.md"
        bad.write_text("[x]()\n[y](nope.md)\n[](other.md)\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        disp, prof, errs = m.profile_path(str(bad))
        assert errs == [] and prof["ok"] is False, prof
        assert prof["empty_target_lines"] == [1], prof
        assert prof["missing_target_lines"] == [2], prof
        assert prof["empty_text_lines"] == [3], prof
        assert prof["findings"] == ["line 1: empty link target", "line 2: missing local target: nope.md", "line 3: empty link text"], prof
        assert m.profile_path(str(root / "nope.md"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.md")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=yaml", str(good)]) == 2
        assert m.main(["--base-dir"]) == 2
        assert m.main(["--bogus", str(good)]) == 2
        assert m.main(["--format", "json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--base-dir", str(root), str(bad)]) == 1
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["link_count"] == 6, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
