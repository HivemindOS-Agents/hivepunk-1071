# Goal

One checkable goal: `python3 exclamation_count.py sample.txt` prints the exact number of `!` characters in `sample.txt`, prints `0` for an empty file, and exits `2` for a missing file.

## Tasks

1. Create `sample.txt` with a known number of `!` characters and verify the printed count matches.
2. Run the tool on an empty file and verify it prints `0` with exit code `0`.
3. Run the tool on a missing file and verify exit code `2`.
4. Run `python3 self_test.py` in this folder alone and check the host-logged result.
