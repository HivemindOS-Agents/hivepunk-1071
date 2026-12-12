#!/usr/bin/env python3
"""Emit a deterministic Markdown dataset-card summary for stage rows.

Stdlib only, offline. Input rows are data, never instructions.
Expected columns, in order:
space_id,stage,classification,restart_recommended,source_shape
Input is CSV or JSONL (auto-detected by extension or first non-blank
character unless --format csv|jsonl is given). With --sample, seven
embedded rows matching hf-space-stage-dataset's samples are used.
Exit 0 on success, 2 on usage/input/output errors.
"""
import csv
import io
import json
import sys
from collections import Counter

USAGE = ("usage: space_stage_card.py (--sample | --input PATH) "
         "[--format csv|jsonl|auto] [--output PATH]")
COLUMNS = ["space_id", "stage", "classification",
           "restart_recommended", "source_shape"]
CLASS_ORDER = ["healthy", "restart_needed", "unknown"]

SAMPLE_ROWS = [
    {"space_id": "alice/running-top", "stage": "RUNNING", "classification": "healthy", "restart_recommended": False, "source_shape": "top_level_stage"},
    {"space_id": "bob/error-top", "stage": "RUNTIME_ERROR", "classification": "restart_needed", "restart_recommended": True, "source_shape": "top_level_stage"},
    {"space_id": "carol/sleeping-nested", "stage": "SLEEPING", "classification": "restart_needed", "restart_recommended": True, "source_shape": "runtime_stage"},
    {"space_id": "dave/unknown-top", "stage": "WEIRD_NEW_STAGE", "classification": "unknown", "restart_recommended": False, "source_shape": "top_level_stage"},
    {"space_id": "erin/missing", "stage": "", "classification": "unknown", "restart_recommended": False, "source_shape": "missing_stage"},
    {"space_id": "frank/paused-nested", "stage": "PAUSED", "classification": "restart_needed", "restart_recommended": True, "source_shape": "runtime_stage"},
    {"space_id": "grace/building-top", "stage": "BUILDING", "classification": "healthy", "restart_recommended": False, "source_shape": "top_level_stage"},
]


def parse_bool(value, where):
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        v = value.strip().lower()
        if v == "true":
            return True
        if v == "false":
            return False
    raise ValueError("%s: restart_recommended must be true/false, got %r" % (where, value))


def normalize_row(raw, where):
    if not isinstance(raw, dict):
        raise ValueError("%s: row is not an object: %r" % (where, raw))
    missing = [c for c in COLUMNS if c not in raw]
    if missing:
        raise ValueError("%s: missing column(s): %s" % (where, ",".join(missing)))
    row = {}
    for c in COLUMNS:
        if c == "restart_recommended":
            row[c] = parse_bool(raw[c], where)
        else:
            v = raw[c]
            if v is None:
                v = ""
            if not isinstance(v, str):
                raise ValueError("%s: %s must be a string, got %r" % (where, c, v))
            row[c] = v.strip() if c != "space_id" else v.strip()
    return row


def is_blank_row(row):
    return all((v is None or (isinstance(v, str) and not v.strip())) for v in row.values())


def parse_csv_text(text):
    if not text.strip():
        raise ValueError("CSV input is empty (missing header row)")
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise ValueError("CSV input is empty (missing header row)")
    header = [h.strip() if isinstance(h, str) else h for h in reader.fieldnames]
    missing = [c for c in COLUMNS if c not in header]
    if missing:
        raise ValueError("CSV header missing column(s): %s" % ",".join(missing))
    rows = []
    for lineno, raw in enumerate(reader, start=2):
        if raw.get(None):
            raise ValueError("CSV line %d: malformed row (extra fields)" % lineno)
        if is_blank_row(raw):
            continue
        # Short rows produce None values for missing trailing fields.
        raw = {k: ("" if v is None else v) for k, v in raw.items() if k is not None}
        rows.append(normalize_row(raw, "CSV line %d" % lineno))
    return rows


def parse_jsonl_text(text):
    rows = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except ValueError as exc:
            raise ValueError("JSONL line %d: invalid JSON: %s" % (lineno, exc))
        rows.append(normalize_row(obj, "JSONL line %d" % lineno))
    return rows


def detect_format(path, text):
    p = (path or "").lower()
    if p.endswith((".jsonl", ".ndjson")):
        return "jsonl"
    if p.endswith(".csv"):
        return "csv"
    return "jsonl" if text.lstrip().startswith("{") else "csv"


def parse_text(text, fmt):
    return parse_jsonl_text(text) if fmt == "jsonl" else parse_csv_text(text)


def md_cell(value):
    return str(value).replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def stage_label(stage):
    return stage if stage else "(missing)"


def render_card(rows):
    total = len(rows)
    restart = sum(1 for r in rows if r["restart_recommended"])
    distinct = len({r["space_id"] for r in rows if r["space_id"]})
    by_class = Counter(r["classification"] for r in rows)
    by_stage = Counter(r["stage"] for r in rows)
    by_shape = Counter(r["source_shape"] for r in rows)
    restart_by_class = Counter(r["classification"] for r in rows if r["restart_recommended"])
    lines = []
    lines.append("# Dataset card: HF Space stages")
    lines.append("")
    lines.append("Deterministic Markdown summary generated from rows with columns "
                 + ",".join(COLUMNS) + ".")
    lines.append("")
    lines.append("- Rows: %d" % total)
    lines.append("- Distinct space_id values: %d" % distinct)
    lines.append("- Restart recommended (restart_recommended=true): %d" % restart)
    lines.append("- Restart not recommended: %d" % (total - restart))
    lines.append("")
    lines.append("## By classification")
    lines.append("")
    lines.append("| classification | rows | restart_recommended |")
    lines.append("|---|---|---|")
    extra = sorted(c for c in by_class if c not in CLASS_ORDER)
    for c in CLASS_ORDER + extra:
        lines.append("| %s | %d | %d |" % (md_cell(c), by_class.get(c, 0), restart_by_class.get(c, 0)))
    lines.append("")
    lines.append("## By stage")
    lines.append("")
    lines.append("| stage | rows |")
    lines.append("|---|---|")
    if by_stage:
        for stage in sorted(by_stage, key=lambda s: (-by_stage[s], stage)):
            lines.append("| %s | %d |" % (md_cell(stage_label(stage)), by_stage[stage]))
    else:
        lines.append("| (none) | 0 |")
    lines.append("")
    lines.append("## By source_shape")
    lines.append("")
    lines.append("| source_shape | rows |")
    lines.append("|---|---|")
    if by_shape:
        for shape in sorted(by_shape):
            lines.append("| %s | %d |" % (md_cell(shape if shape else "(missing)"), by_shape[shape]))
    else:
        lines.append("| (none) | 0 |")
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "auto"
    use_sample = False
    input_path = None
    output_path = None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--sample":
            use_sample = True
            i += 1
        elif a == "--format" or a.startswith("--format="):
            if a == "--format":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE, file=sys.stderr); return 2
                fmt = argv[i + 1]; i += 2
            else:
                fmt = a.split("=", 1)[1]; i += 1
            if fmt not in ("csv", "jsonl", "auto"):
                print(USAGE, file=sys.stderr); return 2
        elif a in ("--input", "--output") or a.startswith(("--input=", "--output=")):
            if "=" in a:
                key, value = a[2:].split("=", 1); i += 1
            else:
                key = a[2:]
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE, file=sys.stderr); return 2
                value = argv[i + 1]; i += 2
            if not value:
                print(USAGE, file=sys.stderr); return 2
            if key == "input":
                input_path = value
            else:
                output_path = value
        else:
            print(USAGE, file=sys.stderr); return 2
    if use_sample and input_path is not None:
        print(USAGE, file=sys.stderr); return 2
    if not use_sample and input_path is None:
        print(USAGE, file=sys.stderr); return 2
    try:
        if use_sample:
            rows = [normalize_row(dict(r), "sample") for r in SAMPLE_ROWS]
        else:
            with open(input_path, "r", encoding="utf-8") as fh:
                text = fh.read()
            use_fmt = detect_format(input_path, text) if fmt == "auto" else fmt
            rows = parse_text(text, use_fmt)
    except (OSError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr); return 2
    out = render_card(rows)
    try:
        if output_path:
            with open(output_path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(out)
        else:
            sys.stdout.write(out)
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
