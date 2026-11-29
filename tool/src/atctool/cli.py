from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import debugger, importer, runner


BOOKMARKLET_JS = Path(__file__).resolve().parents[2] / "bookmarklet.js"


def bookmarklet_url() -> str:
    """Strip comments and newlines from bookmarklet.js and turn it into a javascript: URL."""
    import re
    from urllib.parse import quote

    code = BOOKMARKLET_JS.read_text(encoding="utf-8")
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    code = " ".join(line.strip() for line in code.splitlines() if line.strip())
    return "javascript:" + quote(code, safe="(){}[];,.=!'+&|:<>?/")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="atc", description="An unofficial tool for solving AtCoder problems locally")
    sub = parser.add_subparsers(dest="command", required=True)

    p_test = sub.add_parser("test", help="test the problem in the current directory")
    p_test.add_argument("--timeout", type=float, default=None, help="time limit per case in seconds (default: time_limit in problem.json)")

    p_imp = sub.add_parser("import", help="import problems copied with the bookmarklet (one problem or a whole contest)")
    p_imp.add_argument("--dir", type=Path, default=Path("."), help="where to create problem folders (created if missing)")
    p_imp.add_argument("--html", type=Path, help="read from an HTML file saved in the browser instead of the clipboard")

    p_dbg = sub.add_parser("debug", help="run main.py in this process with one test case as stdin (for the debugger)")
    p_dbg.add_argument("input", type=Path, help="the .in file of the test case (e.g. test/sample-1.in)")

    sub.add_parser("bookmarklet", help="print the javascript: URL to register as a bookmark")

    args = parser.parse_args(argv)

    if args.command == "test":
        return runner.run_tests(Path.cwd(), timeout=args.timeout)
    if args.command == "import":
        base = (Path.cwd() / args.dir).resolve()
        base.mkdir(parents=True, exist_ok=True)
        return importer.import_tasks(base, args.html)
    if args.command == "debug":
        return debugger.run_debug(args.input)
    if args.command == "bookmarklet":
        print(bookmarklet_url())
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
