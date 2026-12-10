"""Self-test for srt_file_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import srt_file_profile as m

CLEAN = (
    "1\n00:00:01,000 --> 00:00:02,500\nHello world\n\n"
    "2\n00:00:03,000 --> 00:00:04,000\nSecond cue\nsecond line\n\n"
    "3\n00:00:05,000 --> 00:00:06,250\nBye\n"
)


def main():
    p = m.profile_srt_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True and p["findings"] == [], p
    assert p["cue_count"] == 3 and p["total_entries"] == 3, p
    assert p["text_line_count"] == 4 and p["valid_timing_count"] == 3, p
    assert p["total_text_chars"] == len("Hello worldSecond cuesecond lineBye"), p
    assert p["max_text_length"] == len("Hello world") and p["max_duration_ms"] == 1500, p
    # BOM handled.
    p = m.profile_srt_text(chr(0xfeff) + CLEAN)
    assert p["ok"] is True and p["cue_count"] == 3, p
    # Empty / blank-only input.
    for text in ("", "  \n\n"):
        p = m.profile_srt_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
        assert p["cue_count"] == 0 and p["total_entries"] == 0, p
    # Invalid timing line; cue still counted, text still counted.
    p = m.profile_srt_text("1\nnot-a-time\nHello\n")
    assert p["findings"] == ["line 2: invalid timing line"] and p["ok"] is False, p
    assert p["cue_count"] == 1 and p["text_line_count"] == 1 and p["valid_timing_count"] == 0, p
    # Missing cue text.
    p = m.profile_srt_text("1\n00:00:01,000 --> 00:00:02,000\n")
    assert p["findings"] == ["line 1: missing cue text"] and p["ok"] is False, p
    # Non-sequential index (block 2 starts at line 5).
    p = m.profile_srt_text("1\n00:00:01,000 --> 00:00:02,000\nA\n\n3\n00:00:03,000 --> 00:00:04,000\nB\n")
    assert p["findings"] == ["line 5: non-sequential cue index: expected 2, got 3"], p
    # Invalid (non-numeric) index.
    p = m.profile_srt_text("x\n00:00:01,000 --> 00:00:02,000\nA\n")
    assert p["findings"] == ["line 1: invalid cue index: x"], p
    # End not after start.
    p = m.profile_srt_text("1\n00:00:02,000 --> 00:00:01,000\nA\n")
    assert p["findings"] == ["line 2: cue end not after start"] and p["max_duration_ms"] == 0, p
    # Overlapping cues flagged on the later cue's timing line.
    p = m.profile_srt_text("1\n00:00:01,000 --> 00:00:03,000\nA\n\n2\n00:00:02,000 --> 00:00:04,000\nB\n")
    assert p["findings"] == ["line 6: overlapping cue"] and p["ok"] is False, p
    # Dot-millisecond separator and trailing timing settings accepted.
    p = m.profile_srt_text("1\n00:00:01.500 --> 00:00:02.500 align:center\nA\n")
    assert p["ok"] is True and p["max_duration_ms"] == 1000, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.srt"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.srt"
        bad.write_text("1\nbad\nHelloSecretText\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.srt"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.srt")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["cue_count"] == 3 and out["total_entries"] == 3, out
        dumped = json.dumps(m.profile_path(str(bad))[1])
        assert "HelloSecretText" not in dumped and "Hello world" not in json.dumps(out), dumped
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
