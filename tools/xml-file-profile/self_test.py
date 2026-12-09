"""Self-test for xml_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import xml_profile as m

CLEAN = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<root secret="do-not-leak-attr">'
    '<child>hello-secret-text</child>'
    '<child x="2">hi</child>'
    '<empty/>'
    '</root>\n'
)


def main():
    p = m.profile_xml_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True and p["findings"] == [], p
    assert p["keys"] == ["root"] and p["key_count"] == 1, p
    assert p["total_entries"] == 4 and p["element_count"] == 4, p
    assert p["tag_counts"] == {"child": 2, "empty": 1, "root": 1}, p
    assert p["attribute_count"] == 2 and p["leaf_count"] == 3, p
    assert p["text_node_count"] == 2 and p["max_text_length"] == 17, p
    assert p["max_depth"] == 2, p
    # BOM handled; namespaces stripped to local names, declarations not attributes.
    text = chr(0xfeff) + '<r xmlns="urn:x" xmlns:p="urn:y"><p:item id="9">v</p:item></r>'
    p = m.profile_xml_text(text)
    assert p["ok"] is True and p["element_count"] == 2 and p["max_depth"] == 2, p
    assert p["tag_counts"] == {"item": 1, "r": 1} and p["attribute_count"] == 1, p
    assert p["leaf_count"] == 1 and p["text_node_count"] == 1 and p["max_text_length"] == 1, p
    # Depth: root=1, each nested element adds one level.
    p = m.profile_xml_text("<a><b><c><d>deep</d></c></b></a>")
    assert p["element_count"] == 4 and p["max_depth"] == 4 and p["leaf_count"] == 1, p
    assert p["max_text_length"] == 4 and p["root"] if False else p["keys"] == ["a"], p
    # Whitespace text is not a text node; unicode length counts characters.
    p = m.profile_xml_text("<a>  <b>h\u00e9llo</b>  </a>")
    assert p["text_node_count"] == 1 and p["max_text_length"] == 5, p
    # Single root with no children/text/attributes is clean.
    p = m.profile_xml_text("<only/>")
    assert p["ok"] is True and p["total_entries"] == 1 and p["leaf_count"] == 1, p
    assert p["text_node_count"] == 0 and p["attribute_count"] == 0, p
    # Empty and blank-only files.
    for text in ("", "  \n\t "):
        p = m.profile_xml_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
        assert p["total_entries"] == 0 and p["tag_counts"] == {} and p["keys"] == [], p
    # Invalid XML: one finding, kind invalid, no traceback-shaped profile.
    for text in ("<root><a></root>", "<root>", "not xml <", "<a/><b/>"):
        p = m.profile_xml_text(text)
        assert p["kind"] == "invalid" and p["ok"] is False and len(p["findings"]) == 1, p
        assert p["findings"][0].startswith("invalid xml: "), p
        assert p["total_entries"] == 0, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.xml"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.xml"
        bad.write_text("<root><a></root>", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.xml"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.xml")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        assert m.main(["--bogus", str(good)]) == 2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["total_entries"] == 4 and out["keys"] == ["root"], out
        dumped = json.dumps(out)
        assert "do-not-leak-attr" not in dumped and "hello-secret-text" not in dumped, out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
