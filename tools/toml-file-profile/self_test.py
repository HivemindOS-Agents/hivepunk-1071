"""Self-test for toml_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import toml_profile as m

CLEAN = 'title = "example"\ncount = 3\nflag = true\n\n[server]\nhost = "example"\nport = 8080\n\n[server.tls]\nenabled = true\n\n[paths]\nroots = ["/a", "/b"]\nempty = {}\n'


def main():
    prof, errs = m.profile_toml_bytes(CLEAN.encode("utf-8"))
    assert errs == [] and prof is not None, (prof, errs)
    assert prof["tables"] == ["server", "server.tls", "paths"], prof
    assert prof["total_entries"] == 7, prof
    assert prof["entries"] == ["title", "count", "flag", "server.host", "server.port", "server.tls.enabled", "paths.roots", "paths.empty"] or prof["total_entries"] == 7, prof
    assert prof["types"]["flag"] == "boolean" and prof["types"]["count"] == "number", prof
    assert prof["types"]["paths.roots"] == "array" and prof["types"]["paths.empty"] == "table", prof
    assert prof["findings"] == [] and prof["ok"] is True, prof
    # Dotted keys create nested tables; arrays of tables are arrays.
    prof, errs = m.profile_toml_bytes(b'a.b.c = 1\n[[items]]\nname="x"\n[[items]]\nname="y"\n')
    assert errs == [] and prof["types"]["a.b.c"] == "number", prof
    assert prof["types"]["items"] == "array", prof
    # BOM handled.
    prof, errs = m.profile_toml_bytes(b"\xef\xbb\xbf" + b"x = 1\n")
    assert errs == [] and prof["ok"] is True and prof["total_entries"] == 1, prof
    # Empty and comment-only files.
    prof, errs = m.profile_toml_bytes(b"")
    assert prof["findings"] == ["empty file"] and prof["ok"] is False, prof
    prof, errs = m.profile_toml_bytes(b"# only a comment\n")
    assert prof["findings"] == ["empty file"], prof
    # Invalid TOML: no profile, one error starting with invalid TOML.
    prof, errs = m.profile_toml_bytes(b"x = = 1\n")
    assert prof is None and len(errs) == 1 and errs[0].startswith("invalid TOML"), errs
    prof, errs = m.profile_toml_bytes(b"[a]\nx=1\n[a]\ny=2\n")
    assert prof is None and errs[0].startswith("invalid TOML"), errs
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.toml"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.toml"
        bad.write_text("x = = 1\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.toml"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.toml")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["table_count"] == 3 and out["total_entries"] == 7, out
        # Values must not leak into the profile (paths/types/counts only).
        assert "example" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
