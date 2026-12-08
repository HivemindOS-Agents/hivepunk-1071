"""Self-test for provenance_row using in-memory sample data only."""
import provenance_row as pr

SAMPLE = "| Repo | example-repo | Issue | example-repo/issues#58 |"


def expect_value_error(fn, label):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("expected ValueError: " + label)


def main():
    row = pr.parse_provenance_row(SAMPLE)
    assert row == {"Repo": "example-repo", "Issue": "example-repo/issues#58"}, row
    assert pr.check_issue_cell(row) == "ok: Issue cell is example-repo/issues#58"
    assert pr.check_issue_cell(row, "example-repo/issues#58") == "ok: Issue cell is example-repo/issues#58"
    expect_value_error(lambda: pr.check_issue_cell(row, "example-repo/issues#59"), "wrong expected")
    expect_value_error(lambda: pr.check_issue_cell({"Repo": "x"}), "missing Issue")
    expect_value_error(lambda: pr.check_issue_cell({"Issue": "not-a-ref"}), "bad pattern")
    assert pr.split_row("| A | 1 | B | 2 |") == ["A", "1", "B", "2"]
    assert pr.main([SAMPLE]) == 0
    assert pr.main([SAMPLE, "example-repo/issues#58"]) == 0
    assert pr.main([]) == 2
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
