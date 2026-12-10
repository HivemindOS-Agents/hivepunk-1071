"""Self-test for xml_data_profile on inline/temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import xml_data_profile as m

CLEAN = '<root><a x="SecretValue123">hello secret text</a><b y="2"/></root>'
NS = '<n:root xmlns:n="urn:x"><n:item id="9">v</n:item></n:root>'
DECL = '<?xml version="1.0" encoding="UTF-8"?>\n' + CLEAN + '\n'


def main():
    p = m.profile_xml_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["total_entries"] == 3 and p["element_count"] == 3, p
    assert p["elements"] == ["a", "b", "root"], p
    assert p["attributes"] == ["x", "y"] and p["attribute_count"] == 2, p
    assert p["max_depth"] == 2, p
    dumped = json.dumps(p)
    assert "SecretValue123" not in dumped and "hello secret" not in dumped, p
    p = m.profile_xml_text(NS)
    assert p["ok"] is True and p["total_entries"] == 2, p
    assert p["elements"] == ["item", "root"] and p["attributes"] == ["id"], p
    p = m.profile_xml_text(DECL)
    assert p["ok"] is True and p["total_entries"] == 3, p
    p = m.profile_xml_text(CLEAN.encode("utf-8"))
    assert p["ok"] is True and p["total_entries"] == 3, p
    p = m.profile_xml_text("<only/>")
    assert p["ok"] is True and p["total_entries"] == 1 and p["max_depth"] == 1, p
    for text in ("", "  \n\n"):
        p = m.profile_xml_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["codes"] == p["findings"], p
    for text in ("<a>", "not xml", "<a></b>", "<a/><b/>", "<a x=1 x=2/>"):
        p = m.profile_xml_text(text)
        assert p["ok"] is False and p["findings"] == ["invalid XML"], p
        assert p["codes"] == p["findings"], p
    p = m.profile_xml_text('<!DOCTYPE a [<!ENTITY x "boom">]><a>&x;</a>')
    assert p["ok"] is False and p["findings"] == ["doctype not allowed"], p
    p = m.profile_xml_text("<a>" + chr(0) + "</a>")
    assert p["ok"] is False and p["findings"] == ["invalid XML"], p
    deep = "<a>" * 105 + "</a>" * 105
    p = m.profile_xml_text(deep)
    assert p["ok"] is False and "nesting too deep" in p["findings"], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.xml"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.xml"
        bad.write_text("<oops", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert prof["total_entries"] == 3 and prof["codes"] == [], prof
        assert m.profile_path(str(root / "nope.xml"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.xml")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 3 and out["codes"] == [], out
        assert "SecretValue123" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
