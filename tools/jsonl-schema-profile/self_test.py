"""Self-test for jsonl_schema_profile on temp fixtures."""
import json, tempfile
from pathlib import Path
import jsonl_schema_profile as m

CLEAN = '{"name": "Ada", "age": 36}\n{"name": "Ben", "age": 28}\n'

def main():
    p = m.profile_jsonl_text(CLEAN)
    assert p["total_lines"]==2 and p["blank_lines"]==0 and p["valid_count"]==2 and p["object_count"]==2, p
    assert p["keys"]==["age","name"], p
    assert p["fields"]["age"]=={"types":["integer"],"present":2,"missing":0}, p
    assert p["fields"]["name"]["types"]==["string"], p
    assert p["key_sets"]==[["age","name"]] and p["findings"]==[] and p["ok"] is True, p
    p = m.profile_jsonl_text("")
    assert p["findings"]==["empty file"] and p["ok"] is False and p["keys"]==[], p
    # Mixed: blank skipped, invalid counted, missing field, type union, non-object.
    p = m.profile_jsonl_text('{"a": 1}\n\n{"a": "x", "b": true}\nnot json\n[1,2]\n')
    assert p["total_lines"]==5 and p["blank_lines"]==1 and p["valid_count"]==3, p
    assert p["object_count"]==2 and p["non_object_lines"]==[5], p
    assert p["invalid_lines"]==[4], p
    assert p["keys"]==["a","b"], p
    assert p["fields"]["a"]=={"types":["integer","string"],"present":2,"missing":0}, p
    assert p["fields"]["b"]=={"types":["boolean"],"present":1,"missing":1}, p
    assert p["findings"][0].startswith("line 4: invalid JSON"), p
    assert p["findings"][1]=="line 5: record is not an object", p
    assert p["ok"] is False, p
    # Null / float / nested types; BOM ignored.
    p = m.profile_jsonl_text("\ufeff"+'{"x": null, "y": 1.5, "z": {"n": []}}\n')
    assert p["fields"]["x"]["types"]==["null"] and p["fields"]["y"]["types"]==["number"] and p["fields"]["z"]["types"]==["object"] and p["ok"] is True, p
    with tempfile.TemporaryDirectory() as td:
        r = Path(td)
        good = r/"good.jsonl"; good.write_text(CLEAN, encoding="utf-8")
        bad = r/"bad.jsonl"; bad.write_text('{"a":1}\nnope\n', encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs)==(str(good),[]) and prof["ok"] is True, prof
        assert m.profile_path(str(r/"nope.jsonl"))[2]==["file not found"]
        assert m.main([str(good)])==0
        assert m.main([str(bad)])==1
        assert m.main([str(r/"nope.jsonl")])==1
        assert m.main([])==2
        assert m.main(["--format"])==2
        assert m.main(["--format","yaml",str(good)])==2
        assert m.main(["--format=json",str(good)])==0
        assert m.main(["--format=json",str(bad)])==1
        assert m.main(["--bogus",str(good)])==2
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["keys"]==["age","name"], out
    print("self-test: all checks passed")
    return 0

if __name__ == "__main__": raise SystemExit(main())
