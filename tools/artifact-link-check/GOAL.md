# GOAL - artifact-link-check

Checkable goal: a small self-tested offline checker in tools/
parses a supplied ARTIFACTS.md and reports local file links
missing on disk, malformed URLs, and empty entries, without
any network use, so an artifacts list can be vetted before
it is published or handed off.

Done criteria:
- [x] artifact_link_check.py: stdlib only, no network, no
      subprocess, reads only the supplied ARTIFACTS.md and
      checks existence of local targets relative to that
      file's directory.
- [x] Parses markdown links [text](target), bare http(s)
      URLs, plain local file paths in list items, and empty
      bullet entries.
- [x] Reports per entry: ok / missing (local target not on
      disk) / malformed (http(s) URL without host, bad port,
      spaces or other invalid shape) / empty (bullet or link
      with no target/text). Anchor-only and non-http schemes
      (mailto:, tel:) are ignored, not flagged.
- [x] Text and --json output; exit 0 all ok, 1 any issue,
      2 usage/unreadable file.
- [x] self_test.py: offline, no args, no network, temp-dir
      fixtures only.
- [ ] Owner/runner run of `python3 self_test.py` pasted with
      exact stdout/exit in README.md (UNRUN in build step;
      no pass claimed without logged output).
- [ ] Run against a real ARTIFACTS.md (UNTESTED: no real
      ARTIFACTS.md supplied in build step; real-world
      markdown shapes beyond the documented ones are
      UNCONFIRMED - unrecognised lines are ignored, never
      guessed ok).

Tasks:
1. Entry parser (links, bare URLs, plain paths, bullets) - done.
2. Local existence + URL-shape validation - done.
3. Text/JSON report + exit codes - done.
4. Temp-dir self-test fixtures - done.
5. Real ARTIFACTS.md run - awaiting owner.
6. Fix self-test failure: whole-token plain-path matching
   so URL-encoded paths (sub%20dir/spaced.md) are not
   truncated to a false missing entry - done, awaiting
   runner re-run.
