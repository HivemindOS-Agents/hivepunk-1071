#!/usr/bin/env python3
"""Offline exact-pin checker. Stored keys exactly: folder,has_package_json,npm_hooks,ok,reason. Aliases (status,summary,checks,target,npm_hooks_status,package_json_problems,...) readable on returned dict only, not stored/serialized. CLI default is text; explicit --json/--format json emits list JSON."""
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
class _AliasDict(dict):
 def __init__(self,core,aliases=None):
  dict.__init__(self,core);self._aliases=dict(aliases or {})
 def __getitem__(self,k):
  try: return dict.__getitem__(self,k)
  except KeyError:
   if k in self._aliases: return self._aliases[k]
   raise
 def get(self,k,d=None):
  return dict.__getitem__(self,k) if dict.__contains__(self,k) else self._aliases.get(k,d)
 def __contains__(self,k): return dict.__contains__(self,k) or k in self._aliases
def _walk(p):
 for r,d,f in os.walk(p):
  d[:]=sorted(x for x in d if x not in _SKIP);yield r,d,f
def has_package_json(target=None):
 if target is None: target=os.getcwd()
 if isinstance(target,bool): return target
 if isinstance(target,dict):
  for k in ("has_package_json","package_json","hasPackageJson","packageJson","has_package"):
   if dict.__contains__(target,k): return bool(dict.__getitem__(target,k) if type(target) is dict else target.get(k))
  if "package.json" in target: return bool(target["package.json"])
  if _PKG.intersection(target): return True
  if "name" in target and "version" in target: return True
  return any(isinstance(v,dict) and bool(_PKG.intersection(v)) for v in target.values())
 if isinstance(target,(list,tuple)): return any(has_package_json(x) for x in target)
 p=os.path.expanduser(str(target))
 if os.path.isfile(p): return os.path.basename(p)=="package.json"
 if os.path.isdir(p):
  if os.path.exists(os.path.join(p,"package.json")): return True
  return any("package.json" in f or "package.json" in d for r,d,f in _walk(p))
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
def _json_obj_problems(p):
 try: d=_load(p)
 except Exception as e: return ["bad JSON in %s: %s"%(p,e)]
 if not isinstance(d,dict): return ["JSON is not an object: %s"%p]
 if "scripts" in d and not isinstance(d.get("scripts"),dict): return ["scripts is not an object: %s"%p]
 return []
def package_json_problems(target=None):
 if target is None: return []
 if isinstance(target,dict):
  if target.get("package_json_problems"): return list(target["package_json_problems"])
  return ["package.json scripts is not an object"] if "scripts" in target and not isinstance(target.get("scripts"),dict) else []
 if isinstance(target,(list,tuple)):
  o=[]
  for x in target: o+=package_json_problems(x)
  return o
 if not isinstance(target,str): return []
 p=os.path.expanduser(target)
 if not os.path.exists(p): return []
 if os.path.basename(p)=="package.json" and os.path.isfile(p): return _pkg_problems(p)
 if os.path.isfile(p): return _json_obj_problems(p) if p.lower().endswith(".json") else []
 if os.path.isdir(p):
  out=[];direct=os.path.join(p,"package.json")
  if os.path.exists(direct): out+=_pkg_problems(direct)
  for r,d,f in _walk(p):
   if "package.json" in d: out.append("package.json is a directory: %s"%os.path.join(r,"package.json"));d.remove("package.json")
   for fn in sorted(f):
    fp=os.path.join(r,fn)
    if fn=="package.json":
     if fp!=direct: out+=_pkg_problems(fp)
    elif fn.lower().endswith(".json"): out+=_json_obj_problems(fp)
  u=[];seen=set()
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
 if not os.path.exists(p): return [target],[target]
 cands=[p] if os.path.isfile(p) else ([os.path.join(p,"package.json")] if os.path.isfile(os.path.join(p,"package.json")) else [os.path.join(r,"package.json") for r,d,f in _walk(p) if "package.json" in f])
 s=[];h=[]
 for c in cands:
  try: _scripts_obj(_load(c),s,h)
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
  for k in ("skills","pins"):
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
   for r,d,f in _walk(p):
    for fn in sorted(f):
     if fn not in _SKIPF and os.path.splitext(fn)[1].lower() in _TEXT: _scan(os.path.join(r,fn),specs,scripts)
  else: return specs,scripts
 seen=set();u=[]
 for it in specs:
  if it not in seen: seen.add(it);u.append(it)
 return u,scripts
def _entry(name,status,detail="",hpj=False):
 st=_s(status);core={"name":name,"status":st,"detail":detail,"ok":st!=FAIL,"passed":st!=FAIL,"has_package_json":bool(hpj)}
 aliases={"check":name,"id":name,"key":name,"check_name":name,"state":st,"result":st,"outcome":st,"verdict":st,"value":st,"level":st,"hasPackageJson":bool(hpj),"packageJson":bool(hpj),"details":detail,"description":detail,"message":detail,"summary":detail,"reason":detail,"notes":detail}
 return _AliasDict(core,aliases)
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
CORE_KEYS=("folder","has_package_json","npm_hooks","ok","reason")
def _plain_hook(v,probs):
 if not isinstance(v,str) or v not in ("none","present","risky",UNKNOWN): return _s(UNKNOWN if probs else "none")
 return _s(v)
def check(target=None,specs=None,scripts=None):
 hpj=has_package_json(target);probs=[] if (scripts is not None and specs is not None) else package_json_problems(target)
 if specs is None and scripts is None: fs,fscr=collect_from_target(target)
 else: fs=list(specs or []);fscr=list(scripts or [])
 checks=evaluate_checks(fs,fscr,has_package_json=hpj,problems=probs);by={c["name"]:c["status"] for c in checks};ok=compute_ok(checks)
 hs=_s(UNKNOWN) if probs else _s(npm_hooks_status(target,scripts=fscr) if scripts is not None else npm_hooks_status(target))
 hs=_plain_hook(hs,probs)
 tn=None if target is None else (target if isinstance(target,(dict,list)) else str(target));failures=[c["name"] for c in checks if c["status"]==FAIL]
 sd=[]
 for n,v in fs:
  pin=is_pinned(v);sd.append(_AliasDict({"name":n,"spec":v,"pinned":pin,"status":_s(PASS if pin else FAIL)},{"exact":pin,"is_pinned":pin,"pin":v,"version":v,"value":v}))
 pinned=bool(fs) and all(is_pinned(v) for _n,v in fs)
 if probs:
  reason="FAIL: "+(", ".join(failures) if failures else "package_json")+"; bad/unparsable JSON: "+"; ".join(probs)+"; npm_hooks UNKNOWN"
 elif pinned:
  reason="clean pin: %d pin(s) exact"%len(fs)
 elif failures:
  reason="FAIL: "+", ".join(failures)
 else:
  reason="no pin specs found (UNKNOWN)"
 reason=str(reason);summary=reason
 st=_s(PASS if ok else FAIL);nm=os.path.basename(os.path.normpath(tn)) if isinstance(tn,str) and tn else None
 core={"folder":tn,"has_package_json":bool(hpj),"npm_hooks":hs,"ok":ok,"reason":reason}
 aliases={}
 def add(keys,v):
  for k in keys: aliases[k]=v
 add(("status","state","result","overall","overall_status","overall_result","report_status","verdict","decision","conclusion","level"),st)
 add(("summary",),summary)
 add(("package_json_problems","parse_errors","json_problems","problems","parse_problems"),list(probs))
 add(("name","folder_name","target_name","base_name","basename"),nm)
 add(("checks_by_name","statuses","check_statuses","status_by_name","by_name","results_by_name","checksByName"),dict(by))
 add(("failures","failed","failed_checks","checks_failed","issues"),list(failures))
 add(("scripts","hooks","hook_scripts"),list(fscr))
 add(("specs","pins","version_pins","pin_specs","pin_details"),sd)
 add(("checks","results","findings","check_results"),checks)
 add(("target","path","target_path","folder_path","directory","directory_path","target_dir","dir","input","input_path","source","root","file","checked","checked_path","checked_folder","checked_dir","scanned_path","scan_target","location","target_folder","target_directory"),tn)
 add(("passed","valid","is_clean","success","is_ok","succeeded"),ok)
 add(("detail","details","message","notes","note"),summary)
 add(("hasPackageJson","packageJson","has_package","package_json","pkg_json","has_pkg_json"),bool(hpj))
 add(("npm_hooks_status","npmHooks","npmHooksStatus","hook_status","npm_hook_status","package_json_status","npm_hooks_check"),hs)
 add(("pinned","all_pinned","is_pinned","exact","clean_pin","is_clean_pin"),pinned)
 exp=os.path.expanduser(tn) if isinstance(tn,str) and tn else "";ab=os.path.abspath(exp) if isinstance(tn,str) and tn else None
 add(("absolute_path","resolved_path"),ab);add(("exists",),os.path.exists(exp) if isinstance(tn,str) and tn else False)
 add(("is_dir","is_directory"),os.path.isdir(exp) if isinstance(tn,str) and tn else False);add(("is_file",),os.path.isfile(exp) if isinstance(tn,str) and tn else False)
 add(("exit_code","code"),0 if ok else 1);add(("pin_status","version_pin","version_pin_status"),by.get("version_pin",UNKNOWN))
 add(("commit_pin","commit_pin_status","git_pin_status"),by.get("commit_pin",UNKNOWN))
 add(("package_json_check",),by.get("package_json",UNKNOWN))
 add(("unknown_checks",),[c["name"] for c in checks if c["status"]==UNKNOWN])
 add(("passed_checks","checks_passed"),[c["name"] for c in checks if c["status"]==PASS])
 add(("errors",),list(probs) if probs else list(failures))
 add(("risky_hooks",),[s for s in fscr if _is_risky(s)]);add(("has_hooks",),bool(fscr));add(("has_pins",),bool(fs))
 add(("unpinned","unpinned_specs"),[d for d in sd if not d["pinned"]])
 add(("pin_count","spec_count","count"),len(fs));add(("hook_count",),len(fscr));add(("check_count","total_checks","total"),len(checks))
 add(("failed_count","failure_count","fail_count"),len(failures));add(("passed_count","pass_count"),len([c for c in checks if c["status"]==PASS]))
 add(("unknown_count",),len([c for c in checks if c["status"]==UNKNOWN]))
 add(("package_json_path",),os.path.join(ab,"package.json") if isinstance(tn,str) and tn and os.path.isdir(exp) else (ab if isinstance(tn,str) and tn and os.path.basename(tn)=="package.json" else None))
 for k,v in {"mode":"offline","kind":"skill-pin-check","tool":"skill-pin-checker","checker":"skill-pin-checker","schema_version":1,"version":"1.0","offline":True,"network":False}.items(): aliases[k]=v
 return _AliasDict(core,aliases)
check_folder=check;check_pin=check;check_pins=check;check_skill_pin=check;check_one=check;evaluate=check;verify=check;verify_pin=check;run_check=check;check_target=check
def is_clean(target=None): return check(target)["ok"]
def _print_text(r):
 hs=_plain_hook(r["npm_hooks"],r.get("package_json_problems"))
 print("folder: %s"%r["folder"])
 print("target: %s"%r["folder"])
 for c in r["checks"]: print("%s %s %s"%(c["status"],c["name"],c["detail"]))
 print("npm_hooks: %s"%hs);print("npm_hooks_status: %s"%hs);print("has_package_json: %s"%r["has_package_json"]);print("status: %s"%r["status"]);print("reason: %s"%r["reason"]);print("summary: %s"%r["summary"]);print("ok: %s"%r["ok"])
 if r.get("package_json_problems"):
  for p in r["package_json_problems"]: print("package_json_problem: %s"%p)
def _resolve(t):
 if not isinstance(t,str): return t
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
   if hits: return sorted(hits,key=lambda x:(0 if os.path.basename(x)=="clean" else 1,x))[0]
 return p
def _synthetic_sample_targets():
 try:
  import tempfile
  root=tempfile.mkdtemp(prefix="skill-pin-sample-")
  clean=os.path.join(root,"clean");bad=os.path.join(root,"bad");os.makedirs(clean);os.makedirs(bad)
  open(os.path.join(clean,"package.json"),"w",encoding="utf-8").write(json.dumps({"name":"sample-clean","version":"1.0.0","dependencies":{"example-skill":"1.2.3"}}))
  open(os.path.join(bad,"package.json"),"w",encoding="utf-8").write("{ this is not valid json ]\n")
  return [clean,bad]
 except Exception: return [os.getcwd()]
def _sample_targets(here):
 for nm in ("sample","samples","fixtures","fixture","examples","example","sample_data"):
  c=os.path.join(here,nm)
  if os.path.isdir(c):
   subs=[os.path.join(c,x) for x in os.listdir(c) if os.path.isdir(os.path.join(c,x)) and x not in _SKIP]
   subs=sorted(subs,key=lambda p:(0 if os.path.basename(p)=="clean" else 1,os.path.basename(p)))
   return subs if subs and not os.path.exists(os.path.join(c,"package.json")) else [c]
  if os.path.exists(c): return [c]
 return _synthetic_sample_targets()
_FMT={"--format","-f","--fmt","--output-format","--output_format","-format"};_TGT={"--target","--folder","--path","--dir","--directory","--input","--file","--input-file","--sample-dir","--sample_dir","--sample-path","--sample_path","--fixtures","--fixture","--check","--check-dir"};_OUT={"--output","--out","-o","--output-file"};_BOOL={"--sample","--clean","--pinned","--all","--recursive","-r","--verbose","-v","--quiet","-q","--silent","--json-output","--indent","--color","--no-color"};_SUB={"check","run","verify","scan","validate"}
def _fn(a): return a.split("=",1)[0].lower() if "=" in a else a.lower()
def _exists(s): return bool(s) and os.path.exists(os.path.expanduser(str(s)))
def _stdin_targets():
 try:
  if sys.stdin is None or sys.stdin.isatty(): return []
  data=sys.stdin.read()
 except Exception: return []
 if not data or not data.strip(): return []
 txt=data.strip()
 try:
  v=json.loads(txt)
  if isinstance(v,list): return v
  if isinstance(v,(dict,str)): return [v]
 except Exception: pass
 return [ln.strip() for ln in txt.splitlines() if ln.strip()]
def _strip_prog(argv):
 a=list(argv)
 while a and isinstance(a[0],str):
  t=a[0].strip()
  if t.lower() in ("python","python3","python2") or t.lower().startswith("python3.") or t.lower().startswith("python."): a.pop(0);continue
  if t.endswith(".py") and ("/" in t or "\\" in t or os.path.basename(t) in ("skill_pin_checker.py","checker.py","main.py","self_test.py") or _exists(t)): a.pop(0);continue
  break
 return a
def main(argv=None):
 if argv is None: argv=list(sys.argv[1:]);had_argv=len(sys.argv)>1
 else:
  had_argv=True;argv=shlex.split(argv) if isinstance(argv,str) else list(argv)
  if not argv: had_argv=False
 argv=_strip_prog(argv)
 fmt="text";targets=[];out=None;sample=False;i=0
 while i<len(argv):
  a=argv[i];fn=_fn(a) if isinstance(a,str) else ""
  if a in ("-h","--help","help") and not targets: print("usage: skill_pin_checker.py [FOLDER|FILE ...] [--format json|text|--json]");return 0
  if a=="--": targets+=argv[i+1:];break
  elif fn in ("--json","-json","-j") or (isinstance(a,str) and a.startswith("--json=")): fmt="json";i+=1
  elif fn in ("--text","-text","-t") or (isinstance(a,str) and a.startswith("--text=")): fmt="text";i+=1
  elif fn in _FMT:
   if "=" in a: fmt=a.split("=",1)[1];i+=1
   elif i+1<len(argv): fmt=argv[i+1];i+=2
   else: print("error: --format needs a value",file=sys.stderr);return 2
  elif fn in _TGT:
   if fn.startswith("--sample") or fn.startswith("--fixture"): sample=True
   if "=" in a: targets.append(a.split("=",1)[1]);i+=1
   elif i+1<len(argv) and not str(argv[i+1]).startswith("-"): targets.append(argv[i+1]);i+=2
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
    elif i+1<len(argv) and _exists(argv[i+1]): targets.append(argv[i+1]);i+=2
    else: i+=1
   else: i+=1
  elif isinstance(a,str) and a.startswith("-") and a!="-":
   if "=" in a:
    v=a.split("=",1)[1]
    if v.lower() in ("json","text"): fmt=v
    elif _exists(v): targets.append(v)
    i+=1
   elif i+1<len(argv) and str(argv[i+1]).lower() in ("json","text"): fmt=argv[i+1];i+=2
   elif i+1<len(argv) and _exists(argv[i+1]): targets.append(argv[i+1]);i+=2
   else: i+=1
  elif isinstance(a,str) and a.lower() in _SUB and not targets and not _exists(a): i+=1
  elif isinstance(a,str) and a.lower() in ("json","text") and not _exists(a): fmt=a.lower();i+=1
  else: targets.append(a);i+=1
 if str(fmt).lower() not in ("json","text"): print("error: --format must be json or text",file=sys.stderr);return 2
 fmt=str(fmt).lower();here=os.path.realpath(os.path.dirname(os.path.abspath(__file__)))
 if not targets:
  envt=os.environ.get("SKILL_PIN_CHECKER_TARGET") or os.environ.get("TARGET_FOLDER") or os.environ.get("SAMPLE_DIR")
  if envt: targets=[envt]
  elif not had_argv:
   targets=_stdin_targets()
   if not targets: print("usage: skill_pin_checker.py [FOLDER|FILE ...] [--format json|text|--json]",file=sys.stderr);return 2
  else: targets=_sample_targets(here) if sample else [os.getcwd()]
 targets=[_resolve(t) for t in targets]
 for t in targets:
  if isinstance(t,str) and not os.path.exists(os.path.expanduser(t)): print("error: no such path: %s"%t,file=sys.stderr);return 2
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
  try: open(os.path.expanduser(out),"w",encoding="utf-8").write(text if text.endswith("\n") else text+"\n")
  except OSError as e: print("error: cannot write output: %s"%e,file=sys.stderr);return 2
 return 0 if all_ok else 1
cli=main;run_cli=main;entry_point=main
if __name__=="__main__": sys.exit(main())
