"""Self-test for space_health_check with a mocked transport. No network."""
import contextlib
import io
import json

import space_health_check as m


class FakeTransport:
    def __init__(self, stages=None, get_status=200, post_status=200):
        self.stages = stages or {}
        self.get_status = get_status
        self.post_status = post_status
        self.calls = []

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url, dict(headers), body))
        if method == "GET":
            if self.get_status != 200:
                return self.get_status, {"error": "boom"}, '{"error":"boom"}'
            space = url.split("/api/spaces/")[1].split("/runtime")[0]
            stage = self.stages.get(space, "RUNNING")
            if stage is None:
                return 200, {"hardware": "cpu-basic"}, '{"hardware":"cpu-basic"}'
            return 200, {"stage": stage}, json.dumps({"stage": stage})
        return self.post_status, {}, "{}"

    def posts(self):
        return [c for c in self.calls if c[0] == "POST"]


def run_cli(args, transport, env=None):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = m.main(args, transport=transport,
                      env={"HF_TOKEN": "hf_test_token"} if env is None else env)
    return code, buf.getvalue()


def main():
    # Healthy RUNNING: no restart, exit 0.
    t = FakeTransport({"alice/app": "RUNNING"})
    r = m.check_space("alice/app", token="tok", transport=t)
    assert r["healthy"] is True and r["needs_restart"] is False, r
    assert r["stage"] == "RUNNING" and r["action"] == "none" and t.posts() == [], (r, t.calls)
    assert t.calls[0][1].endswith("/api/spaces/alice/app/runtime"), t.calls
    assert t.calls[0][2]["Authorization"] == "Bearer tok", t.calls
    # Building / starting are healthy (in progress, not error or sleeping).
    for stage in ("BUILDING", "APP_STARTING"):
        r = m.check_space("alice/app", token="tok", transport=FakeTransport({"alice/app": stage}))
        assert r["healthy"] is True and r["stage"] == stage, (stage, r)
    # Sleeping: restart POSTed, exit-1 semantics via healthy=False.
    t = FakeTransport({"alice/app": "SLEEPING"})
    r = m.check_space("alice/app", token="tok", transport=t)
    assert r["needs_restart"] is True and r["restarted"] is True, r
    assert r["action"] == "restart_done" and len(t.posts()) == 1, (r, t.calls)
    assert t.posts()[0][1].endswith("/api/spaces/alice/app/restart"), t.calls
    assert m.exit_code_for(r) == 1, r
    # Error stages restart too; dry-run must not POST.
    for stage in ("RUNTIME_ERROR", "ERROR", "BUILD_ERROR"):
        t = FakeTransport({"alice/app": stage})
        r = m.check_space("alice/app", token="tok", transport=t)
        assert r["needs_restart"] is True and r["restarted"] is True, (stage, r)
        t = FakeTransport({"alice/app": stage})
        r = m.check_space("alice/app", token="tok", dry_run=True, transport=t)
        assert r["action"] == "restart_dry_run" and r["restarted"] is False, (stage, r)
        assert t.posts() == [], (stage, t.calls)
    # Nested runtime.stage shape and lowercase stage are handled.
    def nested(method, url, headers, body):
        return 200, {"runtime": {"stage": "sleeping"}}, "{}"
    r = m.check_space("alice/app", token="tok", dry_run=True, transport=nested)
    assert r["stage"] == "SLEEPING" and r["needs_restart"] is True, r
    # Unknown and missing stages: not healthy, no blind restart.
    t = FakeTransport({"alice/app": "WEIRD_NEW_STAGE"})
    r = m.check_space("alice/app", token="tok", transport=t)
    assert r["healthy"] is False and r["needs_restart"] is False and t.posts() == [], r
    assert r["classification"] == "unknown", r
    r = m.check_space("alice/app", token="tok", transport=FakeTransport({"alice/app": None}))
    assert r["stage"] is None and r["errors"] and r["action"] == "failed", r
    # GET failure and POST failure are reported, not hidden.
    r = m.check_space("alice/app", token="tok", transport=FakeTransport(get_status=404))
    assert r["action"] == "failed" and "404" in r["errors"][0] and "boom" in r["errors"][0], r
    r = m.check_space("alice/app", token="tok",
                      transport=FakeTransport({"alice/app": "SLEEPING"}, post_status=500))
    assert r["action"] == "restart_failed" and r["restarted"] is False, r
    def dead(method, url, headers, body):
        return None, None, "network error: down"
    r = m.check_space("alice/app", token="tok", transport=dead)
    assert r["action"] == "failed" and "down" in r["errors"][0], r
    # No token: no Authorization header is sent by check_space.
    t = FakeTransport()
    m.check_space("alice/app", transport=t)
    assert "Authorization" not in t.calls[0][2], t.calls
    # Invalid ids.
    for bad in ("", "noslash", "/app", "alice/", "a b/c", "../x"):
        assert m.valid_space_id(bad) is False, bad
    assert m.valid_space_id("alice/my-app_1.2") is True
    # CLI: healthy exit 0, sleeping exit 1, dry-run exit 1 without POST.
    code, out = run_cli(["alice/app"], FakeTransport({"alice/app": "RUNNING"}))
    assert code == 0 and "ok: alice/app" in out, (code, out)
    t = FakeTransport({"alice/app": "SLEEPING"})
    code, out = run_cli(["alice/app"], t)
    assert code == 1 and "restarted: alice/app" in out and len(t.posts()) == 1, (code, out)
    t = FakeTransport({"alice/app": "RUNTIME_ERROR"})
    code, out = run_cli(["--dry-run", "alice/app"], t)
    assert code == 1 and "dry-run" in out and t.posts() == [], (code, out)
    # CLI JSON output.
    code, out = run_cli(["--format", "json", "alice/app"], FakeTransport({"alice/app": "RUNNING"}))
    assert code == 0, (code, out)
    data = json.loads(out)
    assert data["spaces"][0]["stage"] == "RUNNING" and data["spaces"][0]["healthy"] is True, data
    code, out = run_cli(["--format=json", "--dry-run", "alice/app"],
                        FakeTransport({"alice/app": "SLEEPING"}))
    assert code == 1 and json.loads(out)["spaces"][0]["action"] == "restart_dry_run", (code, out)
    # Multiple spaces: any unhealthy makes exit 1.
    code, _ = run_cli(["alice/app", "bob/web"],
                      FakeTransport({"alice/app": "RUNNING", "bob/web": "RUNNING"}))
    assert code == 0, code
    code, _ = run_cli(["alice/app", "bob/web"],
                      FakeTransport({"alice/app": "RUNNING", "bob/web": "SLEEPING"}))
    assert code == 1, code
    # Usage errors exit 2.
    ok = FakeTransport()
    for args in ([], ["noslash"], ["--bogus", "alice/app"],
                 ["--format"], ["--format", "yaml", "alice/app"],
                 ["--api-base", "ftp://x", "alice/app"]):
        code, _ = run_cli(args, ok)
        assert code == 2, (args, code)
    code, out = run_cli(["alice/app"], ok, env={})
    assert code == 2 and "HF_TOKEN" in out, (code, out)
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
