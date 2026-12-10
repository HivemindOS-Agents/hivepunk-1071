"""Self-test for xml_data_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import xml_data_profile as m

CLEAN = (
    '<root source="internal">'
    '<record id="1"><name>Alice</name><score>9</score></record>'
    '<record id="2"><name>Bob</name></record>'
    '</root>\n'
)


def main():
    p = m.profile_xml_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["root_tag"] == "root", p
    assert p["element_count"] == 6 and p["total_entries"] == 6, p
    assert p["tags"] == ["name", "record", "root", "score"] and p["tag_count"] == 4, p
    assert p["max_depth"] == 3, p
    assert p["attribute_count"] == 3, p
    assert p["text_element_count"] == 3, p
    assert p["max_text_length"] == len("Alice"), p
    # XML declaration and a namespaced root local-name.
    p = m.profile_xml_text('<?xml version="1.0" encoding="UTF-8"?>\n' + CLEAN)
    assert p["ok"] is True and p["element_count"] == 6, p
    p = m.profile_xml_text('<x:root xmlns:x="urn:example"><x:item>hi</x:item></x:root>')
    assert p["ok"] is True and p["root_tag"] == "root", p
    assert p["tags"] == ["item", "root"] and p["max_text_length"] == 2, p
    # Whitespace-only text does not count as a text element.
    p = m.profile_xml_text('<root>\n  <a>  </a>\n</root>')
    assert p["ok"] is True and p["text_element_count"] == 0 and p["max_text_length"] == 0, p
    # Empty / blank-only input.
    for text in ("", "  \n\n"):
        p = m.profile_xml_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
        assert p["total_entries"] == 0 and p["root_tag"] == "", p
    # Invalid XML: mismatched tags, no root, plain non-XML text.
    for text in ("<root><open></root>", "<unclosed>", "not xml at all"):
        p = m.profile_xml_text(text)
        assert p["ok"] is False and p["kind"] == "empty", p
        assert len(p["findings"]) == 1 and p["findings"][0].startswith("invalid XML"), p
        assert p["codes"] == p["findings"], p
    # BOM handled.
    p = m.profile_xml_text(chr(0xfeff) + CLEAN)
    assert p["ok"] is True and p["root_tag"] == "root", p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.xml"
        good.write_text(CLEAN, encoding="utf-8")
        secret = root / "secret.xml"
        secret.write_text('<root token="SecretAttrValue"><name>SecretTextValue</name></root>', encoding="utf-8")
        bad = root / "bad.xml"
        bad.write_text("<root><open></root>", encoding="utf-8")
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
        assert out["total_entries"] == 6 and out["codes"] == [], out
        dumped = json.dumps(m.profile_path(str(secret))[1])
        assert "SecretAttrValue" not in dumped, dumped
        assert "SecretTextValue" not in dumped, dumped
        assert "Alice" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
