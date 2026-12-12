"""Self-test for hf_space_stage_dataset. No network, temp files only."""
import contextlib
import csv
import io
import json
import os
import tempfile

import hf_space_stage_dataset as m


def run_cli(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = m.main(args)
    return code, out.getvalue(), err.getvalue()


def parse_csv(text):
    reader = csv.DictReader(io.StringIO(text))
    assert reader.fieldnames == m.COLUMNS, reader.fieldnames
    return list(reader)


def main():
    rows = m.convert_payloads(m.SAMPLE_FIXTURES)
    # Row count: one row per embedded fixture.
    assert len(rows) == 7, rows
    assert len(rows) == len(m.SAMPLE_FIXTURES)
    by_id = {r["space_id"]: r for r in rows}
    # Classifications and restart flags per known fixture.
    assert by_id["alice/running-top"] == {
        "space_id": "alice/running-top", "stage": "RUNNING",
        "classification": "healthy", "restart_recommended": False,
        "source_shape": "top_level_stage"}, by_id["alice/running-top"]
    assert by_id["bob/error-top"]["classification"] == "restart_needed"
    assert by_id["bob/error-top"]["restart_recommended"] is True
    assert by_id["bob/error-top"]["stage"] == "RUNTIME_ERROR"
    # Nested runtime.stage, lowercase sleeping normalizes to SLEEPING.
    carol = by_id["carol/sleeping-nested"]
    assert carol["stage"] == "SLEEPING" and carol["source_shape"] == "runtime_stage", carol
    assert carol["classification"] == "restart_needed" and carol["restart_recommended"] is True
    # Unknown stage: kept, not healthy, never restart-recommended.
    dave = by_id["dave/unknown-top"]
    assert dave["stage"] == "WEIRD_NEW_STAGE" and dave["classification"] == "unknown", dave
    assert dave["restart_recommended"] is False and dave["source_shape"] == "top_level_stage"
    # Missing stage: empty stage, unknown, missing_stage shape.
    erin = by_id["erin/missing"]
    assert erin["stage"] == "" and erin["classification"] == "unknown", erin
    assert erin["source_shape"] == "missing_stage" and erin["restart_recommended"] is False
    assert by_id["frank/paused-nested"]["classification"] == "restart_needed"
    assert by_id["frank/paused-nested"]["source_shape"] == "runtime_stage"
    assert by_id["grace/building-top"]["classification"] == "healthy"
    assert by_id["grace/building-top"]["stage"] == "BUILDING"
    # Aggregate counts must match the per-fixture expectations above.
    counts = {}
    for r in rows:
        counts[r["classification"]] = counts.get(r["classification"], 0) + 1
    assert counts == {"healthy": 2, "restart_needed": 3, "unknown": 2}, counts
    assert sum(1 for r in rows if r["restart_recommended"]) == 3
    # Deterministic ordering: sorted regardless of input order.
    ids = [r["space_id"] for r in rows]
    assert ids == sorted(ids), ids
    shuffled = list(reversed(m.SAMPLE_FIXTURES))
    assert m.convert_payloads(shuffled) == rows
    assert m.render_csv(m.convert_payloads(shuffled)) == m.render_csv(rows)
    # CSV rendering: header, row count, true/false spelling.
    csv_text = m.render_csv(rows)
    assert csv_text.startswith("space_id,stage,classification,restart_recommended,source_shape\n")
    parsed = parse_csv(csv_text)
    assert len(parsed) == 7, parsed
    assert parsed[1]["space_id"] == "bob/error-top"
    assert parsed[1]["restart_recommended"] == "true"
    assert parsed[0]["restart_recommended"] == "false"
    erin_csv = [r for r in parsed if r["space_id"] == "erin/missing"][0]
    assert erin_csv["stage"] == "" and erin_csv["source_shape"] == "missing_stage"
    # JSONL rendering: one JSON object per line, bool restart flag, column order.
    jsonl_text = m.render_jsonl(rows)
    lines = jsonl_text.strip().splitlines()
    assert len(lines) == 7, lines
    objs = [json.loads(x) for x in lines]
    assert objs == rows, objs
    assert list(objs[0].keys()) == m.COLUMNS, list(objs[0].keys())
    assert isinstance(objs[1]["restart_recommended"], bool)
    # CLI: default (sample) CSV to stdout, exit 0.
    code, out, _ = run_cli([])
    assert code == 0 and len(parse_csv(out)) == 7, (code, out)
    code, out2, _ = run_cli(["--format", "jsonl", "--sample"])
    assert code == 0 and [json.loads(x) for x in out2.strip().splitlines()] == rows
    code, out3, _ = run_cli(["--format=json", "--sample"])
    assert code == 2, (code, out3)
    # CLI deterministic: two runs byte-identical.
    _, a, _ = run_cli(["--sample"])
    _, b, _ = run_cli(["--sample"])
    assert a == b
    # CLI with --input (JSON list) and --output file.
    with tempfile.TemporaryDirectory() as tmp:
        inp = os.path.join(tmp, "in.json")
        outp = os.path.join(tmp, "out.csv")
        with open(inp, "w", encoding="utf-8") as fh:
            json.dump([{"space": "zoe/last", "stage": "sleeping"},
                       {"space_id": "amy/first", "runtime": {"stage": "RUNNING"}}], fh)
        code, out, _ = run_cli(["--input", inp, "--output", outp])
        assert code == 0 and out == "", (code, out)
        with open(outp, encoding="utf-8") as fh:
            file_rows = parse_csv(fh.read())
        assert [r["space_id"] for r in file_rows] == ["amy/first", "zoe/last"], file_rows
        assert file_rows[1]["classification"] == "restart_needed"
        # JSONL input file.
        inp2 = os.path.join(tmp, "in.jsonl")
        with open(inp2, "w", encoding="utf-8") as fh:
            fh.write('{"space_id":"amy/first","stage":"RUNNING"}\n')
            fh.write('{"space_id":"zoe/last"}\n')
        code, out, _ = run_cli(["--input=" + inp2, "--format=jsonl"])
        assert code == 0, (code, out)
        objs2 = [json.loads(x) for x in out.strip().splitlines()]
        assert objs2[1]["stage"] == "" and objs2[1]["source_shape"] == "missing_stage", objs2
        # Usage / error exit codes.
        for bad_args in (["--bogus"], ["--format"], ["--format", "yaml"],
                         ["--sample", "--input", inp], ["--input"],
                         ["positional"], ["--input", os.path.join(tmp, "nope.json")]):
            code, _, _ = run_cli(bad_args)
            assert code == 2, (bad_args, code)
        bad = os.path.join(tmp, "bad.jsonl")
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write("{not json}\n")
        code, _, _ = run_cli(["--input", bad])
        assert code == 2, code
        nospace = os.path.join(tmp, "nospace.json")
        with open(nospace, "w", encoding="utf-8") as fh:
            json.dump([{"stage": "RUNNING"}], fh)
        code, _, _ = run_cli(["--input", nospace])
        assert code == 2, code
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
