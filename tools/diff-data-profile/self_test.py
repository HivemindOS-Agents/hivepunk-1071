"""Self-test for diff_data_profile on inline/temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import diff_data_profile as m

CLEAN = (
    "diff --git a/a.txt b/a.txt\n"
    "index 1111111..2222222 100644\n"
    "--- a/a.txt\n"
    "+++ b/a.txt\n"
    "@@ -1,2 +1,2 @@\n"
    "-oldSecretLine\n"
    "+newSecretLine\n"
    " context\n"
)

PLAIN = (
    "--- a/x.txt\n"
    "+++ b/x.txt\n"
    "@@ -1 +1 @@\n"
    "-one\n"
    "+two\n"
    "\\ No newline at end of file\n"
)


def main():
    p = m.profile_diff_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["total_entries"] == 1 and p["file_count"] == 1, p
    assert p["hunk_count"] == 1, p
    assert p["added_lines"] == 1 and p["removed_lines"] == 1, p
    assert p["context_lines"] == 1, p
    assert "oldSecretLine" not in json.dumps(p), p
    assert "newSecretLine" not in json.dumps(p), p
    # Plain ---/+++ diff (no git header) is one file.
    p = m.profile_diff_text(PLAIN)
    assert p["ok"] is True and p["total_entries"] == 1, p
    assert p["codes"] == [], p
    # Two git file diffs.
    p = m.profile_diff_text(CLEAN + CLEAN)
    assert p["total_entries"] == 2 and p["hunk_count"] == 2, p
    assert p["added_lines"] == 2 and p["ok"] is True, p
    # Empty / blank.
    for text in ("", "  \n\n"):
        p = m.profile_diff_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["codes"] == p["findings"], p
    # NUL garbage.
    p = m.profile_diff_text("diff --git a/x b/x\n" + chr(0) + "junk\n")
    assert p["ok"] is False and p["findings"] == ["invalid diff"], p
    # No file header at all.
    p = m.profile_diff_text("+just an added line\n")
    assert p["ok"] is False and p["findings"], p
    # Malformed line and malformed hunk header, no traceback.
    p = m.profile_diff_text(CLEAN + "NOTALIKE\n")
    assert p["ok"] is False and any("malformed" in f for f in p["findings"]), p
    bad_hunk = CLEAN.replace("@@ -1,2 +1,2 @@", "@@ bogus @@")
    p = m.profile_diff_text(bad_hunk)
    assert p["ok"] is False and any("hunk" in f for f in p["findings"]), p
    # CRLF input.
    p = m.profile_diff_text(CLEAN.replace(chr(10), chr(13) + chr(10)))
    assert p["ok"] is True and p["total_entries"] == 1, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.diff"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.diff"
        bad.write_text("hello world\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert prof["total_entries"] == 1 and prof["codes"] == [], prof
        assert m.profile_path(str(root / "nope.diff"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.diff")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 1 and out["codes"] == [], out
        dumped = json.dumps(out)
        assert "oldSecretLine" not in dumped and "newSecretLine" not in dumped, dumped
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
