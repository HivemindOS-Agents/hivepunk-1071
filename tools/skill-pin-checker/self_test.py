"""Self-test for skill_pin_checker on temp fixtures. Standalone."""
import tempfile
from pathlib import Path

import skill_pin_checker as s

CLEAN = "requests==2.32.3\nflask==3.0.3\n# comment\n\n"


def main():
    # Regression case: clean pin, no npm config -> ok True,
    # npm_hooks UNKNOWN reported but not a failure.
    r = s.check_pin_text(CLEAN, npm_hooks_present=False)
    assert r["ok"] is True, r
    assert r["checks"]["npm_hooks"]["status"] == "UNKNOWN", r
    assert "UNKNOWN" in r["checks"]["npm_hooks"]["findings"][0], r
    assert r["findings"] == [], r
    assert r["checks"]["pin_format"]["status"] == "PASS", r
    assert r["checks"]["unpinned"]["status"] == "PASS", r
    assert r["checks"]["duplicate"]["status"] == "PASS", r
    # With npm config present, npm_hooks is PASS (still ok).
    r = s.check_pin_text(CLEAN, npm_hooks_present=True)
    assert r["ok"] is True and r["checks"]["npm_hooks"]["status"] == "PASS", r
    # @-style pins are accepted.
    assert s.check_pin_text("left-pad@1.3.0\n")["ok"] is True
    # Unpinned / range / latest fail.
    for bad in ("requests\n", "requests>=2\n", "requests==latest\n",
                "requests==*\n", "requests==2.*\n"):
        r = s.check_pin_text(bad)
        assert r["ok"] is False and r["checks"]["unpinned"]["status"] == "FAIL", (bad, r)
    # Malformed lines fail pin_format.
    for bad in ("==1.0\n", "bad name==1.0\n", "requests==\n", "requests==1 2\n"):
        r = s.check_pin_text(bad)
        assert r["ok"] is False and r["checks"]["pin_format"]["status"] == "FAIL", (bad, r)
    # Duplicate names (case-insensitive) fail.
    r = s.check_pin_text("Requests==2.32.3\nrequests==2.32.4\n")
    assert r["ok"] is False and r["checks"]["duplicate"]["status"] == "FAIL", r
    # Empty/comment-only text is not a finding (vacuously pinned).
    assert s.check_pin_text("# nothing\n\n")["ok"] is True

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        clean_dir = root / "clean"; clean_dir.mkdir()
        (clean_dir / "pins.txt").write_text(CLEAN, encoding="utf-8")
        disp, res, errs = s.check_path(str(clean_dir))
        assert errs == [] and res["ok"] is True, (disp, res, errs)
        assert res["checks"]["npm_hooks"]["status"] == "UNKNOWN", res
        # Adding package.json flips npm_hooks to PASS.
        (clean_dir / "package.json").write_text("{}", encoding="utf-8")
        assert s.check_path(str(clean_dir))[1]["checks"]["npm_hooks"]["status"] == "PASS"
        dirty = root / "dirty"; dirty.mkdir()
        (dirty / "pins.txt").write_text("requests>=2\n", encoding="utf-8")
        assert s.check_path(str(dirty))[1]["ok"] is False
        assert s.check_path(str(root / "nope"))[2] == ["file not found"]
        empty_dir = root / "empty"; empty_dir.mkdir()
        assert s.check_path(str(empty_dir))[2] == ["file not found"]
        # CLI: clean (UNKNOWN allowed) -> 0; dirty -> 1; missing -> 1; usage -> 2.
        assert s.main([str(clean_dir)]) == 0
        assert s.main([str(dirty)]) == 1
        assert s.main([str(root / "nope")]) == 1
        assert s.main([]) == 2
        assert s.main(["--bogus", str(clean_dir)]) == 2
        assert s.main(["--pins"]) == 2
        # Direct file argument and --pins rename.
        f = root / "mypins.txt"; f.write_text(CLEAN, encoding="utf-8")
        assert s.main([str(f)]) == 0
        assert s.main(["--pins", "mypins.txt", str(root)]) == 0
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
