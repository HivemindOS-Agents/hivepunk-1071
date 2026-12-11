"""Self-test for gleam_version_guard on inline/temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import gleam_version_guard as m

CLEAN = 'name = "my_package"\nversion = "1.2.3"\n'
BLOCKED = 'name = "my_package"\nversion = "0.1.0"\n'


def toml(body):
    return "[package]\n" + body


def main():
    p = m.check_gleam_text(toml(CLEAN))
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["name"] == "my_package" and p["version"] == "1.2.3", p
    assert p["is_zero_major"] is False and p["blocked_candidate"] is False, p
    assert p["findings"] == [] and p["codes"] == [], p
    for ver in ("0.1.0", "0.0.0", "0.9.2", "0.14.1-alpha"):
        p = m.check_gleam_text(toml('name = "x"\nversion = "%s"\n' % ver))
        assert p["blocked_candidate"] is True and p["is_zero_major"] is True, (ver, p)
        assert p["ok"] is False and p["codes"] == [m.BLOCKED_FINDING], (ver, p)
    for ver in ("1.0.0", "2.0.0", "10.3.4", "1.0.0+build"):
        p = m.check_gleam_text(toml('name = "x"\nversion = "%s"\n' % ver))
        assert p["ok"] is True and p["blocked_candidate"] is False, (ver, p)
    p = m.check_gleam_text(toml(BLOCKED))
    assert p["version"] == "0.1.0" and p["blocked_candidate"] is True, p
    # Version outside [package] does not count.
    p = m.check_gleam_text('[other]\nversion = "0.1.0"\n')
    assert p["ok"] is False and p["findings"] == ["missing version"], p
    p = m.check_gleam_text(toml('name = "x"\n'))
    assert p["version"] is None and p["findings"] == ["missing version"], p
    for ver in ("1.0", "v1.0.0", "1", "abc", "1.0.x"):
        p = m.check_gleam_text(toml('name = "x"\nversion = "%s"\n' % ver))
        assert p["ok"] is False and "invalid version" in p["findings"], (ver, p)
        assert p["codes"] == p["findings"], (ver, p)
    for text in ("", "  \n\n"):
        p = m.check_gleam_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["codes"] == p["findings"], p
    for text in ("[package\nversion = ", "[package]\nversion = 1.0\n", "not = [toml"):
        p = m.check_gleam_text(text)
        assert p["kind"] == "invalid" and p["findings"] == ["invalid TOML"], (text, p)
    p = m.check_gleam_text(toml(CLEAN).encode("utf-8"))
    assert p["ok"] is True and p["version"] == "1.2.3", p
    assert m.check_path("no-such-gleam.toml")[2] == ["file not found"]
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "gleam.toml"
        good.write_text(toml(CLEAN), encoding="utf-8")
        pre = root / "pre.toml"
        pre.write_text(toml(BLOCKED), encoding="utf-8")
        disp, check, errs = m.check_path(str(good))
        assert (disp, errs) == (str(good), []) and check["ok"] is True, check
        assert m.main([str(good)]) == 0
        assert m.main([str(pre)]) == 1
        assert m.main([str(root / "nope.toml")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.check_path(str(pre))[1]))
        assert out["blocked_candidate"] is True and out["codes"] == [m.BLOCKED_FINDING], out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
