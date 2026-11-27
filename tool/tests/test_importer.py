from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from atctool import cli, importer, parse  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "dummy_tasks_print.html"

CLIP = json.dumps({
    "source": "atcoder-local",
    "url": "https://atcoder.jp/contests/zzz999/tasks/zzz999_a",
    "contest": "zzz999",
    "tasks": [{
        "title": "A - Dummy Sum",
        "time_limit": 2,
        "samples": [
            {"title": "入力例 1", "body": "1 2\n"},
            {"title": "出力例 1", "body": "3\n"},
            {"title": "入力例 2", "body": "x\n\n\n"},
            {"title": "出力例 2", "body": "OK"},
        ],
    }],
}, ensure_ascii=False)


def test_parse_html_print_page():
    tasks, url = parse.parse_html(FIXTURE.read_text(encoding="utf-8"))
    assert url == "https://atcoder.jp/contests/zzz999/tasks_print"
    a, ex = tasks
    assert (a.contest, a.letter, a.name, a.time_limit) == ("zzz999", "a", "Dummy Sum", 2.0)
    assert a.samples == [("1 2\n", "3\n")]
    assert (ex.letter, ex.name, ex.time_limit) == ("ex", "Dummy <Hard>", 4.0)
    assert ex.samples == [("a & b\n", "OK\n")]


def test_parse_clipboard():
    tasks, url = parse.parse_clipboard(CLIP)
    assert url.endswith("zzz999_a")
    t = tasks[0]
    assert (t.contest, t.letter, t.name, t.time_limit) == ("zzz999", "a", "Dummy Sum", 2.0)
    assert t.samples == [("1 2\n", "3\n"), ("x\n", "OK\n")]


def test_parse_clipboard_rejects_other_text():
    for text in ["hello", "{}", '{"source": "paiza-local"}', '{"source": "atcoder-local", "tasks": []}']:
        try:
            parse.parse_clipboard(text)
        except ValueError:
            continue
        raise AssertionError(text)


def make_repo(tmp_path):
    (tmp_path / "templates").mkdir()
    (tmp_path / "templates" / "main.py").write_text("# template\n", encoding="utf-8")
    problems = tmp_path / "problems"
    problems.mkdir()
    return problems


def test_import_from_clipboard_text(tmp_path):
    problems = make_repo(tmp_path)
    assert importer.import_tasks(problems, text=CLIP) == 0
    d = problems / "zzz999" / "a"
    meta = json.loads((d / "problem.json").read_text(encoding="utf-8"))
    assert (meta["contest"], meta["task"], meta["time_limit"]) == ("zzz999", "a", 2.0)
    assert (d / "test" / "sample-2.out").read_text(encoding="utf-8") == "OK\n"


def test_import_from_html_keeps_main_py(tmp_path):
    problems = make_repo(tmp_path)
    assert importer.import_tasks(problems, FIXTURE) == 0
    assert (problems / "zzz999" / "ex" / "test" / "sample-1.in").exists()
    d = problems / "zzz999" / "a"
    assert (d / "main.py").read_text(encoding="utf-8") == "# template\n"

    (d / "main.py").write_text("print(1)\n", encoding="utf-8")
    assert importer.import_tasks(problems, FIXTURE) == 0
    assert (d / "main.py").read_text(encoding="utf-8") == "print(1)\n"


def test_import_bad_clipboard_fails(tmp_path):
    assert importer.import_tasks(make_repo(tmp_path), text="hello") == 1


def test_bookmarklet_url():
    url = cli.bookmarklet_url()
    assert url.startswith("javascript:")
    assert "/*" not in url and "%0A" not in url
