#!/usr/bin/env python3
# Self-test: creates its own fixtures in a temp dir, runs comma_count.py,
# asserts counts plus empty-file and missing-file behaviour. No network.
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / 'comma_count.py'

def run(path):
    return subprocess.run([sys.executable, str(TOOL), str(path)], capture_output=True, text=True)

def check(name, got, want):
    if got != want:
        print(f'FAIL {name}: got {got!r}, want {want!r}')
        return False
    print(f'ok {name}: {got!r}')
    return True

def main():
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        cases = [
            ('no commas', 'hello world\n', '0'),
            ('one comma', 'hello, world\n', '1'),
            ('three commas', 'a,b,c,d\n', '3'),
            ('commas across lines', 'one, two\nthree, four, five\n', '3'),
            ('empty file', '', '0'),
            ('punctuation only', ',,,\n', '3'),
        ]
        for i, (name, content, want) in enumerate(cases):
            p = d / f'case{i}.txt'
            p.write_text(content, encoding='utf-8')
            r = run(p)
            results.append(check(name + ' exit', r.returncode, 0))
            results.append(check(name + ' count', r.stdout.strip(), want))
        r = run(d / 'does-not-exist.txt')
        results.append(check('missing file exit', r.returncode, 2))
        results.append(check('missing file stdout empty', r.stdout.strip(), ''))
        r = run(d / 'case4.txt')
        results.append(check('empty file explicit zero', r.stdout.strip(), '0'))
    if all(results):
        print(f'PASS: {len(results)} checks')
        return 0
    print(f'FAIL: {results.count(False)} of {len(results)} checks failed')
    return 1

if __name__ == '__main__':
    raise SystemExit(main())
