"""Parse and verify one provenance markdown row (stdlib only)."""
import re

_ISSUE_RE = re.compile(r"^(?:[A-Za-z0-9_.-]+/)?[A-Za-z0-9_.-]+/issues#[0-9]+$")


def split_row(text):
    """Return list of stripped cells from a single markdown table row."""
    line = text.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [cell.strip() for cell in line.split("|")]


def parse_provenance_row(text):
    """Return {label: value} for labelled pairs in the row."""
    cells = split_row(text)
    row = {}
    for i in range(0, len(cells) - 1, 2):
        row[cells[i]] = cells[i + 1]
    return row


def check_issue_cell(row, expected=None):
    """Return 'ok: Issue cell is <value>' or raise ValueError."""
    if "Issue" not in row:
        raise ValueError("missing Issue cell")
    value = row["Issue"]
    if not _ISSUE_RE.match(value):
        raise ValueError("Issue cell is not repo/issues#N: " + value)
    if expected is not None and value != expected:
        raise ValueError("Issue cell is " + value + ", expected " + expected)
    return "ok: Issue cell is " + value


def main(argv=None):
    import sys
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) not in (1, 2):
        print("usage: provenance_row.py ROW [EXPECTED_ISSUE]", file=sys.stderr)
        return 2
    try:
        row = parse_provenance_row(args[0])
        print(check_issue_cell(row, args[1] if len(args) == 2 else None))
    except ValueError as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
