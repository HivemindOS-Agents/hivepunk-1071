"""D22 tests: empty Markdown link targets.

Standalone: python3 test_empty_link.py
Also importable: run_tests() returns the count checked.
Stdlib only, no network; fixtures are in-memory text.
"""
import md_local_link_check as m


def _one(text):
    return m.profile_markdown_text(text)


def run_tests():
    checks = 0
    # Every empty-target spelling is an empty target (D22),
    # counted once, on its own line, and not local/external.
    for fragment in ("[]()", "[x]()", "[x]( )", "[x](<>)", "[x](  )", "![alt]()"):
        p = _one("before\n" + fragment + "\nafter\n")
        checks += 1
        assert p["link_count"] == 1, (fragment, p)
        assert p["empty_target_count"] == 1, (fragment, p)
        assert p["empty_target_lines"] == [2], (fragment, p)
        assert p["local_link_count"] == 0, (fragment, p)
        assert p["external_link_count"] == 0, (fragment, p)
        assert p["anchor_link_count"] == 0, (fragment, p)
        assert p["missing_target_lines"] == [], (fragment, p)
        assert "line 2: empty link target" in p["findings"], (fragment, p)
        assert p["ok"] is False, (fragment, p)
    # []( ) is both empty target and empty text, in that order.
    p = _one("[]( )\n")
    checks += 1
    assert p["empty_target_lines"] == [1] and p["empty_text_lines"] == [1], p
    assert p["findings"] == ["line 1: empty link target", "line 1: empty link text"], p
    # Non-empty targets are not empty links.
    for fragment, key in (("[x](other.md)", "local_link_count"),
                          ("[x](#sec)", "anchor_link_count"),
                          ("[x](https://example.invalid/p)", "external_link_count"),
                          ("[x](<other.md>)", "local_link_count"),
                          ('[x](other.md "Title")', "local_link_count")):
        p = _one(fragment + "\n")
        checks += 1
        assert p["empty_target_count"] == 0, (fragment, p)
        assert p["empty_target_lines"] == [] and p["missing_target_lines"] == [], (fragment, p)
        assert p[key] == 1, (fragment, p)
        assert p["findings"] == [] and p["ok"] is True, (fragment, p)
    # Empty text alone (target present) is its own finding.
    p = _one("[](other.md)\n")
    checks += 1
    assert p["empty_target_count"] == 0 and p["local_link_count"] == 1, p
    assert p["empty_text_lines"] == [1], p
    assert p["findings"] == ["line 1: empty link text"], p
    # Multiple links on one line / across lines: line numbers exact.
    p = _one("[a]() and [b](other.md)\nno links\n[c]( ) [d](<>)\n")
    checks += 1
    assert p["link_count"] == 4 and p["local_link_count"] == 1, p
    assert p["empty_target_count"] == 3 and p["empty_target_lines"] == [1, 3, 3], p
    assert p["findings"] == ["line 1: empty link target", "line 3: empty link target", "line 3: empty link target"], p
    # No links at all is clean here (existence is not judged).
    p = _one("plain text\n")
    checks += 1
    assert p["link_count"] == 0 and p["ok"] is True, p
    # With a base dir, an empty target is never also 'missing'.
    p = m.profile_markdown_text("[x]()\n[y](nope.md)\n", base_dir=".")
    checks += 1
    assert p["empty_target_lines"] == [1] and p["missing_target_lines"] == [2], p
    assert p["findings"] == ["line 1: empty link target", "line 2: missing local target: nope.md"], p
    return checks


def main():
    n = run_tests()
    print("test_empty_link (D22): %d checks passed" % n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
