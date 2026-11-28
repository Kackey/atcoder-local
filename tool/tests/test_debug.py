from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from atctool import debugger  # noqa: E402


def make_case(tmp_path: Path, code: str, inp: str, out: str | None) -> Path:
    (tmp_path / "main.py").write_text(code, encoding="utf-8")
    test_dir = tmp_path / "test"
    test_dir.mkdir()
    (test_dir / "sample-1.in").write_text(inp, encoding="utf-8")
    if out is not None:
        (test_dir / "sample-1.out").write_text(out, encoding="utf-8")
    return test_dir / "sample-1.in"


@pytest.mark.parametrize(
    "code",
    [
        "a, b = map(int, input().split())\nprint(a + b)\n",
        "import sys\na, b = map(int, sys.stdin.readline().split())\nprint(a + b)\n",
        "import sys\na, b = map(int, sys.stdin.buffer.read().split())\nprint(a + b)\n",
        "a, b = map(int, open(0).read().split())\nprint(a + b)\n",
    ],
    ids=["input", "readline", "buffer", "open0"],
)
def test_stdin_is_replaced(tmp_path, capsys, code):
    case = make_case(tmp_path, code, "1 2\n", "3\n")
    assert debugger.run_debug(case) == 0
    assert "[\033[32mAC" in capsys.readouterr().out


def test_stdout_buffer_is_recorded(tmp_path, capsys):
    code = "import sys\nsys.stdout.buffer.write(b'3\\n')\n"
    case = make_case(tmp_path, code, "\n", "3\n")
    assert debugger.run_debug(case) == 0


def test_wa_shows_diff(tmp_path, capsys):
    case = make_case(tmp_path, "print(0)\n", "\n", "1\n")
    assert debugger.run_debug(case) == 1
    out = capsys.readouterr().out
    assert "WA" in out and "-1" in out and "+0" in out


def test_run_without_expected(tmp_path, capsys):
    case = make_case(tmp_path, "print(1)\n", "\n", None)
    assert debugger.run_debug(case) == 1
    assert "RUN" in capsys.readouterr().out


def test_sys_exit_zero_is_normal(tmp_path):
    case = make_case(tmp_path, "import sys\nprint(1)\nsys.exit()\n", "\n", "1\n")
    assert debugger.run_debug(case) == 0


def test_sys_exit_nonzero_is_re(tmp_path, capsys):
    case = make_case(tmp_path, "import sys\nsys.exit(2)\n", "\n", "1\n")
    assert debugger.run_debug(case) == 1
    assert "RE" in capsys.readouterr().out


def test_exception_is_reported_and_reraised(tmp_path, capsys):
    case = make_case(tmp_path, "raise ValueError('boom')\n", "\n", "1\n")
    with pytest.raises(ValueError):
        debugger.run_debug(case)
    out = capsys.readouterr().out
    assert "RE" in out and "boom" in out


def test_state_is_restored(tmp_path):
    cwd, stdin, argv = os.getcwd(), sys.stdin, list(sys.argv)
    case = make_case(tmp_path, "print(input())\n", "x\n", "x\n")
    debugger.run_debug(case)
    assert os.getcwd() == cwd and sys.stdin is stdin and sys.argv == argv


def test_missing_files(tmp_path):
    assert debugger.run_debug(tmp_path / "test" / "sample-1.in") == 1
    (tmp_path / "test").mkdir()
    (tmp_path / "test" / "sample-1.in").write_text("\n", encoding="utf-8")
    assert debugger.run_debug(tmp_path / "test" / "sample-1.in") == 1
