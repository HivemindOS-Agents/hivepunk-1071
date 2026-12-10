"""Self-test for xml_data_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import xml_data_profile as m

CLEAN = '<root a="1"><child>hello</child><child>x</child></root>\n'


def main():
    p = m.profile_xml_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["element_count"] == 3 and p["total_entries"] == 3, p
    assert p["tags"] == ["child", "root"] and p["tag_count"] == 2, p
    assert p["attribute_count"] == 1, p
    assert p["max_depth"] == 2 and p["max_text_length"] == 5, p
    # Single root, no text.
    p = m.profile_xml_text("<r/>")
    assert p["ok"] is True and p["element_count"] == 1, p
    assert p["max_depth"] == 1 and p["max_text_length"] == 0, p
    # Nesting depth and tail text.
    p = m.profile_xml_text("<r><a><b>deep</b>tail</a></r>")
    assert p["ok"] is True and p["element_count"] == 3, p
    assert p["max_depth"] == 3 and p["max_text_length"] == 4, p
    # Namespace prefixes stripped to local names.
    p = m.profile_xml_text('<n:r xmlns:n="urn:x"><n:c>y</n:c></n:r>')
    assert p["ok"] is True and p["tags"] == ["c", "r"], p
    assert p["element_count"] == 2, p
    # Encoding declaration accepted (parsed as bytes).
    p = m.profile_xml_text('<?xml version="1.0" encoding="UTF-8"?><r><a>hi</a></r>')
    assert p["ok"] is True and p["element_count"] == 2, p
    # Whitespace-only text does not count.
    p = m.profile_xml_text("<r>\n  <a>  </a>\n</r>")
    assert p["ok"] is True and p["max_text_length"] == 0, p
    # Comments / processing instructions are not elements.
    p = m.profile_xml_text("<r><!-- hi --><?pi x?><a/></r>")
    assert p["ok"] is True and p["element_count"] == 2, p
    # Empty / blank-only input.
    for text in ("", "  \n\n"):
        p = m.profile_xml_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["element_count"] == 0, p
        assert p["codes"] == p["findings"], p
    # Malformed XML yields a finding, no exception.
    for text in ("<r><a></r>", "<r>", "not xml", "<r/><s/>", "<>"):
        p = m.profile_xml_text(text)
        assert p["ok"] is False and p["kind"] == "empty", p
        assert p["findings"] == ["invalid XML"], p
        assert p["codes"] == p["findings"], p
    # DOCTYPE rejected outright (no entity expansion).
    p = m.profile_xml_text('<!DOCTYPE r [<!ENTITY x "y">]><r>&x;</r>')
    assert p["ok"] is False and p["findings"][0].startswith("invalid XML"), p
    # BOM handled.
    p = m.profile_xml_text(chr(0xfeff) + CLEAN)
    assert p["ok"] is True and p["element_count"] == 3, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.xml"
        good.write_text(CLEAN, encoding="utf-8")
        secret = root / "secret.xml"
        secret.write_text('<p token="SecretAttrValue">SecretTextValue</p>', encoding="utf-8")
        bad = root / "bad.xml"
        bad.write_text("<r><a></r>", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.xml"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(secret)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.xml")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 3 and out["codes"] == [], out
        dumped = json.dumps(m.profile_path(str(secret))[1])
        assert "SecretAttrValue" not in dumped, dumped
        assert "SecretTextValue" not in dumped, dumped
        assert "hello" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
