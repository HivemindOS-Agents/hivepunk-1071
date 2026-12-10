"""Self-test for html_data_profile on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import html_data_profile as m

CLEAN = '<html lang="en"><body><p class="x">Hello</p><br><p>Hi</p></body></html>\n'


def main():
    p = m.profile_html_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["element_count"] == 5 and p["total_entries"] == 5, p
    assert p["tags"] == ["body", "br", "html", "p"], p
    assert p["tag_count"] == 4, p
    assert p["attribute_count"] == 2, p
    assert p["max_depth"] == 3, p
    assert p["max_text_length"] == 5, p
    assert p["comment_count"] == 0, p
    # Self-closing tags count once and do not deepen the stack.
    p = m.profile_html_text('<r><a/><b>x</b></r>')
    assert p["ok"] is True and p["element_count"] == 3, p
    assert p["tags"] == ["a", "b", "r"] and p["max_depth"] == 2, p
    # Void elements do not deepen the stack.
    p = m.profile_html_text('<div><img src="x.png"><hr>text</div>')
    assert p["ok"] is True and p["element_count"] == 3, p
    assert p["max_depth"] == 2 and p["attribute_count"] == 1, p
    # Comments are counted, not elements; doctype is ignored.
    p = m.profile_html_text('<!doctype html><!-- hi --><r><a/></r>')
    assert p["ok"] is True and p["element_count"] == 2, p
    assert p["comment_count"] == 1 and p["max_text_length"] == 0, p
    # Uppercase tags normalise to lowercase.
    p = m.profile_html_text('<DIV><P>x</P></DIV>')
    assert p["ok"] is True and p["tags"] == ["div", "p"], p
    # Mismatched / unclosed tags do not crash and still profile.
    p = m.profile_html_text('<div><span>oops</div>')
    assert p["ok"] is True and p["element_count"] == 2, p
    assert p["max_depth"] == 2, p
    p = m.profile_html_text('<div><span>oops')
    assert p["ok"] is True and p["element_count"] == 2, p
    # Whitespace-only text does not count toward max text length.
    p = m.profile_html_text('<r>\n  <a>  </a>\n</r>')
    assert p["ok"] is True and p["max_text_length"] == 0, p
    # Text-only input is a document with no elements.
    p = m.profile_html_text('just text')
    assert p["ok"] is True and p["element_count"] == 0, p
    assert p["max_text_length"] == 9, p
    # Empty / blank-only input.
    for text in ("", "  \n\n"):
        p = m.profile_html_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["element_count"] == 0, p
        assert p["codes"] == p["findings"], p
    # BOM handled.
    p = m.profile_html_text(chr(0xfeff) + CLEAN)
    assert p["ok"] is True and p["element_count"] == 5, p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.html"
        good.write_text(CLEAN, encoding="utf-8")
        secret = root / "secret.html"
        secret.write_text('<p token="SecretAttrValue">SecretTextValue</p>', encoding="utf-8")
        bad = root / "bad.html"
        bad.write_text('', encoding="utf-8")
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
        assert out["total_entries"] == 5 and out["codes"] == [], out
        dumped = json.dumps(m.profile_path(str(secret))[1])
        assert "SecretAttrValue" not in dumped, dumped
        assert "SecretTextValue" not in dumped, dumped
        assert "Hello" not in json.dumps(out), out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
