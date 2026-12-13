#!/usr/bin/env python3
"""Self-test for kda_dsa_pr_scan.py. Run alone, no args, no network."""
import json
import os
import subprocess
import sys
import tempfile

import kda_dsa_pr_scan as tool

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "kda_dsa_pr_scan.py")
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")
checks = []


def check(name, got, want):
    checks.append((name, got, want))


SAMPLE = [
    {"number": 12, "title": "Add KDA kernel", "body": "base", "state": "open",
     "files": ["src/kda.py"]},
    {"number": 3, "title": "Fix README typo", "body": "docs", "state": "open",
     "files": ["README.md"]},
    {"number": 7, "title": "Wire draft attention", "body": "", "state": "closed",
     "merged": True, "files": [{"path": "core/draft_attention.py"}]},
    {"number": 9, "title": "DSA scoring tweak", "body": "DeepSeek Sparse Attention scoring",
     "state": "open", "draft": True, "files": ["dsa/score.py", "util.py"]},
]
EXPECTED_MD = (
    "| PR | draft-attention | merge state | files |\n"
    "| --- | --- | --- | --- |\n"
    "| #3 Fix README typo | no | open | README.md |\n"
    "| #7 Wire draft attention | yes | merged | core/draft_attention.py |\n"
    "| #9 DSA scoring tweak | yes | open-draft | dsa/score.py; util.py |\n"
    "| #12 Add KDA kernel | yes | open | src/kda.py |\n"
)
rows = tool.scan(SAMPLE)
check("sorted by number", [r["number"] for r in rows], [3, 7, 9, 12])
check("touch flags", [r["touches_draft_attention"] for r in rows], [False, True, True, True])
check("merge states", [r["merge_state"] for r in rows], ["open", "merged", "open-draft", "open"])
check("exact markdown", tool.render_markdown(rows), EXPECTED_MD)
check("only_touching", [r["number"] for r in tool.scan(SAMPLE, only_touching=True)], [7, 9, 12])
check("wrapper dict shape", [r["number"] for r in tool.scan({"prs": SAMPLE})], [3, 7, 9, 12])
check("wrapper pullRequests", len(tool.scan({"pullRequests": SAMPLE})), 4)
check("empty list", tool.scan([]), [])
check("empty markdown header", tool.render_markdown([]),
      "| PR | draft-attention | merge state | files |\n| --- | --- | --- | --- |\n")
# keyword edges
def hits(pr):
    return tool.keyword_hits(tool.normalize_pr(pr))
check("kda word hit", "kda" in hits({"title": "KDA support"}), True)
check("no substring false positive for kda in word", hits({"title": "akdaordinary"}), [])
check("dsa in file only", "dsa" in hits({"title": "x", "files": ["a/dsa.py"]}), True)
check("draft attention in body", tool.touches_draft_attention(tool.normalize_pr({"body": "uses Draft Attention here"})), True)
check("draft alone no hit", hits({"title": "draft PR cleanup", "body": "draft"}), [])
check("case-insensitive", "kda" in hits({"title": "kDa Kernel"}), True)
check("pipe escaped in markdown", "\\|" in tool.render_markdown(tool.scan([{"number": 1, "title": "a|b", "files": ["x|y.py"]}])), True)
check("string number parsed", tool.scan([{"number": "#5", "title": "t"}])[0]["number"], 5)
check("missing number sorts last", [r["number"] for r in tool.scan([{"title": "no num"}, {"number": 2, "title": "n2"}])], [2, None])
check("merged_at state", tool.scan([{"number": 1, "merged_at": "2026-01-01"}])[0]["merge_state"], "merged")
check("closed-not-merged state", tool.scan([{"number": 1, "state": "closed"}])[0]["merge_state"], "closed")
check("dict file filename key", tool.scan([{"number": 1, "files": [{"filename": "kda.py"}]}])[0]["files"], ["kda.py"])
payload = json.loads(tool.render_json(rows))
check("json count", payload["count"], 4)
check("json keys", sorted(payload["prs"][0].keys()), ["files", "hits", "merge_state", "number", "title", "touches_draft_attention"])
check("json deterministic", tool.render_json(rows), tool.render_json(tool.scan(list(reversed(SAMPLE)))))
try:
    tool.scan({"nope": []})
    bad_raised = False
except ValueError:
    bad_raised = True
check("wrapper without list raises", bad_raised, True)

with tempfile.TemporaryDirectory() as tmp:
    inp = os.path.join(tmp, "prs.json")
    with open(inp, "w", encoding="utf-8") as fh:
        json.dump(SAMPLE, fh)
    p = subprocess.run([sys.executable, TOOL, "--input", inp], capture_output=True, text=True, env=ENV)
    check("cli markdown exit 0", p.returncode, 0)
    check("cli markdown exact", p.stdout, EXPECTED_MD)
    out = os.path.join(tmp, "out.md")
    p = subprocess.run([sys.executable, TOOL, "--input=" + inp, "--only-touching", "--output=" + out], capture_output=True, text=True, env=ENV)
    check("cli only-touching exit 0", p.returncode, 0)
    with open(out, encoding="utf-8") as fh:
        text = fh.read()
    check("cli only-touching excludes #3", "#3" in text, False)
    check("cli only-touching has #12", "#12" in text, True)
    p = subprocess.run([sys.executable, TOOL, "--input", inp, "--format", "json"], capture_output=True, text=True, env=ENV)
    check("cli json exit 0", p.returncode, 0)
    check("cli json count", json.loads(p.stdout)["count"], 4)
    p = subprocess.run([sys.executable, TOOL, "--input", inp, "--format=md"], capture_output=True, text=True, env=ENV)
    check("cli md alias exit 0 + markdown", (p.returncode, p.stdout == EXPECTED_MD), (0, True))
    bad = os.path.join(tmp, "bad.json")
    with open(bad, "w", encoding="utf-8") as fh:
        fh.write("{not json")
    for args, label in [
        ([], "missing input"),
        (["--input"], "missing input value"),
        (["--input=", ], "empty input value"),
        (["--format", "yaml", "--input", inp], "bad format"),
        (["--nope"], "unknown flag"),
        (["positional"], "positional"),
        (["--input", os.path.join(tmp, "missing.json")], "missing file"),
        (["--input", bad], "malformed json"),
        (["--input", inp, "--output=", ], "empty output value"),
    ]:
        p = subprocess.run([sys.executable, TOOL] + args, capture_output=True, text=True, env=ENV)
        check("cli %s exit 2" % label, p.returncode, 2)
failures = [(n, g, w) for n, g, w in checks if g != w]
for name, got, want in failures:
    print("FAIL: %s: got %r want %r" % (name, got, want))
if failures:
    print("self-test: %d of %d checks failed" % (len(failures), len(checks)))
    sys.exit(1)
print("self-test: all checks passed (%d checks)" % len(checks))
sys.exit(0)
