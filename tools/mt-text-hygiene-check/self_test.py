"""Self-test for mt_text_hygiene_check on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import mt_text_hygiene_check as m

CLEAN = "alpha\nbeta\n\ngamma\n"


def main():
    # Clean LF text: exact profile, no findings.
    p = m.profile_text(CLEAN)
    assert p == {"empty": False, "has_bom": False, "utf8_decode_error": False,
                 "crlf_count": 0, "lf_count": 4, "lone_cr_count": 0,
                 "line_count": 4, "blank_line_count": 1,
                 "trailing_newline": True, "missing_final_newline": False,
                 "trailing_whitespace_lines": [], "tab_count": 0,
                 "findings": []}, p
    # Empty.
    p = m.profile_text("")
    assert p["empty"] is True and p["line_count"] == 0 and p["findings"] == ["empty file"], p
    assert p["missing_final_newline"] is False and p["trailing_newline"] is False, p
    # Missing final newline.
    p = m.profile_text("alpha\nbeta")
    assert p["line_count"] == 2 and p["missing_final_newline"] is True, p
    assert p["findings"] == ["missing final newline"], p
    # CRLF only.
    p = m.profile_text("alpha\r\nbeta\r\n")
    assert p["crlf_count"] == 2 and p["lf_count"] == 0 and p["line_count"] == 2, p
    assert p["findings"] == ["CRLF line endings: 2"], p
    # Mixed CRLF/LF.
    p = m.profile_text("alpha\r\nbeta\n")
    assert p["crlf_count"] == 1 and p["lf_count"] == 1, p
    assert p["findings"] == ["mixed line endings (CRLF: 1, LF: 1)"], p
    # Lone CR.
    p = m.profile_text("alpha\rbeta\r")
    assert p["lone_cr_count"] == 2 and p["crlf_count"] == 0 and p["lf_count"] == 0, p
    assert p["findings"] == ["CR line endings: 2"], p
    # Trailing whitespace per line (space and tab) plus tab count.
    p = m.profile_text("alpha \nbeta\t\ngamma\n")
    assert p["trailing_whitespace_lines"] == [1, 2], p
    assert p["tab_count"] == 1, p
    assert p["findings"] == ["line 1: trailing whitespace", "line 2: trailing whitespace", "tab characters: 1"], p
    # Interior tabs counted, no trailing-whitespace finding for them.
    p = m.profile_text("a\tb\tc\n")
    assert p["tab_count"] == 2 and p["trailing_whitespace_lines"] == [], p
    assert p["findings"] == ["tab characters: 2"], p
    # Blank lines: empty and whitespace-only lines count, not findings by themselves
    # (whitespace-only line 3 does get a trailing-whitespace finding).
    p = m.profile_text("alpha\n\n   \nbeta\n")
    assert p["blank_line_count"] == 2 and p["line_count"] == 4, p
    assert p["findings"] == ["line 3: trailing whitespace"], p
    # BOM in text API and in bytes API (utf-8-sig).
    p = m.profile_text("\ufeffalpha\n")
    assert p["has_bom"] is True and p["findings"] == ["UTF-8 BOM present"], p
    p = m.profile_bytes(b"\xef\xbb\xbfalpha\n")
    assert p["has_bom"] is True and p["line_count"] == 1 and p["findings"] == ["UTF-8 BOM present"], p
    # UTF-8 decode error.
    p = m.profile_bytes(b"alpha\xff\xfe\n\r\n")
    assert p["utf8_decode_error"] is True and p["findings"] == ["utf-8 decode error"], p
    assert p["crlf_count"] == 1 and p["lf_count"] == 1 and p["missing_final_newline"] is False, p
    # Non-ASCII valid UTF-8 is clean apart from other hygiene.
    p = m.profile_bytes("caf\u00e9\n".encode("utf-8"))
    assert p["findings"] == [] and p["line_count"] == 1, p
    # CR at end counts as a trailing newline for final-newline purposes.
    assert m.profile_text("alpha\r")["missing_final_newline"] is False

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.txt"; good.write_text(CLEAN, encoding="utf-8")
        crlf = root / "crlf.txt"; crlf.write_bytes(b"alpha\r\nbeta\r\n")
        nonl = root / "nonl.txt"; nonl.write_text("alpha", encoding="utf-8")
        badutf = root / "bad.txt"; badutf.write_bytes(b"\xff\n")
        empty = root / "empty.txt"; empty.write_bytes(b"")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["findings"] == [], prof
        assert m.profile_path(str(root / "nope.txt"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(crlf)]) == 1
        assert m.main([str(nonl)]) == 1
        assert m.main([str(badutf)]) == 1
        assert m.main([str(empty)]) == 1
        assert m.main([str(root / "nope.txt")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=yaml", str(good)]) == 2
        assert m.main(["--bogus", str(good)]) == 2
        assert m.main(["--format", "json", str(good)]) == 0
        assert m.main(["--format=json", str(crlf)]) == 1
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["line_count"] == 4 and out["blank_line_count"] == 1, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
