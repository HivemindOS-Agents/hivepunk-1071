"""Self-test for mt_todo_list_check on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import mt_todo_list_check as m

CLEAN = "# TODO\n[ ] write spec\n[x] scaffold tool\n  [ ] nested task\n[X] ship\n"


def main():
    p = m.profile_todo_text(CLEAN)
    assert p == {"total_lines": 5, "blank_lines": 0, "comment_lines": 1,
                 "item_count": 4, "valid_count": 4, "done_count": 2,
                 "open_count": 2, "invalid_marker_lines": [],
                 "empty_text_lines": [], "duplicate_text_lines": [],
                 "duplicate_texts": [], "duplicate_count": 0,
                 "indented_lines": [4], "tab_indented_lines": [],
                 "irregular_indentation_lines": [], "max_indent": 2,
                 "findings": [], "ok": True}, p
    # Empty and blank/comment-only are findings.
    p = m.profile_todo_text("")
    assert p["total_lines"] == 0 and p["item_count"] == 0, p
    assert p["findings"] == ["empty file"] and p["ok"] is False, p
    assert p["max_indent"] == 0, p
    p = m.profile_todo_text("# only\n\n  \n")
    assert p["comment_lines"] == 1 and p["blank_lines"] == 2, p
    assert p["findings"] == ["empty file"], p
    # Blank lines counted, not findings; indented comment counted.
    p = m.profile_todo_text("\n  # note\n[ ] task\n\n")
    assert p["total_lines"] == 4 and p["blank_lines"] == 2, p
    assert p["comment_lines"] == 1 and p["valid_count"] == 1, p
    assert p["findings"] == [] and p["ok"] is True, p
    # Invalid markers: plain text, wrong bracket, bad letter,
    # marker glued to text, dash bullet.
    for bad in ("plain task\n", "[y] task\n", "[-] task\n", "[ ]glued\n", "- task\n", "[] task\n"):
        p = m.profile_todo_text(bad)
        assert p["item_count"] == 1 and p["valid_count"] == 0, (bad, p)
        assert p["invalid_marker_lines"] == [1], (bad, p)
        assert p["done_count"] == 0 and p["open_count"] == 0, (bad, p)
        assert p["findings"] == ["line 1: invalid marker"], (bad, p)
    # A valid marker followed by tab is accepted.
    p = m.profile_todo_text("[ ]\ttabbed text\n")
    assert p["valid_count"] == 1 and p["open_count"] == 1, p
    assert p["findings"] == [], p
    # Empty item text: bare marker and marker plus spaces.
    p = m.profile_todo_text("[ ]\n[x]   \n")
    assert p["empty_text_lines"] == [1, 2], p
    assert p["done_count"] == 0 and p["open_count"] == 0, p
    assert p["valid_count"] == 0, p
    assert p["findings"] == ["line 1: empty item text", "line 2: empty item text"], p
    # Duplicates: extra occurrences across done/open, exact text.
    p = m.profile_todo_text("[ ] alpha\n[x] alpha\n[ ] beta\n[ ] alpha\n")
    assert p["duplicate_count"] == 2 and p["duplicate_texts"] == ["alpha"], p
    assert p["duplicate_text_lines"] == [2, 4], p
    assert p["done_count"] == 1 and p["open_count"] == 3, p
    assert p["valid_count"] == 2, p
    assert p["findings"] == ["line 2: duplicate text: alpha", "line 4: duplicate text: alpha"], p
    # Case-differing text is not a duplicate; trailing spaces trimmed.
    p = m.profile_todo_text("[ ] Alpha\n[ ] alpha  \n")
    assert p["duplicate_count"] == 0 and p["valid_count"] == 2, p
    assert p["findings"] == [] and p["ok"] is True, p
    # Indentation: even spaces fine, odd irregular, tab a finding,
    # deeper nesting tracked in max_indent.
    p = m.profile_todo_text("  [ ] two\n    [x] four\n")
    assert p["indented_lines"] == [1, 2] and p["max_indent"] == 4, p
    assert p["valid_count"] == 2 and p["findings"] == [], p
    p = m.profile_todo_text(" [ ] odd\n   [ ] three\n")
    assert p["irregular_indentation_lines"] == [1, 2], p
    assert p["valid_count"] == 0 and p["ok"] is False, p
    assert p["findings"] == ["line 1: irregular indentation", "line 2: irregular indentation"], p
    p = m.profile_todo_text("\t[ ] tabbed\n")
    assert p["tab_indented_lines"] == [1] and p["indented_lines"] == [1], p
    assert p["valid_count"] == 0 and p["open_count"] == 1, p
    assert p["findings"] == ["line 1: tab indentation"], p
    # Mixed file: absolute line numbers, within-line finding order.
    p = m.profile_todo_text("# c\n\n[ ] ok task\nnope\n[ ] ok task\n [y] bad\n")
    assert p["total_lines"] == 6 and p["item_count"] == 4, p
    assert p["valid_count"] == 1, p
    assert p["findings"] == ["line 4: invalid marker", "line 5: duplicate text: ok task", "line 6: irregular indentation", "line 6: invalid marker"], p
    # BOM ignored.
    p = m.profile_todo_text("\ufeff[ ] task\n")
    assert p["valid_count"] == 1 and p["findings"] == [], p
    # Item text may contain brackets and hashes past the marker.
    p = m.profile_todo_text("[ ] fix [parser] #urgent\n")
    assert p["valid_count"] == 1 and p["findings"] == [], p

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.txt"; good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.txt"; bad.write_text("[ ] a\n[ ] a\nnope\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.txt"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.txt")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=yaml", str(good)]) == 2
        assert m.main(["--bogus", str(good)]) == 2
        assert m.main(["--format", "json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["done_count"] == 2 and out["open_count"] == 2, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
