"""debug command: run main.py in this process with the chosen test case as stdin.

Used from the VS Code debugger ("atcoder: debug" in launch.json). Because it does not
start a separate process, breakpoints set in main.py are hit. After the run, the output
is compared with the .out file and the verdict is shown.
"""

from __future__ import annotations

import difflib
import io
import os
import runpy
import sys
from pathlib import Path

from .runner import GREEN, RED, RESET, YELLOW, judge, normalize


class _TeeBuffer:
    """Pass writes to sys.stdout.buffer through to the screen while recording them."""

    def __init__(self, target, record: io.StringIO, encoding: str):
        self._target = target
        self._record = record
        self._encoding = encoding

    def write(self, data) -> int:
        self._target.write(data)
        self._record.write(bytes(data).decode(self._encoding, errors="replace"))
        return len(data)

    def flush(self) -> None:
        self._target.flush()

    def __getattr__(self, name):
        return getattr(self._target, name)


class _Tee(io.TextIOBase):
    """Stand-in for sys.stdout: writes to the screen and records the output for judging."""

    def __init__(self, target):
        super().__init__()
        self._target = target
        self._record = io.StringIO()
        target_buffer = getattr(target, "buffer", None)
        self.buffer = (
            _TeeBuffer(target_buffer, self._record, self.encoding) if target_buffer is not None else None
        )

    @property
    def encoding(self) -> str:
        return getattr(self._target, "encoding", None) or "utf-8"

    def writable(self) -> bool:
        return True

    def write(self, s: str) -> int:
        self._target.write(s)
        self._record.write(s)
        return len(s)

    def flush(self) -> None:
        if self.buffer is not None:
            self.buffer.flush()
        self._target.flush()

    def isatty(self) -> bool:
        return False

    def getvalue(self) -> str:
        return self._record.getvalue()


def _report(name: str, status: str, expected: str | None, actual: str, detail: str = "") -> None:
    color = {"AC": GREEN, "WA": RED, "RE": RED}.get(status, YELLOW)
    print(f"[{color}{status}{RESET}] {name} (debug run)")
    if status == "WA":
        diff = difflib.unified_diff(
            normalize(expected or ""), normalize(actual), "expected", "actual", lineterm=""
        )
        for line in diff:
            print("    " + line)
    elif status == "RUN":
        print("    (no expected output file)")
    if detail:
        for line in detail.rstrip().splitlines():
            print("    " + line)


def run_debug(input_path: Path) -> int:
    input_path = Path(input_path).resolve()
    if not input_path.is_file():
        print(f"Test case not found: {input_path}", file=sys.stderr)
        return 1
    problem_dir = input_path.parent.parent
    main_py = problem_dir / "main.py"
    if not main_py.is_file():
        print(f"main.py not found: {problem_dir}", file=sys.stderr)
        return 1

    output_path = input_path.with_suffix(".out")
    expected = output_path.read_text(encoding="utf-8") if output_path.exists() else None
    name = input_path.stem

    old_cwd = os.getcwd()
    old_argv = sys.argv
    old_stdin, old_stdout = sys.stdin, sys.stdout
    sys.stdout.flush()

    stdin_file = open(input_path, encoding="utf-8")
    saved_fd0 = os.dup(0)
    os.dup2(stdin_file.fileno(), 0)  # also feed the .in file to solutions that read with open(0)
    tee = _Tee(old_stdout)
    sys.stdin = stdin_file
    sys.stdout = tee
    sys.argv = [str(main_py)]
    sys.path.insert(0, str(problem_dir))
    os.chdir(problem_dir)

    def restore() -> None:
        try:
            tee.flush()
        except (OSError, ValueError):
            pass
        sys.stdin, sys.stdout, sys.argv = old_stdin, old_stdout, old_argv
        if sys.path and sys.path[0] == str(problem_dir):
            sys.path.pop(0)
        os.chdir(old_cwd)
        os.dup2(saved_fd0, 0)
        os.close(saved_fd0)
        stdin_file.close()

    def separator(actual: str) -> None:
        if actual and not actual.endswith("\n"):
            print()
        print("---- verdict ----")

    status = None
    detail = ""
    try:
        runpy.run_path(str(main_py), run_name="__main__")
    except SystemExit as e:
        if e.code not in (None, 0):
            status = "RE"
            detail = f"exited with sys.exit({e.code!r})"
    except BaseException as e:
        # show the verdict, then re-raise so the debugger stops at the line that raised
        actual = tee.getvalue()
        restore()
        separator(actual)
        _report(name, "RE", expected, actual, f"{type(e).__name__}: {e} (see the traceback below)")
        sys.stdout.flush()
        raise
    actual = tee.getvalue()
    restore()

    if status is None:
        status = judge(expected, actual)
    separator(actual)
    _report(name, status, expected, actual, detail)
    return 0 if status == "AC" else 1
