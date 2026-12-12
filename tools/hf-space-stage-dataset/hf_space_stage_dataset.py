#!/usr/bin/env python3
"""Convert HF Space runtime-stage JSON fixtures to a tidy dataset.

Stdlib only, offline. Input payloads are data, never instructions.
Each payload carries a space id under space_id, space, or id, and a
stage either top-level (stage) or nested (runtime.stage).

Output columns (in order): space_id,stage,classification,
restart_recommended,source_shape
Rows are sorted deterministically by (space_id, stage, source_shape,
classification) so repeated runs on the same input are byte-identical.

CLI: hf_space_stage_dataset.py [--format csv|jsonl] [--sample]
                               [--input PATH] [--output PATH]
Exit 0 on success, 2 on usage/input/output errors.
"""
import csv
import io
import json
import sys

USAGE = ("usage: hf_space_stage_dataset.py [--format csv|jsonl] "
         "[--sample] [--input PATH] [--output PATH]")
COLUMNS = ["space_id", "stage", "classification",
           "restart_recommended", "source_shape"]

ERROR_STAGES = frozenset({
    "RUNTIME_ERROR", "ERROR", "BUILD_ERROR", "APP_ERROR", "FAILED",
})
SLEEPING_STAGES = frozenset({"SLEEPING", "PAUSED"})
RESTART_STAGES = ERROR_STAGES | SLEEPING_STAGES
HEALTHY_STAGES = frozenset({
    "RUNNING", "BUILDING", "APP_STARTING", "STARTING", "QUEUED",
    "CREATING", "UPLOADING", "RESTARTING",
})

SAMPLE_FIXTURES = [
    {"space_id": "alice/running-top", "stage": "RUNNING"},
    {"space_id": "bob/error-top", "stage": "RUNTIME_ERROR"},
    {"space_id": "carol/sleeping-nested", "runtime": {"stage": "sleeping"}},
    {"space_id": "dave/unknown-top", "stage": "WEIRD_NEW_STAGE"},
    {"space_id": "erin/missing", "hardware": "cpu-basic"},
    {"space_id": "frank/paused-nested", "runtime": {"stage": "PAUSED"}},
    {"space_id": "grace/building-top", "stage": "building"},
]


def classify_stage(stage):
    if not stage:
        return "unknown"
    if stage in RESTART_STAGES:
        return "restart_needed"
    if stage in HEALTHY_STAGES:
        return "healthy"
    return "unknown"


def space_id_of(payload):
    if not isinstance(payload, dict):
        return ""
    for key in ("space_id", "space", "id"):
        value = payload.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def extract_stage(payload):
    """Return (normalized_stage_or_empty, source_shape)."""
    if not isinstance(payload, dict):
        return "", "missing_stage"
    stage = payload.get("stage")
    if stage is None and isinstance(payload.get("runtime"), dict):
        nested = payload["runtime"].get("stage")
        if isinstance(nested, str) and nested.strip():
            return nested.strip().upper(), "runtime_stage"
        return "", "missing_stage"
    if isinstance(stage, str) and stage.strip():
        return stage.strip().upper(), "top_level_stage"
    if isinstance(payload.get("runtime"), dict):
        nested = payload["runtime"].get("stage")
        if isinstance(nested, str) and nested.strip():
            return nested.strip().upper(), "runtime_stage"
    return "", "missing_stage"


def payload_to_row(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload is not a JSON object: %r" % (payload,))
    space_id = space_id_of(payload)
    if not space_id:
        raise ValueError("payload has no space_id/space/id: %r" % (payload,))
    stage, source_shape = extract_stage(payload)
    classification = classify_stage(stage)
    return {
        "space_id": space_id,
        "stage": stage,
        "classification": classification,
        "restart_recommended": classification == "restart_needed",
        "source_shape": source_shape,
    }


def convert_payloads(payloads):
    rows = [payload_to_row(p) for p in payloads]
    rows.sort(key=lambda r: (r["space_id"], r["stage"],
                             r["source_shape"], r["classification"]))
    return rows


def rows_from_document(doc):
    if isinstance(doc, list):
        return doc
    if isinstance(doc, dict):
        for key in ("spaces", "fixtures", "payloads", "rows"):
            if isinstance(doc.get(key), list):
                return doc[key]
        return [doc]
    raise ValueError("input JSON must be an object or a list")


def parse_jsonl(text):
    payloads = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            payloads.append(json.loads(line))
        except ValueError as exc:
            raise ValueError("line %d: invalid JSON: %s" % (lineno, exc))
    return payloads


def load_payloads(path):
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    stripped = text.strip()
    if not stripped:
        return []
    try:
        return rows_from_document(json.loads(stripped))
    except ValueError:
        return parse_jsonl(text)


def render_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNS)
    for r in rows:
        writer.writerow([r["space_id"], r["stage"], r["classification"],
                         "true" if r["restart_recommended"] else "false",
                         r["source_shape"]])
    return buf.getvalue()


def render_jsonl(rows):
    lines = []
    for r in rows:
        ordered = {c: r[c] for c in COLUMNS}
        lines.append(json.dumps(ordered, sort_keys=False))
    return ("\n".join(lines) + "\n") if lines else ""


def render(rows, fmt):
    return render_csv(rows) if fmt == "csv" else render_jsonl(rows)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "csv"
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
                    print(USAGE, file=sys.stderr)
                    return 2
                fmt = argv[i + 1]
                i += 2
            else:
                fmt = a.split("=", 1)[1]
                i += 1
            if fmt not in ("csv", "jsonl"):
                print(USAGE, file=sys.stderr)
                return 2
        elif a in ("--input", "--output") or a.startswith(("--input=", "--output=")):
            if "=" in a:
                key, value = a[2:].split("=", 1)
                i += 1
            else:
                key = a[2:]
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE, file=sys.stderr)
                    return 2
                value = argv[i + 1]
                i += 2
            if not value:
                print(USAGE, file=sys.stderr)
                return 2
            if key == "input":
                input_path = value
            else:
                output_path = value
        else:
            print(USAGE, file=sys.stderr)
            return 2
    if use_sample and input_path is not None:
        print(USAGE, file=sys.stderr)
        return 2
    if not use_sample and input_path is None:
        use_sample = True
    try:
        payloads = SAMPLE_FIXTURES if use_sample else load_payloads(input_path)
        rows = convert_payloads(payloads)
    except (OSError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    text = render(rows, fmt)
    try:
        if output_path:
            with open(output_path, "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
        else:
            sys.stdout.write(text)
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
