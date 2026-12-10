"""Self-test for html_data_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import html_data_profile as m

CLEAN = ('<html lang="en"><body><h1 id="x">Title</h1>'
         '<p>Hello world</p><p>Hi<br>there</p></body></html>\n')


def main():
    p = m.profile_html_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["element_count"] == 6 and p["total_entries"] == 6, p
    assert p["tags"] == ["body", "br", "h1", "html", "p"] and p["tag_count"] == 5, p
    assert p["max_depth"] == 4, p
    assert p["attribute_count"] == 2, p
    assert p["text_chunk_count"] == 4 and p["text_element_count"] == 4, p
    assert p["max_text_length"] == len("Hello world"), p
    # Upper-case tags are normalised.
    p = m.profile_html_text('<DIV><P>Hi</P></DIV>')
    assert p["ok"] is True and p["tags"] == ["div", "p"] and p["max_depth"] == 2, p
    # Self-closing tag counts once and does not stay open.
    p = m.profile_html_text('<root><item/>text</root>')
    assert p["ok"] is True and p["element_count"] == 2 and p["max_depth"] == 2, p
    assert p["text_chunk_count"] == 1 and p["max_text_length"] == 4, p
    # Void elements do not need a closing tag.
    p = m.profile_html_text('<p>a<hr>b</p>')
    assert p["ok"] is True and p["element_count"] == 2 and p["tags"] == ["hr", "p"], p
    # A stray/mismatched end tag is ignored, not a crash.
    p = m.profile_html_text('<div>hi</span></div>')
    assert p["ok"] is True and p["element_count"] == 1, p
    # Whitespace-only text does not count as a text chunk.
    p = m.profile_html_text('<root>\n  <a>  </a>\n</root>')
    assert p["ok"] is True and p["text_chunk_count"] == 0 and p["max_text_length"] == 0, p
    # Unclosed tags are reported in stack order.
    p = m.profile_html_text('<div><span>hi')
    assert p["ok"] is False, p
    assert p["findings"] == ["unclosed tag: div", "unclosed tag: span"], p
    assert p["codes"] == p["findings"], p
    # Empty / blank-only input.
    for text in ("", "  \n\n"):
        p = m.profile_html_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"] and p["ok"] is False, p
    # BOM handled.
    p = m.profile_html_text(chr(0xfeff) + CLEAN)
    assert p["ok"] is True and p["element_count"] == 6, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.html"
        good.write_text(CLEAN, encoding="utf-8")
        secret = root / "secret.html"
        secret.write_text('<p token="SecretAttrValue">SecretTextValue</p>', encoding="utf-8")
        bad = root / "bad.html"
        bad.write_text('<div><span>hi', encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.html"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(secret)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.html")]) == 1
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
        assert "Hello world" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
