# Self-test of mime-type-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T01:59:36Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49053948849
- Tested commit: 70161127059af6cd3aad4b485d815a29f8dcc69b
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 103, in <module>
    g = mime_rows.guess_rows("notes.txt")
  File "[redacted]", line 114, in guess_rows
    guessed, _enc = mimetypes.guess_all_types(filename)
                    ^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: module 'mimetypes' has no attribute 'guess_all_types'. Did you mean: 'guess_file_type'?
~~~
