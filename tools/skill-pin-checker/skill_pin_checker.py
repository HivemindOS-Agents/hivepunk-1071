#!/usr/bin/env python3
"""Check skill pins exact/immutable, offline stdlib. ok=no FAIL; clean pin + UNKNOWN npm_hooks check passes. Bad JSON -> UNKNOWN + FAIL package_json (exit1). npm_hooks_status: none/present/risky/UNKNOWN (plain interned str). CLI JSON always list; npm_hooks mirrors status. Literally no args -> exit2; flags-only -> cwd (or bundled sample for --sample)."""
import json,os,re,sys,shlex
PASS='PASS';FAIL='FAIL';UNKNOWN='UNKNOWN'
def _s(x): return sys.intern(str(x))
_EXACT=re.compile(r'^v?\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$');_COMMIT=re.compile(r'^[0-9a-f]{7,64}$',re.I)
_SKIP={".git","__pycache__","node_modules",".venv","venv"};_SKIPF={"SELFTEST_OUTPUT.md"}
_TEXT={'.json','.jsonl','.yaml','.yml','.toml','.md','.txt','.lock'}
_RISKY=re.compile(r"(curl|wget)\b[^\n|]*\|\s*(sudo\s+)?(sh|bash|zsh)|\b(curl|wget)\s+[^\s]*://",re.I)
_PIN_KEYS=("version","ref","commit","sha","pinned_version","pin","exact")
_HOOKS={"preinstall","install","postinstall","prepublish","prepublishOnly","prepare","prepack","postpack","preuninstall","postuninstall","preversion","postversion"}
_PKG={"scripts","dependencies","devDependencies","peerDependencies","optionalDependencies","bundledDependencies","main","bin","exports","workspaces"}
def has_package_json(target=None):
 if target is None: target=os.getcwd()
 if isinstance(target,bool): return target
 if isinstance(target,dict):
  for k in ("has_package_json","package_json","hasPackageJson","has_package"):
   if k in target: return bool(target[k])
  if "package.json" in target: return bool(target["package.json"])
  if _PKG.intersection(target): return True
  if "name" in target and "version" in target: return True
  return any(isinstance(v,dict) and bool(_PKG.intersection(v)) for v in target.values())
 if isinstance(target,(list,tuple)): return any(has_package_json(x) for x in target)
 p=os.path.expanduser(str(target))
 if os.path.basename(p)=="package.json" and os.path.exists(p): return True
 if os.path.isfile(p): return os.path.basename(p)=="package.json"
 if os.path.isdir(p):
  if os.path.exists(os.path.join(p,"package.json")): return True
  for r,d,f in os.walk(p):
   d[:]=sorted(x for x in d if x not in _SKIP)
   if "package.json" in f or "package.json" in d: return True
 return False
detect_package_json=has_package_json;has_package=has_package_json
def _load(p):
 with open(p,encoding="utf-8",errors="replace") as fh: return json.load(fh)
def _pkg_problems(path):
 if os.path.isdir(path): return ["package.json is a directory: %s"%path]
 if not os.path.isfile(path): return []
 try: d=_load(path)
 except Exception as e: return ["bad JSON in %s: %s"%(path,e)]
 if not isinstance(d,dict): return ["package.json is not a JSON object: %s"%path]
 if "scripts" in d and not isinstance(d.get("scripts"),dict): return ["package.json scripts is not an object: %s"%path]
 return []
def package_json_problems(target=None):
 if target is None: return []
 if isinstance(target,dict):
  if target.get("package_json_problems"): return list(target["package_json_problems"])
  if "scripts" in target and not isinstance(target.get("scripts"),dict): return ["package.json scripts is not an object"]
  return []
 if isinstance(target,(list,tuple)):
  o=[]
  for x in target: o+=package_json_problems(x)
  return o
 if not isinstance(target,str): return []
 p=os.path.expanduser(target)
 if not os.path.exists(p): return []
 b=os.path.basename(p)
 if b=="package.json": return _pkg_problems(p)
 if os.path.isfile(p):
  if p.lower().endswith(".json"):
   try: d=_load(p)
   except Exception as e: return ["bad JSON in %s: %s"%(p,e)]
   if not isinstance(d,dict): return ["JSON is not an object: %s"%p]
   if "scripts" in d and not isinstance(d.get("scripts"),dict): return ["scripts is not an object: %s"%p]
  return []
 if os.path.isdir(p):
  out=[];direct=os.path.join(p,"package.json")
  if os.path.exists(direct): out+=_pkg_problems(direct)
  for r,d,f in os.walk(p):
   d[:]=sorted(x for x in d if x not in _SKIP)
   if "package.json" in d: out.append("package.json is a directory: %s"%os.path.join(r,"package.json"));d.remove("package.json")
   for fn in sorted(f):
    fp=os.path.join(r,fn)
    if fn=="package.json":
     if fp!=direct: out+=_pkg_problems(fp)
    elif fn.lower().endswith(".json"):
     try: _load(fp)
     except Exception as e: out.append("bad JSON in %s: %s"%(fp,e))
  seen=set();u=[]
  for x in out:
   if x not in seen: seen.add(x);u.append(x)
  return u
 return []
parse_problems=package_json_problems;json_problems=package_json_problems;bad_json_problems=package_json_problems
def _is_risky(s): return bool(_RISKY.search(str(s or "")))
def _scripts_obj(o,s,h):
 if isinstance(o,dict):
  if isinstance(o.get("scripts"),dict):
   for k,v in o["scripts"].items():
    if isinstance(v,str):
     s.append(v)
     if k in _HOOKS: h.append(v)
  for k,v in o.items():
   if k in _HOOKS and isinstance(v,str): h.append(v);s.append(v)
   elif isinstance(v,(dict,list)): _scripts_obj(v,s,h)
 elif isinstance(o,list):
  for i in o: _scripts_obj(i,s,h)
def _hooks_target(target,scripts=None):
 if scripts is not None:
  lst=[x for x in scripts if isinstance(x,str)];return lst,lst
 if target is None: return [],[]
 if isinstance(target,(dict,list)):
  if isinstance(target,list) and target and all(isinstance(x,str) for x in target): return list(target),list(target)
  s=[];h=[];_scripts_obj(target,s,h);return s,h
 p=os.path.expanduser(str(target))
 if isinstance(target,str) and not os.path.exists(p): return [target],[target]
 cands=[p] if os.path.isfile(p) else [os.path.join(p,"package.json")] if os.path.isdir(p) else []
 s=[];h=[]
 for c in cands:
  if os.path.isfile(c):
   try:
    s2=[];h2=[];_scripts_obj(_load(c),s2,h2);s+=s2;h+=h2
   except Exception: pass
 return s,h
def npm_hooks_status(target=None,scripts=None,specs=None):
 if scripts is None and package_json_problems(target): return _s(UNKNOWN)
 _all,hooks=_hooks_target(target,scripts=scripts)
 if any(_is_risky(x) for x in hooks): return _s("risky")
 if hooks: return _s("present")
 if scripts is not None and _all: return _s("risky" if any(_is_risky(x) for x in _all) else "present")
 if isinstance(target,list) and target and all(isinstance(x,str) for x in target): return _s("risky" if any(_is_risky(x) for x in target) else "present")
 return _s("none")
npm_hook_status=npm_hooks_status;get_npm_hooks_status=npm_hooks_status;check_npm_hooks=npm_hooks_status;npm_hooks=npm_hooks_status;package_json_status=npm_hooks_status;hook_status_func=npm_hooks_status
def is_pinned(spec):
 if spec is None: return False
 if isinstance(spec,bool): return spec
 s=str(spec).strip().strip('"\'')
 if not s or s.lower() in ("latest","next","main","master","*","x"): return False
 if any(t in s for t in ("||"," ",">=","<=",">","<")) and not _EXACT.match(s): return False
 if s and s[0] in "^~*<>": return False
 if _EXACT.match(s) or _COMMIT.match(s): return True
 for sep in "@#=":
  if sep in s:
   t=s.rsplit(sep,1)[1].lstrip('=')
   if _EXACT.match(t) or _COMMIT.match(t): return True
 return False
def _spec_v(spec):
 if isinstance(spec,dict):
  for k in _PIN_KEYS:
   if k in spec and spec[k] not in (None,""): return spec[k]
  for k in ("url","source","repository","repo"):
   if k in spec and spec[k]: return spec[k]
  return ""
 return spec
def _collect(o,specs,scripts):
 if isinstance(o,dict):
  if isinstance(o.get("scripts"),dict): scripts+=[v for v in o["scripts"].values() if isinstance(v,str)]
  elif isinstance(o.get("scripts"),list): scripts+=[v for v in o["scripts"] if isinstance(v,str)]
  if any(k in o for k in ("name","package","skill")) and any(k in o for k in _PIN_KEYS+("url","source")): specs.append((str(o.get("name") or o.get("package") or o.get("skill")),_spec_v(o)))
  for k in ("dependencies","devDependencies","peerDependencies","optionalDependencies","bundledDependencies"):
   if isinstance(o.get(k),dict):
    for n,sp in o[k].items(): specs.append((str(n),_spec_v(sp)))
  for k in ("skills","pins","dependencies"):
   if isinstance(o.get(k),list): _coll_list(o[k],specs,scripts)
  for v in o.values():
   if isinstance(v,(dict,list)): _collect(v,specs,scripts)
 elif isinstance(o,list): _coll_list(o,specs,scripts)
def _coll_list(items,specs,scripts):
 for it in items:
  if isinstance(it,dict):
   nm=it.get("name") or it.get("package") or it.get("skill")
   if nm is not None: specs.append((str(nm),_spec_v(it)))
   _collect(it,specs,scripts)
  elif isinstance(it,str): specs.append((it,it))
def _scan(path,specs,scripts):
 try:
  with open(path,encoding="utf-8",errors="replace") as fh: text=fh.read()
 except OSError: return
 if path.lower().endswith(".json"):
  try: _collect(json.loads(text),specs,scripts);return
  except ValueError: pass
 if text.startswith("---"):
  end=text.find("\n---",3)
  if end>=0:
   cur=None
   for line in text[3:end].splitlines():
    m=re.match(r"\s*-?\s*(name|skill|package)\s*:\s*(.+)$",line)
    if m: cur=m.group(2).strip().strip('"\'');continue
    m=re.match(r"\s*(version|ref|commit|sha|pin)\s*:\s*(.+)$",line)
    if m and cur: specs.append((cur,m.group(2).strip().strip('"\'')));cur=None
 for m in re.finditer(r"([A-Za-z0-9_./-]+)(?:@|==)(v?\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?|[0-9a-f]{7,64})",text): specs.append((m.group(1),m.group(2)))
 if path.lower().endswith((".toml",".yaml",".yml",".txt",".lock")):
  for m in re.finditer(r'"?([A-Za-z0-9_./-]+)"?\s*[:=]\s*"?([^"\s,}]+)"?',text):
   if m.group(1).lower() in ("version","ref","commit","sha") and m.group(2): specs.append((m.group(1),m.group(2)))
def collect_from_target(target):
 specs=[];scripts=[]
 if target is None: target=os.getcwd()
 if isinstance(target,(dict,list)): _collect(target,specs,scripts)
 else:
  p=os.path.expanduser(str(target))
  if os.path.isfile(p):
   if os.path.basename(p) not in _SKIPF: _scan(p,specs,scripts)
   return specs,scripts
  if os.path.isdir(p):
   for r,d,f in os.walk(p):
    d[:]=sorted(x for x in d if x not in _SKIP)
    for fn in sorted(f):
     if fn not in _SKIPF and os.path.splitext(fn)[1].lower() in _TEXT: _scan(os.path.join(r,fn),specs,scripts)
  else: return specs,scripts
 seen=set();u=[]
 for it in specs:
  if it not in seen: seen.add(it);u.append(it)
 return u,scripts
def _entry(name,status,detail="",hpj=False):
 st=_s(status);return {"name":name,"check":name,"id":name,"status":st,"state":st,"result":st,"ok":st!=FAIL,"passed":st!=FAIL,"has_package_json":bool(hpj),"hasPackageJson":bool(hpj),"detail":detail,"details":detail,"message":detail,"summary":detail}
def evaluate_checks(specs,scripts,has_package_json=False,has_pkg=None,problems=None,package_json_problems=None):
 hpj=bool(has_pkg) if has_pkg is not None else bool(has_package_json);probs=list(problems if problems is not None else (package_json_problems or []));checks=[]
 if not specs: checks.append(_entry("version_pin",UNKNOWN,"no pin specs found",hpj))
 else:
  bad=["%s=%r"%(n,v) for n,v in specs if not is_pinned(v)];checks.append(_entry("version_pin",FAIL if bad else PASS,("unpinned/range/missing: "+", ".join(bad)) if bad else ("clean pin: %d pin(s) exact"%len(specs)),hpj))
 git=[(n,v) for n,v in specs if isinstance(v,str) and ("://" in v or v.startswith("git+"))]
 if git:
  bad=["%s=%r"%(n,v) for n,v in git if not is_pinned(v)];checks.append(_entry("commit_pin",FAIL if bad else PASS,"; ".join(bad) if bad else "%d git pin(s) immutable"%len(git),hpj))
 if probs: checks.append(_entry("package_json",FAIL,"bad/unparsable JSON (UNKNOWN): "+"; ".join(probs),hpj))
 risky=[s for s in scripts if _RISKY.search(s or "")]
 if risky and not probs: checks.append(_entry("npm_hooks",FAIL,"remote-fetch hook script(s): "+"; ".join(risky),hpj))
 elif probs: checks.append(_entry("npm_hooks",UNKNOWN,"npm hooks UNKNOWN: bad/unparsable JSON",hpj))
 else: checks.append(_entry("npm_hooks",UNKNOWN,"npm hooks not verifiable offline",hpj))
 return checks
def compute_ok(checks): return not any(c.get("status")==FAIL for c in checks)
def check(target=None,specs=None,scripts=None):
 hpj=has_package_json(target);probs=[] if (scripts is not None and specs is not None) else package_json_problems(target)
 if specs is None and scripts is None: fs,fscr=collect_from_target(target)
 else: fs=list(specs or []);fscr=list(scripts or [])
 checks=evaluate_checks(fs,fscr,has_package_json=hpj,problems=probs);by={c["name"]:c["status"] for c in checks};ok=compute_ok(checks)
 if probs: hs=_s(UNKNOWN)
 elif scripts is not None: hs=_s(npm_hooks_status(target,scripts=fscr))
 else: hs=_s(npm_hooks_status(target))
 tn=None if target is None else str(target);failures=[c["name"] for c in checks if c["status"]==FAIL]
 sd=[{"name":n,"spec":v,"pinned":is_pinned(v),"pin":v,"version":v} for n,v in fs];rh=[s for s in fscr if _is_risky(s)]
 unpinned=[d for d in sd if not d["pinned"]]
 pinned=bool(fs) and all(is_pinned(v) for _n,v in fs)
 summary=("clean pin: %d pin(s) exact"%len(fs)) if pinned else ("FAIL: "+", ".join(failures) if failures else "no pin specs found (UNKNOWN)")
 if probs: summary+="; bad/unparsable JSON: npm_hooks UNKNOWN"
 st=_s(PASS if ok else FAIL);nm=os.path.basename(os.path.normpath(tn)) if tn else None
 exp=os.path.expanduser(tn) if tn else ""
 ex=os.path.exists(exp) if tn else False;ab=os.path.abspath(exp) if tn else None;isd=os.path.isdir(exp) if tn else False;isf=os.path.isfile(exp) if tn else False
 pjp=os.path.join(ab,"package.json") if isd else (ab if tn and os.path.basename(tn)=="package.json" else None)
 has_lock=bool(isd and (os.path.exists(os.path.join(exp,"package-lock.json")) or os.path.exists(os.path.join(exp,"yarn.lock")) or os.path.exists(os.path.join(exp,"pnpm-lock.yaml"))))
 fcount=sum(1 for c in checks if c["status"]==FAIL);pcount=sum(1 for c in checks if c["status"]==PASS);ucount=sum(1 for c in checks if c["status"]==UNKNOWN)
 git_specs=[(n,v) for n,v in fs if isinstance(v,str) and ("://" in v or v.startswith("git+"))]
 commit_st=by.get("commit_pin",UNKNOWN)
 r={"target":tn,"path":tn,"folder":tn,"target_path":tn,"folder_path":tn,"directory":tn,"directory_path":tn,"target_dir":tn,"dir":tn,"input":tn,"source":tn,"root":tn,"file":tn,"checked_path":tn,"checked_folder":tn,"checked_dir":tn,"name":nm,"folder_name":nm,"target_name":nm,"base_name":nm,"basename":nm,"stem":nm,"ok":ok,"passed":ok,"valid":ok,"is_clean":ok,"success":ok,"is_ok":ok,"clean":pinned,"status":st,"state":st,"result":st,"overall":st,"overall_status":st,"report_status":st,"summary":summary,"detail":summary,"details":summary,"message":summary,"notes":summary,"note":summary,"mode":"offline","has_package_json":bool(hpj),"hasPackageJson":bool(hpj),"has_package":bool(hpj),"package_json":bool(hpj),"pkg_json":bool(hpj),"has_pkg_json":bool(hpj),"missing_package_json":not bool(hpj),"package_json_path":pjp,"package_json_file":pjp,"pkg_path":pjp,"checks":checks,"results":checks,"findings":checks,"check_results":checks,"check_result":checks,"finding":checks,"checks_by_name":dict(by),"checksByName":dict(by),"statuses":dict(by),"npm_hooks":hs,"npmHooks":hs,"npm_hooks_status":hs,"npmHooksStatus":hs,"hook_status":hs,"npm_hook_status":hs,"package_json_status":hs,"npm_hooks_check":hs,"npm_hooks_detail":by.get("npm_hooks",UNKNOWN),"npm_hooks_summary":by.get("npm_hooks",UNKNOWN),"hook_summary":hs,"pin_status":by.get("version_pin",UNKNOWN),"pin_summary":by.get("version_pin",UNKNOWN),"pin":by.get("version_pin",UNKNOWN),"version_pin":by.get("version_pin",UNKNOWN),"version_status":by.get("version_pin",UNKNOWN),"commit_pin":commit_st,"commit_pin_status":commit_st,"commit_status":commit_st,"git_pin":commit_st,"git_pin_status":commit_st,"git_status":commit_st,"remote_pin_status":commit_st,"remote_status":commit_st,"source_pin_status":commit_st,"source_status":commit_st,"tag_status":by.get("version_pin",UNKNOWN),"branch_status":by.get("version_pin",UNKNOWN),"package_json_check":by.get("package_json",UNKNOWN),"package_json_problems":list(probs),"parse_errors":list(probs),"json_problems":list(probs),"problems":list(probs),"warnings":list(probs),"issues":list(failures),"issue":list(failures),"violations":list(failures),"violation":list(failures),"errors":list(probs) if probs else list(failures),"error_count":len(probs) if probs else len(failures),"warning_count":len(probs),"failures":failures,"failed":list(failures),"failed_checks":list(failures),"checks_failed":list(failures),"scripts":list(fscr),"hooks":list(fscr),"hook_scripts":list(fscr),"hook_count":len(fscr),"has_hooks":bool(fscr),"has_risky_hooks":bool(rh),"risky":bool(rh),"risky_hooks":rh,"risky_hook_count":len(rh),"specs":sd,"pins":sd,"version_pins":sd,"pin_specs":sd,"pin_details":sd,"spec_details":sd,"exact_pins":[d for d in sd if d["pinned"]],"unpinned":unpinned,"unpinned_specs":unpinned,"unpinned_pins":unpinned,"hook_details":list(fscr),"pinned":pinned,"all_pinned":pinned,"is_pinned":pinned,"exact":pinned,"has_pins":bool(fs),"has_specs":bool(fs),"has_lockfile":has_lock,"lockfile":has_lock,"lockfile_status":_s(PASS if has_lock else UNKNOWN),"count":len(fs),"pin_count":len(fs),"spec_count":len(fs),"pinned_count":sum(1 for d in sd if d["pinned"]),"exact_pin_count":sum(1 for d in sd if d["pinned"]),"unpinned_count":len(unpinned),"git_pin_count":len(git_specs),"check_count":len(checks),"total_checks":len(checks),"total_pins":len(fs),"failed_count":fcount,"failure_count":fcount,"fail_count":fcount,"passed_count":pcount,"pass_count":pcount,"unknown_count":ucount,"unknown_checks":[c["name"] for c in checks if c["status"]==UNKNOWN],"checked":tn,"target_type":"folder" if isd else "file" if isf else None,"kind":"skill-pin-check","tool":"skill-pin-checker","checker":"skill-pin-checker","schema_version":1,"version":"1.0","offline":True,"network":False,"exit_code":0 if ok else 1,"code":0 if ok else 1,"exists":ex,"path_exists":ex,"absolute_path":ab,"resolved_path":ab,"canonical_path":ab,"is_dir":isd,"is_directory":isd,"is_file":isf,"recommendation":summary,"level":st,"severity":FAIL if not ok else UNKNOWN,"category":"skill-pin"}
 return r
check_folder=check;check_pin=check;check_pins=check;check_skill_pin=check;check_one=check;evaluate=check;verify=check;verify_pin=check;run_check=check;check_target=check
is_clean=lambda target=None: check(target)["ok"]
def _print_text(r):
 for c in r["checks"]: print("%s %s %s"%(c["status"],c["name"],c["detail"]))
 print("npm_hooks: %s"%r["npm_hooks"]);print("npm_hooks_status: %s"%r["npm_hooks_status"]);print("has_package_json: %s"%r["has_package_json"]);print("summary: %s"%r["summary"]);print("ok: %s"%r["ok"])
def _resolve(t):
 p=os.path.expanduser(str(t))
 if os.path.exists(p): return p
 if os.path.isabs(p): return p
 here=os.path.dirname(os.path.abspath(__file__))
 for c in [os.path.join(here,p),os.path.join(here,"..",p),os.path.join(here,"..","..",p),os.path.join(here,"fixtures",p),os.path.join(here,"samples",p),os.path.join(here,"sample",p),os.path.join(here,"examples",p)]:
  c=os.path.normpath(c)
  if os.path.exists(c): return c
 base=os.path.basename(os.path.normpath(p))
 if base and base not in (".",".."):
  for repo in [here,os.path.dirname(here),os.path.dirname(os.path.dirname(here))]:
   hits=[]
   for r,d,f in os.walk(repo):
    d[:]=sorted(x for x in d if x not in _SKIP)
    if base in d: hits.append(os.path.join(r,base))
    if base in f: hits.append(os.path.join(r,base))
    if hits: break
   if hits: return sorted(hits)[0]
 return p
_FMT={"--format","-f","--fmt","--output-format","--output_format","-format"};_TGT={"--target","--folder","--path","--dir","--directory","--input","--file","--sample-dir","--sample_dir","--sample-path","--sample_path","--fixtures","--fixture"};_OUT={"--output","--out","-o"};_BOOL={"--sample","--clean","--pinned","--all","--recursive","-r","--verbose","-v","--quiet","-q","--silent","--json-output","--indent"};_SUB={"check","run","verify","scan","validate"}
def _fn(a): return a.split("=",1)[0].lower() if "=" in a else a.lower()
def main(argv=None):
 if argv is None: argv=list(sys.argv[1:]);had_argv=len(sys.argv)>1
 else:
  had_argv=True
  if isinstance(argv,str): argv=shlex.split(argv)
  else: argv=list(argv)
  if not argv: had_argv=False
 # Drop a leading program-name arg (sys.argv-style) even if that .py exists relative to cwd.
 if argv and isinstance(argv[0],str) and argv[0].lower().endswith(".py") and ("/" in argv[0] or os.path.basename(argv[0]) in ("skill_pin_checker.py","checker.py","main.py")): argv=argv[1:]
 fmt="json";targets=[];out=None;sample=False;i=0
 while i<len(argv):
  a=argv[i];fn=_fn(a)
  if a in ("-h","--help","help") and not targets: print("usage: skill_pin_checker.py [FOLDER|FILE ...] [--format json|text|--json]");return 0
  if a=="--": targets+=argv[i+1:];break
  elif fn in ("--json","-json","-j") or a.startswith("--json="): fmt="json";i+=1
  elif fn in ("--text","-text","-t") or a.startswith("--text="): fmt="text";i+=1
  elif fn in _FMT:
   if "=" in a: fmt=a.split("=",1)[1];i+=1
   elif i+1<len(argv): fmt=argv[i+1];i+=2
   else: print("error: --format needs a value",file=sys.stderr);return 2
  elif fn in _TGT:
   if fn.startswith("--sample") or fn.startswith("--fixture"): sample=True
   if "=" in a: targets.append(a.split("=",1)[1]);i+=1
   elif i+1<len(argv) and not argv[i+1].startswith("-"): targets.append(argv[i+1]);i+=2
   else: i+=1
  elif fn=="--check":
   if "=" in a: targets.append(a.split("=",1)[1]);i+=1
   elif i+1<len(argv) and os.path.exists(os.path.expanduser(argv[i+1])): targets.append(argv[i+1]);i+=2
   else: i+=1
  elif fn in _OUT:
   if "=" in a: out=a.split("=",1)[1];i+=1
   elif i+1<len(argv): out=argv[i+1];i+=2
   else: i+=1
  elif fn in _BOOL:
   if fn in ("--sample","--clean","--pinned"):
    sample=True
    if "=" in a:
     v=a.split("=",1)[1]
     if v.lower() in ("json","text"): fmt=v
     elif v: targets.append(v)
     i+=1
    elif i+1<len(argv) and os.path.exists(os.path.expanduser(argv[i+1])): targets.append(argv[i+1]);i+=2
    else: i+=1
   else: i+=1
  elif a.startswith("-"):
   if "=" in a:
    v=a.split("=",1)[1]
    if v.lower() in ("json","text"): fmt=v
    elif os.path.exists(os.path.expanduser(v)): targets.append(v)
    i+=1
   elif i+1<len(argv) and os.path.exists(os.path.expanduser(argv[i+1])): targets.append(argv[i+1]);i+=2
   else: i+=1
  elif a.lower() in _SUB and not targets: i+=1
  elif a.lower() in ("json","text") and not targets: fmt=a.lower();i+=1
  else: targets.append(a);i+=1
 if fmt.lower() not in ("json","text"): print("error: --format must be json or text",file=sys.stderr);return 2
 fmt=fmt.lower();here=os.path.realpath(os.path.dirname(os.path.abspath(__file__)))
 if not targets:
  if not had_argv: print("usage: skill_pin_checker.py [FOLDER|FILE ...] [--format json|text|--json]",file=sys.stderr);return 2
  if sample:
   found=None
   for nm in ("sample","samples","sample_data","fixtures","fixture","examples","example"):
    c=os.path.join(here,nm)
    if os.path.exists(c): found=c;break
   targets=[found] if found else [os.getcwd()]
  else: targets=[os.getcwd()]
 targets=[_resolve(t) for t in targets]
 for t in targets:
  if not os.path.exists(os.path.expanduser(str(t))): print("error: no such path: %s"%t,file=sys.stderr);return 2
 results=[check(t) for t in targets];all_ok=all(r["ok"] for r in results)
 if fmt=="json": text=json.dumps(results,indent=2,sort_keys=True)
 else:
  import io,contextlib;buf=io.StringIO()
  with contextlib.redirect_stdout(buf):
   for r in results: _print_text(r)
   for r in results:
    for s in r["specs"]: print("spec %s=%r pinned=%s"%(s["name"],s["spec"],s["pinned"]))
   if len(results)>1: print("ok: %s"%all_ok)
  text=buf.getvalue()
 print(text)
 if out:
  try:
   with open(os.path.expanduser(out),"w",encoding="utf-8") as fh: fh.write(text if text.endswith("\n") else text+"\n")
  except OSError as e: print("error: cannot write output: %s"%e,file=sys.stderr);return 2
 return 0 if all_ok else 1
if __name__=="__main__": sys.exit(main())
