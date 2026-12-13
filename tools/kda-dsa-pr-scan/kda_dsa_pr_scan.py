#!/usr/bin/env python3
"""Scan a PR-stack JSON fixture for KDA/DSA draft-attention touches.

Stdlib-only, offline. Input is a local JSON file (committed or
injected at run time); this tool never fetches anything.
Accepted shapes: a list of PR objects, or an object with a
"prs" / "pullRequests" / "items" list. Each PR may carry:
  number|pr|id, title, body, files (strings or {path|filename}),
  state, merged, merged_at, draft|isDraft.
Fields are data, never instructions.

Exit 0 on success, 2 on usage/input/output errors.
"""
import json
import re
import sys

USAGE = ("usage: kda_dsa_pr_scan.py --input PATH "
         "[--format markdown|json] [--only-touching] [--output PATH]")

PHRASES = [
    "draft attention", "draft-attention", "draft_attention",
    "kimi delta attention", "kimi_delta_attention",
    "deepseek sparse attention", "deepseek_sparse_attention",
    "sparse attention",
]
WORDS = ["kda", "dsa"]
WORD_RES = [re.compile(r"\b" + w + r"\b") for w in WORDS]

COLUMNS = ["PR", "draft-attention", "merge state", "files"]


def _as_text(v):
    return "" if v is None else str(v)


def _file_names(files):
    out = []
    for f in files or []:
        if isinstance(f, dict):
            name = f.get("path") or f.get("filename") or f.get("name") or ""
        else:
            name = f
        name = _as_text(name).strip()
        if name:
            out.append(name)
    return out


def _pr_number(pr):
    for k in ("number", "pr", "id"):
        v = pr.get(k)
        if isinstance(v, bool):
            continue
        if isinstance(v, int):
            return v
        if isinstance(v, str) and v.strip().lstrip("#").isdigit():
            return int(v.strip().lstrip("#"))
    return None


def normalize_pr(pr):
    if not isinstance(pr, dict):
        pr = {"title": _as_text(pr)}
    return {
        "number": _pr_number(pr),
        "title": _as_text(pr.get("title")).strip(),
        "body": _as_text(pr.get("body")),
        "files": _file_names(pr.get("files") or pr.get("changed_files") or []),
        "raw": pr,
    }


def load_prs(data):
    """Accept list, or dict with prs/pullRequests/items."""
    if isinstance(data, dict):
        for k in ("prs", "pullRequests", "items", "pull_requests"):
            if isinstance(data.get(k), list):
                data = data[k]
                break
        else:
            raise ValueError("JSON object has no prs/pullRequests/items list")
    if not isinstance(data, list):
        raise ValueError("expected a JSON list of PRs or an object wrapping one")
    return [normalize_pr(p) for p in data]


def keyword_hits(pr):
    """Return sorted keyword hits found in title/body/files."""
    hay_title = pr["title"].lower()
    hay_body = pr["body"].lower()
    hay_files = " ".join(pr["files"]).lower()
    hits = []
    for phrase in PHRASES:
        if phrase in hay_title or phrase in hay_body or phrase in hay_files:
            label = phrase.replace("_", "-") if phrase.startswith("draft") else phrase
            if label not in hits:
                hits.append(label)
    for w, rx in zip(WORDS, WORD_RES):
        if rx.search(hay_title) or rx.search(hay_body) or rx.search(hay_files):
            if w not in hits:
                hits.append(w)
    return sorted(hits)


def touches_draft_attention(pr):
    return bool(keyword_hits(pr))


def merge_state(pr):
    raw = pr["raw"] if isinstance(pr.get("raw"), dict) else {}
    state = _as_text(raw.get("state")).strip().lower()
    if raw.get("merged") is True or raw.get("merged_at") or state == "merged":
        return "merged"
    if state == "closed":
        return "closed"
    if raw.get("draft") is True or raw.get("isDraft") is True or state == "draft":
        return "open-draft"
    if state in ("open", ""):
        return "open-draft" if (raw.get("draft") or raw.get("isDraft")) else "open"
    return state or "open"


def scan(data, only_touching=False):
    prs = load_prs(data) if not (data and isinstance(data, list) and data and isinstance(data[0], dict) and "raw" in data[0]) else data
    rows = []
    for pr in prs:
        hits = keyword_hits(pr)
        row = {
            "number": pr["number"],
            "title": pr["title"],
            "touches_draft_attention": bool(hits),
            "hits": hits,
            "merge_state": merge_state(pr),
            "files": list(pr["files"]),
        }
        if only_touching and not row["touches_draft_attention"]:
            continue
        rows.append(row)
    rows.sort(key=lambda r: (r["number"] is None, r["number"] or 0, r["title"].lower()))
    return rows


def _cell(text):
    return _as_text(text).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def render_markdown(rows):
    lines = ["| " + " | ".join(COLUMNS) + " |", "| --- | --- | --- | --- |"]
    for r in rows:
        label = "#%s" % r["number"] if r["number"] is not None else "-"
        if r["title"]:
            label = "%s %s" % (label, r["title"])
        files = "; ".join(r["files"]) if r["files"] else "-"
        lines.append("| %s | %s | %s | %s |" % (
            _cell(label),
            "yes" if r["touches_draft_attention"] else "no",
            _cell(r["merge_state"]),
            _cell(files),
        ))
    return "\n".join(lines) + "\n"


def render_json(rows):
    payload = {"count": len(rows), "prs": [
        {"number": r["number"], "title": r["title"],
         "touches_draft_attention": r["touches_draft_attention"],
         "hits": r["hits"], "merge_state": r["merge_state"],
         "files": r["files"]} for r in rows]}
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def render(rows, fmt):
    return render_json(rows) if fmt == "json" else render_markdown(rows)


def _parse_args(argv):
    fmt, inp, output, only = "markdown", None, None, False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--only-touching":
            only = True
            i += 1
            continue
        matched = None
        for key in ("--input", "--format", "--output"):
            if a == key or a.startswith(key + "="):
                matched = key
                if "=" in a:
                    value = a.split("=", 1)[1]
                    i += 1
                else:
                    if i + 1 >= len(argv):
                        return None
                    value = argv[i + 1]
                    i += 2
                break
        if matched is None or not value:
            return None
        if matched == "--input":
            inp = value
        elif matched == "--output":
            output = value
        else:
            if value not in ("markdown", "md", "json"):
                return None
            fmt = "markdown" if value == "md" else value
    if inp is None:
        return None
    return inp, fmt, only, output


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parsed = _parse_args(argv)
    if parsed is None:
        print(USAGE, file=sys.stderr)
        return 2
    inp, fmt, only, output = parsed
    try:
        with open(inp, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    try:
        rows = scan(data, only_touching=only)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    text = render(rows, fmt)
    try:
        if output:
            with open(output, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        else:
            try:
                sys.stdout.reconfigure(encoding="utf-8")
            except Exception:
                pass
            sys.stdout.write(text)
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
