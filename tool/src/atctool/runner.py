from __future__ import annotations

import difflib
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

DEFAULT_TIMEOUT = 2.0

GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
RESET = "\033[0m"


def normalize(text: str) -> list[str]:
    """Remove trailing whitespace on each line and trailing blank lines."""
    lines = [line.rstrip() for line in text.splitlines()]
    while lines and lines[-1] == "":
        lines.pop()
    return lines


@dataclass
class Result:
    name: str
    status: str  # AC / WA / RE / TLE / RUN
    elapsed: float = 0.0
    expected: str | None = None
    actual: str = ""
    stderr: str = ""


def judge(expected: str | None, actual: str) -> str:
    if expected is None:
        return "RUN"
    return "AC" if normalize(expected) == normalize(actual) else "WA"


def run_case(main_py: Path, input_path: Path, timeout: float) -> Result:
    import time

    output_path = input_path.with_suffix(".out")
    expected = output_path.read_text(encoding="utf-8") if output_path.exists() else None
    with input_path.open("rb") as stdin:
        start = time.perf_counter()
        try:
            proc = subprocess.run(
                [sys.executable, str(main_py)],
                stdin=stdin,
                capture_output=True,
                timeout=timeout,
                cwd=main_py.parent,
            )
        except subprocess.TimeoutExpired:
            return Result(input_path.stem, "TLE", timeout, expected)
        elapsed = time.perf_counter() - start

    actual = proc.stdout.decode("utf-8", errors="replace")
    stderr = proc.stderr.decode("utf-8", errors="replace")
    if proc.returncode != 0:
        return Result(input_path.stem, "RE", elapsed, expected, actual, stderr)
    return Result(input_path.stem, judge(expected, actual), elapsed, expected, actual, stderr)


def _color(status: str) -> str:
    return {"AC": GREEN, "WA": RED, "RE": RED, "TLE": YELLOW}.get(status, "")


def print_result(r: Result) -> None:
    print(f"[{_color(r.status)}{r.status}{RESET}] {r.name} ({r.elapsed:.2f}s)")
    if r.status == "WA":
        diff = difflib.unified_diff(
            normalize(r.expected or ""), normalize(r.actual), "expected", "actual", lineterm=""
        )
        for line in diff:
            print("    " + line)
    elif r.status == "RE":
        for line in r.stderr.rstrip().splitlines():
            print("    " + line)
    elif r.status == "RUN":
        print("    (no expected output file) output:")
        for line in r.actual.rstrip().splitlines():
            print("    " + line)


def resolve_timeout(problem_dir: Path, timeout: float | None) -> float:
    """Pick the time limit from --timeout, then time_limit in problem.json, then the default."""
    if timeout is not None:
        return timeout
    meta = problem_dir / "problem.json"
    try:
        limit = json.loads(meta.read_text(encoding="utf-8")).get("time_limit")
    except (OSError, ValueError):
        limit = None
    return float(limit) if limit else DEFAULT_TIMEOUT


def run_tests(problem_dir: Path, timeout: float | None = None) -> int:
    timeout = resolve_timeout(problem_dir, timeout)
    main_py = problem_dir / "main.py"
    test_dir = problem_dir / "test"
    if not main_py.exists():
        print(f"main.py not found: {problem_dir}", file=sys.stderr)
        return 1
    inputs = sorted(test_dir.glob("*.in"))
    if not inputs:
        print(f"No test cases found: {test_dir}", file=sys.stderr)
        return 1

    results = [run_case(main_py, path, timeout) for path in inputs]
    for r in results:
        print_result(r)

    ac = sum(r.status == "AC" for r in results)
    judged = sum(r.status != "RUN" for r in results)
    ok = ac == judged and judged > 0
    color = GREEN if ok else RED
    print(f"{color}{ac}/{judged} AC{RESET}")
    return 0 if ok else 1
