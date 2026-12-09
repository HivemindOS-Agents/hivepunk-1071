"""Self-test for texel_skills_check on temp fixtures."""
import tempfile
from pathlib import Path

import texel_skills_check as tsc

VALID = "---\nname: my-skill\ndescription: Does a useful thing.\n---\n# My Skill\nBody.\n"


def expect_errors(text, needle):
    errs = tsc.check_text(text)
    assert any(needle in e for e in errs), (needle, errs)
    return errs


def readme_cases():
    marker = tsc.DISCLOSURE_MARKER
    assert marker and "Texel" in marker, marker
    # pass: marker on the first line
    assert tsc.check_readme_text("Disclosure: " + marker + " third party.\n\n# Title\n") == []
    assert tsc.check_readme_text(marker) == []
    assert tsc.check_readme_text("\ufeff" + marker + "\n# T\n") == []
    # missing: marker nowhere
    assert tsc.check_readme_text("# Title\nNo disclosure.\n") == ["README missing Texel disclosure"]
    assert tsc.check_readme_text("") == ["README missing Texel disclosure"]
    assert tsc.check_readme_text('{"thirdParty": "Other"}\n') == ["README missing Texel disclosure"]
    # not at top: marker present but not on line 1
    not_top = "# Title\n" + marker + "\n"
    assert tsc.check_readme_text(not_top) == ["README disclosure not on first line"]
    assert tsc.check_readme_text("\n" + marker + "\n") == ["README disclosure not on first line"]
    assert tsc.check_readme_text("# Title\n\nText\n" + marker) == ["README disclosure not on first line"]

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        ok = root / "ok.md"
        ok.write_text(marker + " - third party\n# T\n", encoding="utf-8")
        miss = root / "miss.md"
        miss.write_text("# T\n", encoding="utf-8")
        late = root / "late.md"
        late.write_text("# T\n" + marker + "\n", encoding="utf-8")
        assert tsc.check_readme_path(str(ok)) == (str(ok), [])
        assert tsc.check_readme_path(str(miss))[1] == ["README missing Texel disclosure"]
        assert tsc.check_readme_path(str(late))[1] == ["README disclosure not on first line"]
        assert tsc.check_readme_path(str(root / "nope.md"))[1] == ["file not found"]
        assert tsc.main(["--readme", str(ok)]) == 0
        assert tsc.main(["--readme", str(miss)]) == 1
        assert tsc.main(["--readme", str(late)]) == 1
        assert tsc.main(["--readme", str(root / "nope.md")]) == 1
        assert tsc.main(["--readme"]) == 2
        assert tsc.main(["--readme", "--other"]) == 2
        skill = root / "s"
        skill.mkdir()
        (skill / "SKILL.md").write_text(VALID, encoding="utf-8")
        assert tsc.main(["--readme", str(ok), str(skill)]) == 0
        assert tsc.main(["--readme", str(miss), str(skill)]) == 1

    # this folder's own README must carry the disclosure on line 1
    own = Path(__file__).resolve().parent / "README.md"
    assert tsc.check_readme_path(str(own))[1] == [], tsc.check_readme_path(str(own))


def main():
    fields, errors = tsc.parse_frontmatter(VALID)
    assert errors == [], errors
    assert fields == {"name": "my-skill", "description": "Does a useful thing."}, fields
    assert tsc.check_text(VALID) == []
    assert tsc.check_text("# No frontmatter\n") == ["missing frontmatter"]
    expect_errors("---\nname: my-skill\ndescription: Does a useful thing.\n", "unclosed")
    expect_errors("---\ndescription: Does a useful thing.\n---\n", "missing required field: name")
    expect_errors("---\nname: my-skill\n---\n", "missing required field: description")
    expect_errors("---\nname: Bad Name\ndescription: Does a useful thing.\n---\n", "not a slug")
    expect_errors("---\nname: -bad-\ndescription: Does a useful thing.\n---\n", "not a slug")
    expect_errors("---\nname: ok-name\ndescription: short\n---\n", "description too short")
    expect_errors("---\nname: a\nname: b\ndescription: Does a useful thing.\n---\n", "duplicate key: name")
    expect_errors("---\nname : ok-name\nbadline\ndescription: Does a useful thing.\n---\n", "bad frontmatter line")
    expect_errors("---\nname: " + "a" * 65 + "\ndescription: Does a useful thing.\n---\n", "name too long")
    assert tsc.parse_frontmatter("---\nname: 'quoted-skill'\ndescription: \"Quoted desc here.\"\n---\n")[0]["name"] == "quoted-skill"

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good_dir = root / "my-skill"
        good_dir.mkdir()
        (good_dir / "SKILL.md").write_text(VALID, encoding="utf-8")
        bad_file = root / "SKILL.md"
        bad_file.write_text("---\nname: Bad\n---\n", encoding="utf-8")
        empty_dir = root / "empty"
        empty_dir.mkdir()
        assert tsc.check_path(str(good_dir)) == (str(good_dir / "SKILL.md"), [])
        assert tsc.check_path(str(bad_file))[1]
        assert tsc.check_path(str(empty_dir))[1] == ["file not found"]
        assert tsc.check_path(str(root / "nope"))[1] == ["file not found"]
        assert tsc.main([str(good_dir)]) == 0
        assert tsc.main([str(good_dir), str(bad_file)]) == 1
        assert tsc.main([str(root / "missing")]) == 1
        assert tsc.main([]) == 2
        assert tsc.main(["--help"]) == 2

    readme_cases()
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
