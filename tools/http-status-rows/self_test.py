#!/usr/bin/env python3
"""Self-tests for http_status_rows.py. No network. Exits 0 only if all pass."""
import csv, io, json, os, subprocess, sys, tempfile
from http import HTTPStatus
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import http_status_rows as m  # noqa: E402
CHECKS = []
def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond))); print("%s: %s%s" % ("PASS" if cond else "FAIL", name, (" -- "+str(detail)) if detail and not cond else "")); return bool(cond)
def cli(*args): return subprocess.run([sys.executable, os.path.join(HERE, "http_status_rows.py")]+list(args), capture_output=True, text=True, timeout=30)
def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh: fh.write(text)
def tampered(rows, code, **changes):
    out=[]
    for r in rows:
        r=dict(r)
        if r["code"]==code: r.update(changes)
        out.append(r)
    return out
def independent_summary(rows):
    classes={k:0 for k in m.CLASSES}
    for r in rows:
        if r["klass"] in classes: classes[r["klass"]]+=1
    codes=[r["code"] for r in rows]
    return classes, len(rows), len(set(codes)), (min(codes) if codes else None), (max(codes) if codes else None)
def main():
    rows=m.get_rows(); expected=list(HTTPStatus)
    check("row count equals HTTPStatus member count", len(rows)==len(expected), (len(rows),len(expected)))
    check("non-empty", len(rows)>0)
    codes=[r["code"] for r in rows]
    check("codes unique", len(set(codes))==len(codes), codes)
    check("names unique", len(set(r["name"] for r in rows))==len(rows))
    check("codes match member values set", set(codes)==set(int(x.value) for x in expected))
    check("names match member names set", set(r["name"] for r in rows)==set(x.name for x in expected))
    keys=[(r["code"],r["name"]) for r in rows]; check("sorted by (code, name)", keys==sorted(keys), keys[:5])
    check("regeneration identical", m.get_rows()==rows)
    check("csv deterministic", m.rows_to_csv()==m.rows_to_csv(rows))
    check("jsonl deterministic", m.rows_to_jsonl()==m.rows_to_jsonl(rows))
    for code,want in [(100,"1xx"),(200,"2xx"),(301,"3xx"),(404,"4xx"),(500,"5xx"),(599,"5xx")]:
        check("klass_for(%d)==%s"%(code,want), m.klass_for(code)==want, m.klass_for(code))
    check("every row klass matches klass_for", all(r["klass"]==m.klass_for(r["code"]) for r in rows))
    check("every klass in 1xx-5xx", all(r["klass"] in set(m.CLASSES) for r in rows))
    check("every code 100-599", all(100<=r["code"]<=599 for r in rows))
    check("every row fields", all(set(r)==set(m.FIELDNAMES) and r["name"] and r["phrase"] for r in rows))
    by_code={r["code"]:r for r in rows}
    check("200 OK/2xx", 200 in by_code and by_code[200]["name"]=="OK" and by_code[200]["klass"]=="2xx", by_code.get(200))
    check("404 NOT_FOUND/4xx", 404 in by_code and by_code[404]["name"]=="NOT_FOUND" and by_code[404]["klass"]=="4xx", by_code.get(404))
    check("404 phrase Not Found", 404 in by_code and "Not Found" in by_code[404]["phrase"], by_code.get(404))
    csv_text=m.rows_to_csv(rows); parsed=list(csv.DictReader(io.StringIO(csv_text)))
    check("csv header", csv_text.splitlines()[0]=="code,name,phrase,klass")
    check("csv round-trip", parsed==[{k:str(r[k]) for k in m.FIELDNAMES} for r in rows] and len(parsed)==len(rows))
    jsonl_text=m.rows_to_jsonl(rows); jrows=[json.loads(ln) for ln in jsonl_text.splitlines() if ln.strip()]
    check("jsonl round-trip", jrows==rows and all(list(j.keys())==m.FIELDNAMES for j in jrows) and jsonl_text.endswith("\n"))
    with tempfile.TemporaryDirectory() as tmp:
        proc=cli("--out-dir",tmp); check("cli --out-dir exit 0", proc.returncode==0, proc.stderr)
        csv_path=os.path.join(tmp,"http_status.csv"); jsonl_path=os.path.join(tmp,"http_status.jsonl")
        check("cli wrote both files", os.path.isfile(csv_path) and os.path.isfile(jsonl_path))
        if os.path.isfile(csv_path):
            with open(csv_path,encoding="utf-8") as fh: check("cli csv matches", fh.read()==csv_text)
        if os.path.isfile(jsonl_path):
            with open(jsonl_path,encoding="utf-8") as fh: check("cli jsonl matches", fh.read()==jsonl_text)
        check("cli stdout csv default", cli().stdout==csv_text)
        check("cli stdout jsonl", cli("--format","jsonl").stdout==jsonl_text)
        # validate unit + CLI
        rep_ok=m.validate_rows(rows); check("validate_rows live ok", rep_ok["ok"])
        rep_t=m.validate_rows(tampered(rows,404,phrase="Definitely Not Found-ish"))
        check("validate tampered phrase", not rep_t["ok"] and any(x["code"]==404 and x["field"]=="phrase" for x in rep_t["mismatched"]), rep_t["mismatched"])
        rep_k=m.validate_rows(tampered(rows,200,klass="9xx"))
        check("validate tampered klass", not rep_k["ok"] and any(x["code"]==200 and x["field"]=="klass" for x in rep_k["mismatched"]))
        target=404 if 404 in by_code else rows[0]["code"]
        rep_m=m.validate_rows([r for r in rows if r["code"]!=target]); check("validate missing", not rep_m["ok"] and rep_m["missing"]==[target], rep_m)
        rep_x=m.validate_rows(rows+[{"code":999,"name":"BOGUS","phrase":"Bogus","klass":"9xx"}]); check("validate extra", not rep_x["ok"] and rep_x["extra"]==[999])
        rep_d=m.validate_rows(rows+[dict(by_code[200])]); check("validate duplicate", not rep_d["ok"] and rep_d["duplicates"]==[200])
        check("format_report lines", "OK" in m.format_report(rep_ok) and ("missing: code %d"%target) in m.format_report(rep_m) and "extra: code 999" in m.format_report(rep_x))
        ok_csv=os.path.join(tmp,"ok.csv"); ok_jsonl=os.path.join(tmp,"ok.jsonl"); write(ok_csv,csv_text); write(ok_jsonl,jsonl_text)
        check("cli validate ok csv", cli("validate",ok_csv).returncode==0)
        check("cli validate ok jsonl", cli("validate",ok_jsonl).returncode==0)
        check("cli --validate ok", cli("--validate",ok_csv).returncode==0)
        txt=os.path.join(tmp,"rows.txt"); write(txt,jsonl_text); check("cli validate sniffs jsonl", cli("validate",txt).returncode==0)
        bad_csv=os.path.join(tmp,"tampered.csv"); write(bad_csv,m.rows_to_csv(tampered(rows,404,phrase="Totally Wrong")))
        p=cli("validate",bad_csv); check("cli validate tampered csv exit1", p.returncode==1 and "mismatched: code 404 field phrase" in p.stdout, (p.returncode,p.stdout[:200]))
        bad_j=os.path.join(tmp,"tampered.jsonl"); write(bad_j,m.rows_to_jsonl(tampered(rows,200,name="OKAY")))
        check("cli validate tampered jsonl exit1", cli("validate",bad_j).returncode==1)
        miss=os.path.join(tmp,"missing.csv"); write(miss,m.rows_to_csv([r for r in rows if r["code"]!=target]))
        p=cli("validate",miss); check("cli validate missing exit1", p.returncode==1 and ("missing: code %d"%target) in p.stdout)
        extra=os.path.join(tmp,"extra.jsonl"); write(extra,m.rows_to_jsonl(rows+[{"code":999,"name":"BOGUS","phrase":"Bogus","klass":"9xx"}]))
        check("cli validate extra exit1", cli("validate",extra).returncode==1)
        check("cli validate missing file exit2", cli("validate",os.path.join(tmp,"nope.csv")).returncode==2)
        junk=os.path.join(tmp,"junk.jsonl"); write(junk,jsonl_text.splitlines()[0]+"\n{not json\n")
        p=cli("validate",junk); check("cli validate junk non-zero", p.returncode==1 and "invalid JSON" in p.stdout, (p.returncode,p.stdout[:200]))
        # --- summary unit level ---
        exp_cls,exp_tot,exp_codes,exp_lo,exp_hi=independent_summary(rows)
        live=m.summarize_live()
        check("summary live classes", live["classes"]==exp_cls, (live["classes"],exp_cls))
        check("summary live totals/range", live["total_rows"]==exp_tot and live["total_codes"]==exp_codes and live["code_min"]==exp_lo and live["code_max"]==exp_hi and live["code_range"]=={"min":exp_lo,"max":exp_hi} and live["other"]==0, live)
        check("summary class key order", list(live["classes"])==m.CLASSES)
        check("summary classes sum to total", sum(live["classes"].values())+live["other"]==live["total_rows"])
        check("summary_rows empty", m.summarize_rows([])=={"source":"live","format":"live","total_rows":0,"total_codes":0,"code_min":None,"code_max":None,"code_range":{"min":None,"max":None},"classes":{k:0 for k in m.CLASSES},"other":0})
        fs=m.format_summary(live)
        check("format_summary text", ("total_rows=%d"%exp_tot) in fs and ("code_range=%s-%s"%(exp_lo,exp_hi)) in fs and all(("%s: %d"%(k,exp_cls[k])) in fs for k in m.CLASSES) and "other: 0" in fs, fs)
        # --- summary CLI: live ---
        p=cli("summary"); check("cli summary live text", p.returncode==0 and p.stdout==fs, (p.returncode,p.stdout[:200],p.stderr[:200]))
        p=cli("summary","--format","json"); obj=None
        try: obj=json.loads(p.stdout)
        except ValueError: pass
        check("cli summary live json", p.returncode==0 and obj==live, (p.returncode,p.stdout[:200],p.stderr[:200]))
        check("cli --summary live", cli("--summary").stdout==fs)
        # --- summary CLI: fixture files ok (parity with live) ---
        for label,path in [("csv",ok_csv),("jsonl",ok_jsonl)]:
            s,used,errs=m.summarize_file(path)
            check("summarize_file ok %s"%label, not errs and used==label and s["classes"]==exp_cls and s["total_rows"]==exp_tot and s["total_codes"]==exp_codes and s["code_min"]==exp_lo and s["code_max"]==exp_hi, s)
            p=cli("summary",path,"--format","json"); o=json.loads(p.stdout) if p.returncode==0 else None
            check("cli summary %s json parity"%label, p.returncode==0 and o and o["classes"]==exp_cls and o["total_rows"]==exp_tot and o["code_range"]=={"min":exp_lo,"max":exp_hi} and o["source"]==path and o["format"]==label, (p.returncode,p.stdout[:200],p.stderr[:200]))
            p=cli("summary",path); check("cli summary %s text"%label, p.returncode==0 and ("summary %s:"%path) in p.stdout and ("2xx: %d"%exp_cls["2xx"]) in p.stdout, (p.returncode,p.stdout[:200]))
        check("cli --summary file", cli("--summary",ok_csv).returncode==0)
        # sniffing / input-format override for summary
        p=cli("summary",txt,"--input-format","jsonl","--format","json"); check("cli summary input-format override", p.returncode==0 and json.loads(p.stdout)["format"]=="jsonl", (p.returncode,p.stderr[:200]))
        # --- summary: tampered / missing handled via validate parity ---
        # Tampered klass: summary reflects rows as written; validate flags it.
        tk=os.path.join(tmp,"tampered-klass.csv"); write(tk,m.rows_to_csv(tampered(rows,200,klass="4xx")))
        s,used,errs=m.summarize_file(tk)
        check("summary tampered klass moves count", s["classes"]["4xx"]==exp_cls["4xx"]+1 and s["classes"]["2xx"]==exp_cls["2xx"]-1, s)
        p=cli("validate",tk); check("validate parity tampered klass exit1", p.returncode==1 and "mismatched: code 200 field klass" in p.stdout, (p.returncode,p.stdout[:200]))
        p=cli("summary",tk,"--format","json"); check("cli summary tampered exits0 json", p.returncode==0 and json.loads(p.stdout)["classes"]["4xx"]==exp_cls["4xx"]+1, (p.returncode,p.stderr[:200]))
        # Missing row: summary totals drop by one / range may shrink; validate flags missing.
        s,used,errs=m.summarize_file(miss)
        check("summary missing-row totals", s["total_rows"]==exp_tot-1 and s["total_codes"]==exp_codes-1, s)
        p=cli("validate",miss); check("validate parity missing exit1", p.returncode==1 and ("missing: code %d"%target) in p.stdout)
        # Extra bogus row: counted under other / code range extends; validate flags extra.
        s,used,errs=m.summarize_file(extra)
        check("summary extra row other/range", s["total_rows"]==exp_tot+1 and s["other"]==1 and s["code_max"]==999, s)
        check("validate parity extra exit1", cli("validate",extra).returncode==1)
        # --- summary: unreadable / unparseable -> non-zero ---
        for label,args in [("missing file",["summary",os.path.join(tmp,"nope.csv")]),("missing json",["summary",os.path.join(tmp,"nope.csv"),"--format","json"]),("junk",["summary",junk]),("junk json",["summary",junk,"--format","json"])]:
            p=cli(*args); check("cli summary %s exit2"%label, p.returncode==2 and p.stdout=="" and "ERROR" in p.stderr, (args,p.returncode,p.stdout[:120],p.stderr[:200]))
    failed=[n for n,ok in CHECKS if not ok]
    if failed: print("self-test: %d of %d checks failed: %s"%(len(failed),len(CHECKS),", ".join(failed))); return 1
    print("self-test: all checks passed (%d checks)"%len(CHECKS)); return 0
if __name__=="__main__": sys.exit(main())
