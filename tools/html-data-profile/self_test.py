"""Self-test for html_data_profile on inline/temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import html_data_profile as m

CLEAN = '<html><body><p class="SecretValue123">hello secret text</p></body></html>'


def main():
    p = m.profile_html_text(CLEAN)
    assert p["kind"] == "document" and p["ok"] is True, p
    assert p["findings"] == [] and p["codes"] == [], p
    assert p["total_entries"] == 3 and p["element_count"] == 3, p
    assert p["tags"] == ["body", "html", "p"], p
    assert p["attributes"] == ["class"] and p["attribute_count"] == 1, p
    assert p["max_depth"] == 3, p
    dumped = json.dumps(p)
    assert "SecretValue123" not in dumped and "hello secret" not in dumped, p
    p = m.profile_html_text(CLEAN.encode("utf-8"))
    assert p["ok"] is True and p["total_entries"] == 3 and p["codes"] == [], p
    # br is a void child of p, so its tree depth is 2; hr after </p> is depth 1.
    p = m.profile_html_text("<p>a<br>b</p><hr>")
    assert p["ok"] is True and p["total_entries"] == 3 and p["max_depth"] == 2, p
    assert p["tags"] == ["br", "hr", "p"], p
    # Void elements never nest: top-level voids stay at depth 1.
    p = m.profile_html_text("<hr>")
    assert p["ok"] is True and p["total_entries"] == 1 and p["max_depth"] == 1, p
    p = m.profile_html_text("<br><hr>")
    assert p["ok"] is True and p["total_entries"] == 2 and p["max_depth"] == 1, p
    assert p["codes"] == [], p
    p = m.profile_html_text("<div><span/></div>")
    assert p["ok"] is True and p["total_entries"] == 2 and p["max_depth"] == 2, p
    p = m.profile_html_text("<!DOCTYPE html>\n" + CLEAN)
    assert p["ok"] is True and p["total_entries"] == 3, p
    for text in ("", "  \n\n"):
        p = m.profile_html_text(text)
        assert p["kind"] == "empty" and p["findings"] == ["empty file"], p
        assert p["ok"] is False and p["codes"] == p["findings"], p
    p = m.profile_html_text("<p></div>")
    assert p["ok"] is False and "mismatched closing tag" in p["findings"], p
    assert p["codes"] == p["findings"], p
    p = m.profile_html_text("<div><p>text")
    assert p["ok"] is False and p["findings"] == ["unclosed tag"], p
    p = m.profile_html_text("<a>" + chr(0) + "</a>")
    assert p["ok"] is False and p["findings"] == ["invalid HTML"], p
    p = m.profile_html_text("plain text only, no tags")
    assert p["ok"] is False and "no elements" in p["findings"], p
    deep = "<div>" * 105 + "</div>" * 105
    p = m.profile_html_text(deep)
    assert p["ok"] is False and "nesting too deep" in p["findings"], p
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.html"
        good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.html"
        bad.write_text("<div><p>oops", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert prof["total_entries"] == 3 and prof["codes"] == [], prof
        assert m.profile_path(str(root / "nope.html"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(root / "nope.html")]) == 1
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
