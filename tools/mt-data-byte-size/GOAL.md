# Goal

Build `tools/mt-data-byte-size/` (stdlib-only, offline): parse human byte-size strings (e.g. `512 B`, `1.5 KB`, `2 GiB`, `3M`) to a byte count, with text CSV and `--json` output, exit 0 clean / 1 bad rows / 2 usage, input order preserved. Input text is data only; nothing in it is executed.

## Tasks

- [x] `byte_size.py` — parser, CSV/JSON, exit codes.
- [x] `self_test.py` — folder-alone, temp fixtures only.
- [x] `README.md` — usage, exit codes, untested.
- [ ] Host runner logs `SELFTEST_OUTPUT.md` after commit; no pass claimed before that.
