from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from atctool import runner  # noqa: E402


def make_problem(tmp_path: Path, code: str, cases: dict[str, tuple[str, str | None]]) -> Path:
    (tmp_path / "main.py").write_text(code, encoding="utf-8")
    test_dir = tmp_path / "test"
    test_dir.mkdir()
    for name, (inp, out) in cases.items():
        (test_dir / f"{name}.in").write_text(inp, encoding="utf-8")
        if out is not None:
            (test_dir / f"{name}.out").write_text(out, encoding="utf-8")
    return tmp_path


def test_normalize_ignores_trailing_spaces_and_blank_lines():
    assert runner.normalize("1 2  \n3\n\n\n") == ["1 2", "3"]


def test_all_ac(tmp_path):
    code = "a, b = map(int, input().split())\nprint(a + b)\n"
    d = make_problem(tmp_path, code, {"sample-1": ("1 2\n", "3\n"), "sample-2": ("10 20\n", "30")})
    assert runner.run_tests(d) == 0


def test_wa(tmp_path):
    d = make_problem(tmp_path, "print(0)\n", {"sample-1": ("\n", "1\n")})
    assert runner.run_tests(d) == 1


def test_re(tmp_path):
    d = make_problem(tmp_path, "raise ValueError\n", {"sample-1": ("\n", "1\n")})
    r = runner.run_case(d / "main.py", d / "test" / "sample-1.in", 2.0)
    assert r.status == "RE"


def test_tle(tmp_path):
    d = make_problem(tmp_path, "while True:\n    pass\n", {"sample-1": ("\n", "1\n")})
    r = runner.run_case(d / "main.py", d / "test" / "sample-1.in", 0.5)
    assert r.status == "TLE"


def test_missing_expected_is_not_judged(tmp_path):
    d = make_problem(tmp_path, "print(1)\n", {"sample-1": ("\n", None)})
    r = runner.run_case(d / "main.py", d / "test" / "sample-1.in", 2.0)
    assert r.status == "RUN"


def test_timeout_from_problem_json(tmp_path):
    (tmp_path / "problem.json").write_text('{"time_limit": 3.0}', encoding="utf-8")
    assert runner.resolve_timeout(tmp_path, None) == 3.0
    assert runner.resolve_timeout(tmp_path, 1.5) == 1.5


def test_timeout_default_without_problem_json(tmp_path):
    assert runner.resolve_timeout(tmp_path, None) == runner.DEFAULT_TIMEOUT
