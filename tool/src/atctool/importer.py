"""import: create a folder per problem and write out the sample cases and the template."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from .parse import Task, parse_clipboard, parse_html

_UNSAFE = re.compile(r'[\\/:*?"<>|\s]+')


def safe_dir_name(name: str) -> str:
    return _UNSAFE.sub("_", name).strip("_")


def find_template(start: Path) -> Path | None:
    for d in [start, *start.parents]:
        t = d / "templates" / "main.py"
        if t.is_file():
            return t
    return None


def write_task(task: Task, base: Path, url: str) -> Path:
    task_dir = base / safe_dir_name(task.contest) / safe_dir_name(task.letter)
    existed = task_dir.exists()
    test_dir = task_dir / "test"
    test_dir.mkdir(parents=True, exist_ok=True)

    for old in list(test_dir.glob("sample-*.in")) + list(test_dir.glob("sample-*.out")):
        old.unlink()
    for i, (inp, out) in enumerate(task.samples, start=1):
        (test_dir / f"sample-{i}.in").write_text(inp, encoding="utf-8")
        (test_dir / f"sample-{i}.out").write_text(out, encoding="utf-8")

    main_py = task_dir / "main.py"
    if not main_py.exists():
        template = find_template(base)
        if template:
            shutil.copyfile(template, main_py)
        else:
            main_py.write_text("", encoding="utf-8")

    meta = {
        "url": url,
        "contest": task.contest,
        "task": task.letter,
        "name": task.name,
        "time_limit": task.time_limit,
        "samples": len(task.samples),
        "imported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    (task_dir / "problem.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    action = "updated test cases (main.py left as is)" if existed else "created"
    print(f"{task.contest}/{task.letter} {task.name}: {len(task.samples)} samples, {action}")
    return task_dir


def read_clipboard() -> str:
    env = {**os.environ, "LANG": "en_US.UTF-8"}
    commands = [["pbpaste"], ["wl-paste", "--no-newline"], ["xclip", "-selection", "clipboard", "-o"],
                ["powershell.exe", "-NoProfile", "-Command", "Get-Clipboard -Raw"]]
    for cmd in commands:
        try:
            out = subprocess.run(cmd, capture_output=True, env=env, check=True)
        except (OSError, subprocess.CalledProcessError):
            continue
        return out.stdout.decode("utf-8", errors="replace")
    raise OSError("could not read the clipboard")


def import_tasks(base: Path, html_file: Path | None = None, text: str | None = None) -> int:
    try:
        if html_file:
            tasks, url = parse_html(html_file.read_text(encoding="utf-8", errors="replace"))
        else:
            tasks, url = parse_clipboard(text if text is not None else read_clipboard())
    except (ValueError, OSError) as e:
        print(f"Import failed: {e}", file=sys.stderr)
        if not html_file:
            print("Open the problem page in your browser, run the bookmarklet, and try again.", file=sys.stderr)
        return 1
    for task in tasks:
        write_task(task, base, url)
    return 0
