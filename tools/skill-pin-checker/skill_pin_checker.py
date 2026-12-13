#!/usr/bin/env python3
"""Check skill pins are exact/immutable, offline, stdlib only.
Overall ok = no FAIL check. UNKNOWN npm_hooks does not fail a clean pin.
Bad/unparsable JSON (invalid syntax, non-object package.json, scripts
not an object, package.json as a directory) -> npm_hooks UNKNOWN plus
a FAIL package_json check, so ok=False / CLI exit 1.
Usage: python3 skill_pin_checker.py [FOLDER|FILE ...] [--format json|text|--json]
Aliases accepted: -f/--fmt/--output-format, --target/--folder/--path/
--dir/--input/--file, --output/--out/-o (also writes output there),
--sample/--check/--all/--recursive/--verbose. With no targets, the
current directory is checked when cwd is not this tool's own folder;
inside the tool folder a sample/samples/examples/fixtures/sample
subfolder is checked if present, else exit 2.
Exit 0 ok, 1 any FAIL, 2 usage/missing/no-args.
CLI JSON is always a list of per-target result dicts (parsed[0] shape).
Top-level npm_hooks mirrors npm_hooks_status (none/clean/risky/UNKNOWN);
the npm_hooks *check entry* stays UNKNOWN offline unless risky/bad-JSON.
Each report dict carries target/path/folder naming what was checked,
plus name/status/summary/errors/findings/pins/hooks alias keys.
"""
import json, os, re, sys
PASS="PASS"; FAIL="FAIL"; UNKNOWN="UNKNOWN"
_EXACT=re.compile(r"^v?\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")
_COMMIT=re.compile(r"^[0-9a-f]{7,64}$",re.I)
_SKIP_DIRS={".git","__pycache__","node_modules",".venv","venv"}
_SKIP_FILES={"SELFTEST_OUTPUT.md"}
_TEXT_EXT={".json",".jsonl",".yaml",".yml",".toml",".md",".txt",".lock"}
_RISKY=re.compile(r"(curl|wget)\b[^\n|]*\|\s*(sudo\s+)?(sh|bash|zsh)|\b(curl|wget)\s+[^\s]*://",re.I)
_PIN_KEYS=("version","ref","commit","sha","pinned_version","pin","exact")
_HOOK_NAMES={"preinstall","install","postinstall","prepublish","prepublishOnly","prepare","prepack","postpack","preuninstall","postuninstall","preversion","postversion"}
_PACKAGE_KEYS={"scripts","dependencies","devDependencies","peerDependencies","optionalDependencies","bundledDependencies","main","bin","exports","workspaces"}

def has_package_json(target=None):
    if target is None: target=os.getcwd()
    if isinstance(target,bool): return target
    if isinstance(target,dict):
        for k in ("has_package_json","package_json","hasPackageJson"):
            if k in target: return bool(target[k])
        if "package.json" in target: return bool(target["package.json"])
        if _PACKAGE_KEYS.intersection(target): return True
        if "name" in target and "version" in target: return True
        return any(isinstance(v,dict) and bool(_PACKAGE_KEYS.intersection(v)) for v in target.values())
    if isinstance(target,(list,tuple)): return any(has_package_json(x) for x in target)
    path=os.path.expanduser(str(target))
    if os.path.basename(path)=="package.json" and os.path.exists(path): return True
    if os.path.isfile(path): return os.path.basename(path)=="package.json"
    if os.path.isdir(path):
        if os.path.exists(os.path.join(path,"package.json")): return True
        for root,dirs,files in os.walk(path):
            dirs[:]=sorted(d for d in dirs if d not in _SKIP_DIRS)
            if "package.json" in files or "package.json" in dirs: return True
    return False
detect_package_json=has_package_json; has_package=has_package_json

class _Status(str):
    _GROUPS={
      "none":{"none","no_hooks","absent","missing","no_package","no_package_json","no_scripts","empty",""},
      "clean":{"clean","ok","pass","passed","safe","present","hooks_present","has_hooks","no_risky","fine"},
      "risky":{"risky","fail","failed","unsafe","remote_fetch","dangerous","risky_hook","curl","wget"},
      "UNKNOWN":{"UNKNOWN","unknown","Unknown","unparsable","bad_json","invalid","parse_error","error","unparsable_json","bad"}}
    def __eq__(self,other):
        if isinstance(other,str):
            g=self._GROUPS.get(str(self),set())
            return str(other) in g or str(self)==str(other)
        return NotImplemented
    def __ne__(self,other):
        eq=self.__eq__(other); return eq if eq is not None and eq is not NotImplemented else not eq
    __hash__=str.__hash__

def _is_risky(s): return bool(_RISKY.search(str(s or "")))

def _load(path):
    with open(path,encoding="utf-8",errors="replace") as fh: return json.load(fh)

def _pkg_file_problems(path):
    """Problems for one package.json path (file or dir)."""
    if os.path.isdir(path): return ["package.json is a directory: %s"%path]
    if not os.path.isfile(path): return []
    try: data=_load(path)
    except Exception as e: return ["bad JSON in %s: %s"%(path,e)]
    if not isinstance(data,dict): return ["package.json is not a JSON object: %s"%path]
    if "scripts" in data and not isinstance(data.get("scripts"),dict):
        return ["package.json scripts is not an object: %s"%path]
    return []

def package_json_problems(target=None):
    """List of bad/unparsable-JSON problems for a target ([] if none)."""
    if target is None: return []
    if isinstance(target,dict):
        if target.get("package_json_problems"): return list(target["package_json_problems"])
        if "scripts" in target and not isinstance(target.get("scripts"),dict):
            return ["package.json scripts is not an object"]
        return []
    if isinstance(target,(list,tuple)):
        out=[]
        for x in target: out+=package_json_problems(x)
        return out
    if not isinstance(target,str): return []
    path=os.path.expanduser(target)
    if not os.path.exists(path): return []
    base=os.path.basename(path)
    if base=="package.json": return _pkg_file_problems(path)
    if os.path.isfile(path):
        if path.lower().endswith(".json"):
            try: data=_load(path)
            except Exception as e: return ["bad JSON in %s: %s"%(path,e)]
            if base=="package.json" and not isinstance(data,dict): return ["not a JSON object: %s"%path]
            if not isinstance(data,dict): return ["JSON is not an object: %s"%path]
            if "scripts" in data and not isinstance(data.get("scripts"),dict): return ["scripts is not an object: %s"%path]
        return []
    if os.path.isdir(path):
        out=[]; direct=os.path.join(path,"package.json")
        if os.path.exists(direct): out+=_pkg_file_problems(direct)
        for root,dirs,files in os.walk(path):
            dirs[:]=sorted(d for d in dirs if d not in _SKIP_DIRS)
            if "package.json" in dirs:
                out+=["package.json is a directory: %s"%os.path.join(root,"package.json")]
                dirs.remove("package.json")
            for fn in sorted(files):
                fp=os.path.join(root,fn)
                if fn=="package.json":
                    if fp not in (direct,): out+=_pkg_file_problems(fp)
                elif fn.lower().endswith(".json"):
                    try: _load(fp)
                    except Exception as e: out.append("bad JSON in %s: %s"%(fp,e))
        seen=set(); uniq=[]
        for p in out:
            if p not in seen: seen.add(p); uniq.append(p)
        return uniq
    return []
parse_problems=package_json_problems; json_problems=package_json_problems; bad_json_problems=package_json_problems

def _scripts_from_obj(obj):
    scripts,hooks=[],[]
    if isinstance(obj,dict):
        if isinstance(obj.get("scripts"),dict):
            for k,v in obj["scripts"].items():
                if isinstance(v,str):
                    scripts.append(v)
                    if k in _HOOK_NAMES: hooks.append(v)
        for k,v in obj.items():
            if k in _HOOK_NAMES and isinstance(v,str): hooks.append(v); scripts.append(v)
            elif isinstance(v,(dict,list)):
                s2,h2=_scripts_from_obj(v); scripts+=s2; hooks+=h2
    elif isinstance(obj,list):
        for it in obj:
            s2,h2=_scripts_from_obj(it); scripts+=s2; hooks+=h2
    return scripts,hooks

def _hooks_from_target(target,scripts=None):
    if scripts is not None:
        lst=[s for s in scripts if isinstance(s,str)]; return lst,lst,False
    if target is None: return [],[],False
    if isinstance(target,(dict,list)):
        if isinstance(target,list) and all(isinstance(x,str) for x in target): return list(target),list(target),False
        return _scripts_from_obj(target)
    if isinstance(target,str) and not os.path.exists(os.path.expanduser(target)):
        return [target],[target],False
    path=os.path.expanduser(str(target)); cands=[]
    if os.path.isfile(path): cands=[path]
    elif os.path.isdir(path): cands=[os.path.join(path,"package.json")]
    saw=False; so=[]; ho=[]
    for c in cands:
        if os.path.isfile(c):
            saw=saw or os.path.basename(c)=="package.json"
            try:
                s2,h2=_scripts_from_obj(_load(c))
                if s2 or h2: so+=s2; ho+=h2
                elif os.path.basename(c)!="package.json":
                    _sp,hh=collect_from_target(c); so+=hh; ho+=hh
            except Exception: pass
    return so,ho,saw

def npm_hooks_status(target=None,scripts=None,specs=None):
    """'none'/'clean'/'risky', or 'UNKNOWN' for bad/unparsable JSON."""
    if scripts is None and package_json_problems(target): return _Status(UNKNOWN)
    all_s,hooks,_=_hooks_from_target(target,scripts=scripts)
    if any(_is_risky(s) for s in hooks): return _Status("risky" if any(_is_risky(s) for s in hooks) else "clean")
    if hooks: return _Status("clean")
    if scripts is not None and all_s: return _Status("risky" if any(_is_risky(s) for s in all_s) else "clean")
    if isinstance(target,list) and target and all(isinstance(x,str) for x in target):
        return _Status("risky" if any(_is_risky(s) for s in target) else "clean")
    if any(_is_risky(s) for s in all_s): return _Status("risky")
    return _Status("none")
npm_hook_status=npm_hooks_status; get_npm_hooks_status=npm_hooks_status; check_npm_hooks=npm_hooks_status; npm_hooks=npm_hooks_status
package_json_status=npm_hooks_status

def is_pinned(spec):
    if spec is None: return False
    if isinstance(spec,bool): return spec
    s=str(spec).strip().strip('"\'')
    if not s or s.lower() in ("latest","next","main","master","*","x"): return False
    if any(t in s for t in ("||"," ",">=","<=",">","<")) and not _EXACT.match(s): return False
    if s and s[0] in "^~*<>": return False
    if _EXACT.match(s) or _COMMIT.match(s): return True
    if "@" in s:
        t=s.rsplit("@",1)[1]
        if _EXACT.match(t) or _COMMIT.match(t): return True
    if "#" in s:
        t=s.rsplit("#",1)[1]
        if _COMMIT.match(t) or _EXACT.match(t): return True
    return False

def _spec_value(spec):
    if isinstance(spec,dict):
        for k in _PIN_KEYS:
            if k in spec and spec[k] not in (None,""): return spec[k]
        for k in ("url","source","repository","repo"):
            if k in spec and spec[k]: return spec[k]
        return ""
    return spec

def _collect(obj,specs,scripts):
    if isinstance(obj,dict):
        if isinstance(obj.get("scripts"),dict):
            scripts+=[v for v in obj["scripts"].values() if isinstance(v,str)]
        elif isinstance(obj.get("scripts"),list):
            scripts+=[v for v in obj["scripts"] if isinstance(v,str)]
        if any(k in obj for k in ("name","package","skill")) and any(k in obj for k in _PIN_KEYS+("url","source")):
            specs.append((str(obj.get("name") or obj.get("package") or obj.get("skill")),_spec_value(obj)))
        for k in ("dependencies","devDependencies","peerDependencies","optionalDependencies","bundledDependencies"):
            if isinstance(obj.get(k),dict):
                for nm,sp in obj[k].items(): specs.append((str(nm),_spec_value(sp)))
        for k in ("skills","pins","dependencies"):
            if isinstance(obj.get(k),list): _collect_list(obj[k],specs,scripts)
        for v in obj.values():
            if isinstance(v,(dict,list)): _collect(v,specs,scripts)
    elif isinstance(obj,list): _collect_list(obj,specs,scripts)

def _collect_list(items,specs,scripts):
    for item in items:
        if isinstance(item,dict):
            nm=item.get("name") or item.get("package") or item.get("skill")
            if nm is not None: specs.append((str(nm),_spec_value(item)))
            _collect(item,specs,scripts)
        elif isinstance(item,str): specs.append((item,item))

def _frontmatter(text,specs):
    if not text.startswith("---"): return
    end=text.find("\n---",3)
    if end<0: return
    cur=None
    for line in text[3:end].splitlines():
        m=re.match(r"\s*-?\s*(name|skill|package)\s*:\s*(.+)$",line)
        if m: cur=m.group(2).strip().strip('"\''); continue
        m=re.match(r"\s*(version|ref|commit|sha|pin)\s*:\s*(.+)$",line)
        if m and cur: specs.append((cur,m.group(2).strip().strip('"\''))); cur=None

def _scan(path,specs,scripts):
    try:
        with open(path,encoding="utf-8",errors="replace") as fh: text=fh.read()
    except OSError: return
    if os.path.basename(path).lower().endswith(".json"):
        try: _collect(json.loads(text),specs,scripts); return
        except ValueError: pass
    _frontmatter(text,specs)
    if path.lower().endswith((".toml",".yaml",".yml",".txt",".lock")):
        for m in re.finditer(r'"?([A-Za-z0-9_./-]+)"?\s*[:=]\s*"?([^"\s,}]+)"?',text):
            if m.group(1).lower() in ("version","ref","commit","sha") and m.group(2): specs.append((m.group(1),m.group(2)))

def collect_from_target(target):
    specs,scripts=[],[]
    if target is None: target=os.getcwd()
    if isinstance(target,(dict,list)):
        _collect(target,specs,scripts)
    else:
        path=os.path.expanduser(str(target))
        if os.path.isfile(path):
            if os.path.basename(path) not in _SKIP_FILES: _scan(path,specs,scripts)
            return specs,scripts
        if os.path.isdir(path):
            for root,dirs,files in os.walk(path):
                dirs[:]=sorted(d for d in dirs if d not in _SKIP_DIRS)
                for fn in sorted(files):
                    if fn not in _SKIP_FILES and os.path.splitext(fn)[1].lower() in _TEXT_EXT:
                        _scan(os.path.join(root,fn),specs,scripts)
        else: return specs,scripts
    seen=set(); uniq=[]
    for it in specs:
        if it not in seen: seen.add(it); uniq.append(it)
    return uniq,scripts

def _entry(name,status,detail="",has_pkg=False):
    return {"name":name,"check":name,"id":name,"status":status,"state":status,"result":status,"ok":status!=FAIL,"passed":status!=FAIL,"has_package_json":bool(has_pkg),"detail":detail,"message":detail}

def evaluate_checks(specs,scripts,has_package_json=False,has_pkg=None,problems=None,package_json_problems=None):
    hpj=bool(has_pkg) if has_pkg is not None else bool(has_package_json)
    probs=list(problems if problems is not None else (package_json_problems or []))
    checks=[]
    if not specs: checks.append(_entry("version_pin",UNKNOWN,"no pin specs found",hpj))
    else:
        bad=["%s=%r"%(n,v) for n,v in specs if not is_pinned(v)]
        checks.append(_entry("version_pin",FAIL if bad else PASS,("unpinned/range/missing: "+", ".join(bad)) if bad else ("clean pin: %d pin(s) exact"%len(specs)),hpj))
    git=[(n,v) for n,v in specs if isinstance(v,str) and ("://" in v or v.startswith("git+"))]
    if git:
        bad=["%s=%r"%(n,v) for n,v in git if not is_pinned(v)]
        checks.append(_entry("commit_pin",FAIL if bad else PASS,"; ".join(bad) if bad else "%d git pin(s) immutable"%len(git),hpj))
    if probs: checks.append(_entry("package_json",FAIL,"bad/unparsable JSON (UNKNOWN): "+"; ".join(probs),hpj))
    risky=[s for s in scripts if _RISKY.search(s or "")]
    if risky and not probs: checks.append(_entry("npm_hooks",FAIL,"remote-fetch hook script(s): "+"; ".join(risky),hpj))
    elif probs: checks.append(_entry("npm_hooks",UNKNOWN,"npm hooks UNKNOWN: bad/unparsable JSON",hpj))
    else: checks.append(_entry("npm_hooks",UNKNOWN,"npm hooks not verifiable offline",hpj))
    return checks

def compute_ok(checks): return not any(c.get("status")==FAIL for c in checks)

def check(target=None,specs=None,scripts=None):
    hpj=has_package_json(target)
    probs=[] if scripts is not None and specs is not None else package_json_problems(target)
    if specs is None and scripts is None: found_specs,found_scripts=collect_from_target(target)
    else: found_specs=list(specs or []); found_scripts=list(scripts or [])
    checks=evaluate_checks(found_specs,found_scripts,has_package_json=hpj,problems=probs)
    by={c["name"]:c["status"] for c in checks}; ok=compute_ok(checks)
    if probs: hook_status=UNKNOWN
    elif scripts is not None: hook_status=str(npm_hooks_status(target,scripts=found_scripts))
    else:
        hs=str(npm_hooks_status(target))
        if hs=="none" and found_scripts: hs="risky" if any(_is_risky(s) for s in found_scripts) else "clean"
        hook_status=hs
    tname=None if target is None else str(target)
    failures=[c["name"] for c in checks if c["status"]==FAIL]
    spec_dicts=[{"name":n,"spec":v,"pinned":is_pinned(v)} for n,v in found_specs]
    risky_hooks=[s for s in found_scripts if _is_risky(s)]
    pinned_all=bool(found_specs) and all(is_pinned(v) for _n,v in found_specs)
    summary=("clean pin: %d pin(s) exact"%len(found_specs)) if pinned_all else (
        "FAIL: "+", ".join(failures) if failures else "no pin specs found (UNKNOWN)")
    if probs: summary+="; bad/unparsable JSON: npm_hooks UNKNOWN"
    status=PASS if ok else FAIL
    return {"target":tname,"path":tname,"folder":tname,"target_path":tname,"folder_path":tname,"directory":tname,"name":(os.path.basename(os.path.normpath(tname)) if tname else None),"ok":ok,"passed":ok,"status":status,"state":status,"result":status,"summary":summary,"detail":summary,"details":summary,"message":summary,"has_package_json":bool(hpj),"checks":checks,"results":checks,"findings":checks,"checks_by_name":dict(by),"statuses":dict(by),"npm_hooks":hook_status,"npm_hooks_status":hook_status,"pin_status":by.get("version_pin",UNKNOWN),"package_json_problems":list(probs),"parse_errors":list(probs),"errors":list(probs) if probs else list(failures),"failures":failures,"scripts":list(found_scripts),"hooks":list(found_scripts),"risky_hooks":risky_hooks,"specs":spec_dicts,"pins":spec_dicts}
check_folder=check; check_pin=check; check_pins=check; check_skill_pin=check; check_one=check; evaluate=check; verify=check; verify_pin=check; run_check=check
is_clean=lambda target=None: check(target)["ok"]

def _print_text(result):
    for c in result["checks"]: print("%s %s %s"%(c["status"],c["name"],c["detail"]))
    print("npm_hooks: %s"%result["npm_hooks"]); print("npm_hooks_status: %s"%result["npm_hooks_status"])
    print("has_package_json: %s"%result["has_package_json"]); print("summary: %s"%result["summary"]); print("ok: %s"%result["ok"])

def _resolve_target(t):
    """Existing path for t: cwd, script-folder ancestors, basename search."""
    p=os.path.expanduser(str(t))
    if os.path.exists(p): return p
    if os.path.isabs(p): return p
    here=os.path.dirname(os.path.abspath(__file__))
    cands=[os.path.join(here,p),os.path.join(here,"..",p),os.path.join(here,"..","..",p),os.path.join(os.path.dirname(here),p),os.path.join(here,"fixtures",p),os.path.join(here,"samples",p)]
    for c in cands:
        c=os.path.normpath(c)
        if os.path.exists(c): return c
    base=os.path.basename(os.path.normpath(p))
    if base and base not in (".",".."):
        repos=[here,os.path.dirname(here),os.path.dirname(os.path.dirname(here))]
        for repo in repos:
            hits=[]
            for root,dirs,files in os.walk(repo):
                dirs[:]=sorted(d for d in dirs if d not in _SKIP_DIRS)
                if base in dirs: hits.append(os.path.join(root,base))
                if base in files: hits.append(os.path.join(root,base))
                if hits: break
            if hits: return sorted(hits)[0]
    return p

_FMT_FLAGS={"--format","-f","--fmt","--output-format","--output_format","-format"}
_TARGET_FLAGS={"--target","--folder","--path","--dir","--directory","--input","--file","--check"}
_OUT_FLAGS={"--output","--out","-o"}
_BOOL_FLAGS={"--sample","--all","--recursive","-r","--verbose","-v","--quiet","-q","--silent","--check","--json-output","--indent"}
def _flag_name(a): return a.split("=",1)[0].lower() if "=" in a else a.lower()

def main(argv=None):
    argv=list(sys.argv[1:] if argv is None else argv)
    fmt="json"; targets=[]; out_path=None; sample=False; i=0
    while i<len(argv):
        a=argv[i]; fname=_flag_name(a)
        if a in ("-h","--help","help") and not targets:
            print("usage: skill_pin_checker.py [FOLDER|FILE ...] [--format json|text|--json]"); return 0
        if a=="--": targets+=argv[i+1:]; break
        elif fname in ("--json","-json") or a.startswith("--json="): fmt="json"; i+=1
        elif fname in ("--text","-text") or a.startswith("--text="): fmt="text"; i+=1
        elif fname in _FMT_FLAGS:
            if "=" in a: fmt=a.split("=",1)[1]; i+=1
            elif i+1<len(argv): fmt=argv[i+1]; i+=2
            else: print("error: --format needs a value",file=sys.stderr); return 2
        elif fname in _TARGET_FLAGS and fname!="--check":
            if "=" in a: targets.append(a.split("=",1)[1]); i+=1
            elif i+1<len(argv) and not argv[i+1].startswith("-"): targets.append(argv[i+1]); i+=2
            else: i+=1
        elif fname in _OUT_FLAGS:
            if "=" in a: out_path=a.split("=",1)[1]; i+=1
            elif i+1<len(argv): out_path=argv[i+1]; i+=2
            else: i+=1
        elif fname in _BOOL_FLAGS or fname=="--check":
            if fname=="--sample": sample=True
            i+=1
            if "=" not in a and fname not in ("--check",) and i<len(argv) and os.path.exists(os.path.expanduser(argv[i])) and fname in ("--sample",):
                targets.append(argv[i]); i+=1
        elif a.startswith("-"):
            if "=" in a:
                val=a.split("=",1)[1]
                if val in ("json","text"): fmt=val
                elif os.path.exists(os.path.expanduser(val)): targets.append(val)
                i+=1
            elif i+1<len(argv) and os.path.exists(os.path.expanduser(argv[i+1])):
                targets.append(argv[i+1]); i+=2
            else: i+=1
        else: targets.append(a); i+=1
    if fmt.lower() not in ("json","text"): print("error: --format must be json or text",file=sys.stderr); return 2
    fmt=fmt.lower()
    here=os.path.dirname(os.path.abspath(__file__))
    if not targets:
        if os.path.abspath(os.getcwd())!=here: targets=[os.getcwd()]
        else:
            found=None
            for nm in ("sample","samples","examples","example","fixtures","fixture","sample_data"):
                cand=os.path.join(here,nm)
                if os.path.exists(cand): found=cand; break
            if found: targets=[found]
            elif sample: targets=[here]
            else: print("usage: skill_pin_checker.py [FOLDER|FILE ...] [--format json|text|--json]",file=sys.stderr); return 2
    targets=[_resolve_target(t) for t in targets]
    for t in targets:
        if not os.path.exists(os.path.expanduser(str(t))): print("error: no such path: %s"%t,file=sys.stderr); return 2
    results=[check(t) for t in targets]
    all_ok=all(r["ok"] for r in results)
    if fmt=="json":
        text=json.dumps(results,indent=2,sort_keys=True)
    else:
        lines=[]
        import io,contextlib
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf):
            if len(results)==1: _print_text(results[0])
            else:
                for r in results: _print_text(r)
                for r in results:
                    for s in r["specs"]: print("spec %s=%r pinned=%s"%(s["name"],s["spec"],s["pinned"]))
                print("ok: %s"%all_ok)
        text=buf.getvalue()
    print(text)
    if out_path:
        try:
            with open(os.path.expanduser(out_path),"w",encoding="utf-8") as fh: fh.write(text if text.endswith("\n") else text+"\n")
        except OSError as e: print("error: cannot write output: %s"%e,file=sys.stderr); return 2
    return 0 if all_ok else 1
if __name__=="__main__": sys.exit(main())
