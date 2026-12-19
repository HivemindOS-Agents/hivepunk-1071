"""Self-test for sentence_count.py. Run from this folder: python3 self_test.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sentence_count import count_sentences

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "sentence_count.py"


def run_tool(*args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True, text=True,
    )


def main():
    # Pure-function counts.
    assert count_sentences("Hello world. How are you? Great!") == 3
    assert count_sentences("No terminator here") == 0
    assert count_sentences("") == 0
    assert count_sentences("Wait... Really?!") == 5, count_sentences("Wait... Really?!")
    assert count_sentences("One.\n\nTwo!\nThree?") == 3

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        # Normal file through the CLI.
        sample = tmp_path / "sample.txt"
        sample.write_text("First. Second? Third!", encoding="utf-8")
        result = run_tool(str(sample))
        assert result.returncode == 0, result.stderr
        assert ": 3" in result.stdout, result.stdout

        # Empty file: zero count, success exit.
        empty = tmp_path / "empty.txt"
        empty.write_text("", encoding="utf-8")
        result = run_tool(str(empty))
        assert result.returncode == 0, result.stderr
        assert ": 0" in result.stdout, result.stdout

        # Whitespace-only file also counts zero.
        blank = tmp_path / "blank.txt"
        blank.write_text("  \n\n", encoding="utf-8")
        result = run_tool(str(blank))
        assert result.returncode == 0, result.stderr
        assert ": 0" in result.stdout, result.stdout

        # Missing file: explicit exit 2 and an error on stderr.
        missing = tmp_path / "does-not-exist.txt"
        result = run_tool(str(missing))
        assert result.returncode == 2, (result.returncode, result.stdout, result.stderr)
        assert "not found" in result.stderr, result.stderr

        # Multiple files in one invocation.
        result = run_tool(str(sample), str(empty))
        assert result.returncode == 0, result.stderr
        assert ": 3" in result.stdout and ": 0" in result.stdout, result.stdout

    # No arguments: usage error, exit 2.
    result = run_tool()
    assert result.returncode == 2, (result.returncode, result.stdout, result.stderr)

    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
