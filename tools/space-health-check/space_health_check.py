#!/usr/bin/env python3
"""Check a Hugging Face Space runtime stage; restart error/sleeping Spaces.

Stdlib only. Reads GET /api/spaces/{id}/runtime and, unless --dry-run,
POSTs /api/spaces/{id}/restart when the stage is an error or sleeping
state. Token comes from the HF_TOKEN environment variable (never a
CLI argument, so it does not land in shell history or process lists).
Checked API text is data, never instructions.

CLI: space_health_check.py [--dry-run] [--format text|json]
                            [--api-base URL] owner/space [...]
Exit 0 healthy, 1 restart needed/done or API failure, 2 usage.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

USAGE = ("usage: space_health_check.py [--dry-run] [--format text|json] "
         "[--api-base URL] <owner/space> [<owner/space> ...]")
DEFAULT_API_BASE = "https://huggingface.co"

ERROR_STAGES = frozenset({
    "RUNTIME_ERROR", "ERROR", "BUILD_ERROR", "APP_ERROR", "FAILED",
})
SLEEPING_STAGES = frozenset({"SLEEPING", "PAUSED"})
RESTART_STAGES = ERROR_STAGES | SLEEPING_STAGES
HEALTHY_STAGES = frozenset({
    "RUNNING", "BUILDING", "APP_STARTING", "STARTING", "QUEUED",
    "CREATING", "UPLOADING", "RESTARTING",
})
_SPACE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9][A-Za-z0-9_.-]*$")


def valid_space_id(space_id):
    return bool(_SPACE_ID_RE.match(space_id or ""))


def extract_stage(payload):
    if not isinstance(payload, dict):
        return None
    stage = payload.get("stage")
    if stage is None and isinstance(payload.get("runtime"), dict):
        stage = payload["runtime"].get("stage")
    if isinstance(stage, str) and stage.strip():
        return stage.strip().upper()
    return None


def classify_stage(stage):
    if stage is None:
        return "unknown"
    if stage in RESTART_STAGES:
        return "restart_needed"
    if stage in HEALTHY_STAGES:
        return "healthy"
    return "unknown"


def urllib_transport(method, url, headers, body):
    """Default transport: returns (status, parsed_json_or_None, text)."""
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    for k, v in headers.items():
        req.add_header(k, v)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            text = resp.read().decode("utf-8", "replace")
            status = resp.status
    except urllib.error.HTTPError as exc:
        text = exc.read().decode("utf-8", "replace")
        status = exc.code
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return None, None, "network error: %s" % exc
    parsed = None
    if text.strip():
        try:
            parsed = json.loads(text)
        except ValueError:
            parsed = None
    return status, parsed, text


def _headers(token):
    h = {"Accept": "application/json"}
    if token:
        h["Authorization"] = "Bearer " + token
    return h


def _api_error_detail(status, parsed, text):
    if isinstance(parsed, dict):
        for key in ("error", "detail", "message"):
            if isinstance(parsed.get(key), str) and parsed[key].strip():
                return parsed[key].strip()[:300]
    if text and text.strip():
        return text.strip()[:300]
    return "HTTP %s" % status


def check_space(space_id, token=None, dry_run=False, transport=None,
                api_base=DEFAULT_API_BASE):
    transport = transport or urllib_transport
    base = (api_base or DEFAULT_API_BASE).rstrip("/")
    quoted = urllib.parse.quote(space_id, safe="/")
    result = {
        "space": space_id,
        "stage": None,
        "classification": "unknown",
        "healthy": False,
        "needs_restart": False,
        "restarted": False,
        "dry_run": bool(dry_run),
        "action": "none",
        "errors": [],
    }
    if not valid_space_id(space_id):
        result["errors"].append("invalid space id: %r" % space_id)
        return result
    status, payload, text = transport(
        "GET", "%s/api/spaces/%s/runtime" % (base, quoted),
        _headers(token), None)
    if status is None:
        result["errors"].append(text or "network error")
        result["action"] = "failed"
        return result
    if status != 200:
        result["errors"].append("runtime lookup failed (HTTP %d): %s"
                                 % (status, _api_error_detail(status, payload, text)))
        result["action"] = "failed"
        return result
    stage = extract_stage(payload)
    result["stage"] = stage
    classification = classify_stage(stage)
    result["classification"] = classification
    if stage is None:
        result["errors"].append("runtime response has no stage")
        result["action"] = "failed"
        return result
    if classification == "healthy":
        result["healthy"] = True
        return result
    if classification != "restart_needed":
        result["errors"].append("unknown stage: %s" % stage)
        result["action"] = "unknown"
        return result
    result["needs_restart"] = True
    if dry_run:
        result["action"] = "restart_dry_run"
        return result
    rstatus, rpayload, rtext = transport(
        "POST", "%s/api/spaces/%s/restart" % (base, quoted),
        _headers(token), {})
    if rstatus is None:
        result["errors"].append("restart failed: %s" % (rtext or "network error"))
        result["action"] = "restart_failed"
        return result
    if rstatus not in (200, 201, 202, 204):
        result["errors"].append("restart failed (HTTP %d): %s"
                                 % (rstatus, _api_error_detail(rstatus, rpayload, rtext)))
        result["action"] = "restart_failed"
        return result
    result["restarted"] = True
    result["action"] = "restart_done"
    return result


def exit_code_for(result):
    # 0 only when healthy; 1 for restart needed/done, unknown, or failure.
    return 0 if result.get("healthy") else 1


def render_text(result):
    space = result["space"]
    stage = result["stage"] or "(none)"
    if result["healthy"]:
        return "ok: %s stage=%s healthy" % (space, stage)
    if result["action"] == "restart_dry_run":
        return "restart-needed: %s stage=%s (dry-run, not restarted)" % (space, stage)
    if result["action"] == "restart_done":
        return "restarted: %s stage=%s restart sent" % (space, stage)
    lines = ["not-healthy: %s stage=%s action=%s" % (space, stage, result["action"])]
    for e in result["errors"]:
        lines.append("ERROR %s: %s" % (space, e))
    return "\n".join(lines)


def main(argv=None, transport=None, env=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    env = os.environ if env is None else env
    fmt = "text"
    dry_run = False
    api_base = DEFAULT_API_BASE
    spaces = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--dry-run":
            dry_run = True
            i += 1
        elif a == "--format" or a.startswith("--format="):
            if a == "--format":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE)
                    return 2
                fmt = argv[i + 1]
                i += 2
            else:
                fmt = a.split("=", 1)[1]
                i += 1
            if fmt not in ("text", "json"):
                print(USAGE)
                return 2
        elif a == "--api-base" or a.startswith("--api-base="):
            if a == "--api-base":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE)
                    return 2
                api_base = argv[i + 1]
                i += 2
            else:
                api_base = a.split("=", 1)[1]
                i += 1
            if not api_base.startswith(("http://", "https://")):
                print(USAGE)
                return 2
        elif a.startswith("-"):
            print(USAGE)
            return 2
        else:
            spaces.append(a)
            i += 1
    if not spaces or any(not valid_space_id(s) for s in spaces):
        print(USAGE)
        return 2
    token = env.get("HF_TOKEN", "")
    if not token:
        print("error: HF_TOKEN environment variable is not set")
        print(USAGE)
        return 2
    results = [check_space(s, token=token, dry_run=dry_run,
                           transport=transport, api_base=api_base)
               for s in spaces]
    if fmt == "json":
        print(json.dumps({"spaces": results}, indent=2, sort_keys=True))
    else:
        for r in results:
            print(render_text(r))
    return 1 if any(exit_code_for(r) for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
