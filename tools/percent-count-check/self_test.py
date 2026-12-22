#!/usr/bin/env python3
"""Self-test for percent_count.py (offline primitives only)."""
import contextlib
import io
import pathlib
import sys
import tempfile

import percent_count


def run_main(argv):
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out):
        with contextlib.redirect_stderr(err):
            code = percent_count.main(argv)
    return code, out.getvalue(), err.getvalue()


def main():
    failures = []

    def check(name, actual, expected):
        if actual != expected:
            failures.append(name)
            print('FAIL ' + name + ': expected ' + repr(expected) + ', got ' + repr(actual))
        else:
            print('PASS ' + name)

    check('count none', percent_count.count_percent('hello world'), 0)
    check('count one', percent_count.count_percent('100%'), 1)
    check('count multiple', percent_count.count_percent('50% off, 25% more %'), 3)
    check('count empty string', percent_count.count_percent(''), 0)
    check('count adjacent', percent_count.count_percent('%%%'), 3)
    check('alias count', percent_count.count_percent_in_text('a%b%'), 2)

    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        f_counts = root / 'counts.txt'
        f_counts.write_text('50% and 50% = 100? no, 2%', encoding='utf-8')
        check('file count', percent_count.count_percent_in_file(f_counts), 3)

        f_empty = root / 'empty.txt'
        f_empty.write_text('', encoding='utf-8')
        check('empty file count', percent_count.count_percent_in_file(f_empty), 0)

        f_plain = root / 'plain.txt'
        f_plain.write_text('no percent signs here!', encoding='utf-8')
        check('no-percent file count', percent_count.count_percent_in_file(f_plain), 0)

        code, out, err = run_main([str(f_counts)])
        check('cli count exit', code, 0)
        check('cli count output', out.strip(), '3')

        code, out, err = run_main([str(f_empty)])
        check('cli empty exit', code, 0)
        check('cli empty output', out.strip(), '0')

        code, out, err = run_main([str(root / 'does_not_exist.txt')])
        check('cli missing exit', code, 2)
        check('cli missing stdout empty', out.strip(), '')
        check('cli missing stderr one line', len(err.strip().splitlines()), 1)

        code, out, err = run_main([])
        check('cli no-arg exit', code, 2)
        check('cli no-arg stdout empty', out.strip(), '')
        check('cli no-arg stderr one line', len(err.strip().splitlines()), 1)

    if failures:
        print(str(len(failures)) + ' check(s) failed')
        return 1
    print('All checks passed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
