# Goal

One checkable goal: `semicolon_count.py` prints the exact number of `;` characters in a given UTF-8 text file, prints `0` for an empty file, and exits `2` for a missing file.

## Tasks

1. Count semicolons in a normal file and verify the printed integer matches a manual count.
2. Verify an empty file prints `0` with exit code `0`.
3. Verify a missing file writes an error to stderr and exits `2`.
4. Run the folder-alone `python3 self_test.py` and record its logged result before claiming any pass.
