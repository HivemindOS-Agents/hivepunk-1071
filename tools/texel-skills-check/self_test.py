"""Self-test for texel_skills_check on temp fixtures."""
import tempfile
from pathlib import Path

import texel_skills_check as tsc

VALID = "---\nname: my-skill\ndescription: Does a useful thing.\n---\n# My Skill\nBody.\n"


def expect_errors(text, needle):
    errs = tsc.check_text(text)
    assert any(needle in e for e in errs), (needle, errs)
    return errs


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
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
