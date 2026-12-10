"""Self-test for plist_data_profile on temp fixtures. Standalone."""
import datetime
import json
import plistlib
import tempfile
from pathlib import Path

import plist_data_profile as m


def dump(obj, fmt=plistlib.FMT_XML):
    return plistlib.dumps(obj, fmt=fmt)


def main():
    good = {"name": "Alice", "score": 9, "ok": True, "tags": ["a", "bb"], "nested": {"x": 1.5}}
    p = m.profile_plist_bytes(dump(good))
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["node_count"] == 9 and p["total_entries"] == 9, p
    assert p["key_count"] == 6, p
    assert p["max_depth"] == 3, p
    assert p["max_string_length"] == 5 and p["max_key_length"] == 6, p
    # Derived fixture counts: score is the only int; x is float.
    # dict=2 (root,nested), list=1, bool=1, str=3 (Alice,a,bb).
    assert p["type_counts"] == {"bool": 1, "dict": 2, "float": 1, "int": 1, "list": 1, "str": 3}, p
    # Scalar roots.
    for obj, kind in (("hello", "str"), (42, "int"), (3.5, "float"), (True, "bool"), ([1, 2], "list")):
        p = m.profile_plist_bytes(dump(obj))
        assert p["ok"] is True and p["type_counts"].get(kind, 0) >= 1, p
        assert p["max_depth"] >= 1, p
    p = m.profile_plist_bytes(dump(["ab", "c"]))
    assert p["node_count"] == 3 and p["max_string_length"] == 2 and p["max_depth"] == 2, p
    # Data and date values.
    p = m.profile_plist_bytes(dump({"blob": b"\x01\x02", "when": datetime.datetime(2026, 1, 2, 3, 4, 5)}))
    assert p["ok"] is True, p
    assert p["type_counts"].get("data") == 1 and p["type_counts"].get("date") == 1, p
    assert p["max_key_length"] == 4, p
    # Binary plist format.
    p = m.profile_plist_bytes(dump({"a": [1, 2]}, fmt=plistlib.FMT_BINARY))
    assert p["ok"] is True and p["node_count"] == 4, p
    # Empty root containers are valid documents.
    p = m.profile_plist_bytes(dump({}))
    assert p["ok"] is True and p["node_count"] == 1 and p["key_count"] == 0, p
    # Empty / blank input.
    for data in (b"", b"  \n\n", "", "  \n"):
        p = m.profile_plist_bytes(data)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["node_count"] == 0, p
        assert p["codes"] == p["findings"], p
    # Malformed / garbage input yields a finding, no exception.
    for data in (b"not a plist", b"<plist><dict>", b"a,b\n1,2\n", b"\x00garbage", "<xml>"):
        p = m.profile_plist_bytes(data)
        assert p["ok"] is False and p["kind"] == "empty", p
        assert len(p["findings"]) == 1 and p["findings"][0].startswith("invalid plist"), p
        assert p["codes"] == p["findings"], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        goodf = root / "good.plist"
        goodf.write_bytes(dump(good))
        secret = root / "secret.plist"
        secret.write_bytes(dump({"SecretKeyName": "SecretValue123"}))
        bad = root / "bad.plist"
        bad.write_text("not a plist", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(goodf))
        assert (disp, errs) == (str(goodf), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.plist"))[2] == ["file not found"]
        assert m.main([str(goodf)]) == 0
        assert m.main([str(secret)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.plist")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(goodf)]) == 2
        assert m.main(["--format=json", str(goodf)]) == 0
        assert m.main(["--bogus", str(goodf)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(goodf))[1]))
        assert out["total_entries"] == 9 and out["codes"] == [], out
        dumped = json.dumps(m.profile_path(str(secret))[1])
        assert "SecretKeyName" not in dumped, dumped
        assert "SecretValue123" not in dumped, dumped
        assert "Alice" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
