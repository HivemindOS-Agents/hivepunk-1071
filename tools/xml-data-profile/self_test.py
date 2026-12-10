"""Self-test for xml_data_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import xml_data_profile as m

CLEAN = '<root lang="en"><item id="x">Title</item><item>Hi<br/>there</item></root>\n'


def main():
    p = m.profile_xml_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["element_count"] == 4 and p["total_entries"] == 4, p
    assert p["tags"] == ["br", "item", "root"] and p["tag_count"] == 3, p
    assert p["max_depth"] == 3, p
    assert p["attribute_count"] == 2, p
    assert p["max_text_length"] == 5, p
    # Namespace prefixes are stripped to local names.
    p = m.profile_xml_text('<x:root xmlns:x="urn:t"><x:a>1</x:a></x:root>')
    assert p["ok"] is True and p["tags"] == ["a", "root"], p
    assert p["element_count"] == 2 and p["max_depth"] == 2, p
    # Declaration and comments do not add elements.
    p = m.profile_xml_text('<?xml version="1.0"?><!-- c --><r><a/></r>')
    assert p["ok"] is True and p["element_count"] == 2, p
    # CDATA text counts by stripped length.
    p = m.profile_xml_text('<r><![CDATA[hello world]]></r>')
    assert p["ok"] is True and p["max_text_length"] == 11, p
    # Whitespace-only text does not count.
    p = m.profile_xml_text('<r>\n  <a>  </a>\n</r>')
    assert p["ok"] is True and p["max_text_length"] == 0, p
    # Single element, no attributes.
    p = m.profile_xml_text('<only/>')
    assert p["ok"] is True and p["element_count"] == 1 and p["max_depth"] == 1, p
    assert p["attribute_count"] == 0 and p["max_text_length"] == 0, p
    # Empty / blank-only input.
    for text in ("", "  \n\n"):
        p = m.profile_xml_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["element_count"] == 0, p
        assert p["codes"] == p["findings"], p
    # Invalid XML: unclosed, mismatched, bare text, junk after root.
    for text in ('<root><a>', '<root></wrong>', 'not xml', '<a/><b/>', '<root a=1/>'):
        p = m.profile_xml_text(text)
        assert p["ok"] is False and p["kind"] == "empty", p
        assert p["findings"] == ["invalid XML"], p
        assert p["codes"] == p["findings"], p
    # BOM handled.
    p = m.profile_xml_text(chr(0xfeff) + CLEAN)
    assert p["ok"] is True and p["element_count"] == 4, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.xml"
        good.write_text(CLEAN, encoding="utf-8")
        secret = root / "secret.xml"
        secret.write_text('<p token="SecretAttrValue">SecretTextValue</p>', encoding="utf-8")
        bad = root / "bad.xml"
        bad.write_text('<root><a>', encoding="utf-8")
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
        assert out["total_entries"] == 4 and out["codes"] == [], out
        dumped = json.dumps(m.profile_path(str(secret))[1])
        assert "SecretAttrValue" not in dumped, dumped
        assert "SecretTextValue" not in dumped, dumped
        assert "Title" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
