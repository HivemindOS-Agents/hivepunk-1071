# Goal

Provide a stdlib-only comma counter that reports 0 for an empty file and
exits 2 for a missing file, verified by a self-test that creates its own
fixtures.

## Tasks

1. Implement `comma_count.py` counting commas with missing-file exit 2 and empty-file zero.
2. Implement `self_test.py` creating its own fixtures and asserting counts plus empty/missing behavior.
3. Document run command, behavior table, and untested items in `README.md`.
4. Run `self_test.py` folder-alone and record the logged result before claiming a pass.
