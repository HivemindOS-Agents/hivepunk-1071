"""Self-test for yaml_lite_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import yaml_lite_profile as m

CLEAN = ("---\nname: sample\ncount: 3\ntags:\n  - alpha\n  - beta\n"
         "nested:\n  enabled: true\n  ratio: 1.5\n")


def main():
    p = m.profile_yaml_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True and p["findings"] == [], p
    # 6 mapping lines: name, count, tags, nested, enabled, ratio.
    assert p["mapping_entries"] == 6 and p["list_items"] == 2 and p["total_entries"] == 8, p
    assert p["keys"] == ["name", "count", "tags", "nested", "enabled", "ratio"], p
    assert p["key_count"] == 6 and p["duplicate_keys"] == [], p
    assert p["document_markers"] == 1 and p["directives"] == 0, p
    assert p["max_indent"] == 2 and p["max_depth"] == 2, p
    assert p["max_key_length"] == len("enabled") and p["max_value_length"] == len("sample"), p
    # Flat, marker-only, comments/blank lines, directives.
    p = m.profile_yaml_text("# note\n\na: 1\n...\n")
    assert p["ok"] is True and p["total_entries"] == 1 and p["document_markers"] == 1 and p["max_depth"] == 1, p
    p = m.profile_yaml_text("%YAML 1.2\n---\n- one\n- two\n")
    assert p["ok"] is True and p["list_items"] == 2 and p["directives"] == 1 and p["keys"] == [], p
    # Duplicate at same indent flagged; same key nested is fine.
    p = m.profile_yaml_text("a: 1\na: 2\nb:\n  a: 3\n")
    assert p["duplicate_keys"] == ["a"] and p["findings"] == ["line 2: duplicate key: a"], p
    assert p["ok"] is False and p["key_count"] == 2 and p["total_entries"] == 4, p
    # Tab indentation and malformed lines are findings, not crashes.
    p = m.profile_yaml_text("\tkey: value\njust text\nhttp://x\n")
    assert p["findings"] == ["line 1: tab indentation", "line 2: malformed line", "line 3: malformed line"], p
    assert p["ok"] is False and p["total_entries"] == 1, p
    # Empty / blank / comment-only input.
    for text in ("", "  \n\t\n"):
        p = m.profile_yaml_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
    p = m.profile_yaml_text("# only a comment\n")
    assert p["kind"] == "document" and p["total_entries"] == 0 and p["ok"] is True, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.yaml"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.yaml"
        bad.write_text("a: 1\na: 2\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.yaml"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.yaml")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["mapping_entries"] == 6 and out["total_entries"] == 8 and out["key_count"] == 6, out
        dumped = json.dumps(out)
        assert "sample" not in dumped and "alpha" not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
