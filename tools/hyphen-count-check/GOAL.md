# Goal

Ship a correct, stdlib-only hyphen counter whose behavior is pinned by its own self-test.

Checkable goal: `python3 self_test.py` passes in a folder-alone run, and `python3 hyphen_count.py <file>` prints the exact hyphen count for mixed, no-hyphen, and empty files while exiting 2 for a missing file.

## Tasks

1. Keep `hyphen_count.py` stdlib-only and keep exit codes: 0 on success, 2 on missing/usage/read error.
2. Keep `self_test.py` creating its own fixtures in a temp directory (no reliance on external files).
3. Re-run the self-test after any change to counting or exit-code logic.
4. Extend fixtures only with new cases added to both README behavior table and self-test together.
