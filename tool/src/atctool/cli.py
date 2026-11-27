from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import importer, runner


BOOKMARKLET_JS = Path(__file__).resolve().parents[2] / "bookmarklet.js"


def bookmarklet_url() -> str:
    """bookmarklet.js からコメントと改行を取り除き、javascript: のURLにする。"""
    import re
    from urllib.parse import quote

    code = BOOKMARKLET_JS.read_text(encoding="utf-8")
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    code = " ".join(line.strip() for line in code.splitlines() if line.strip())
    return "javascript:" + quote(code, safe="(){}[];,.=!'+&|:<>?/")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="atc", description="AtCoderの問題をローカルで解くための非公式ツール")
    sub = parser.add_subparsers(dest="command", required=True)

    p_test = sub.add_parser("test", help="カレントディレクトリの問題をテストする")
    p_test.add_argument("--timeout", type=float, default=None, help="1ケースあたりの制限時間（秒）。省略時は problem.json の実行時間制限")

    p_imp = sub.add_parser("import", help="ブックマークレットでコピーした問題（1問またはコンテスト全問）を取り込む")
    p_imp.add_argument("--dir", type=Path, default=Path("."), help="問題フォルダを作る場所（なければ作成）")
    p_imp.add_argument("--html", type=Path, help="クリップボードの代わりに、ブラウザで保存したHTMLから読み込む")

    sub.add_parser("bookmarklet", help="ブックマークに登録する javascript: のURLを表示する")

    args = parser.parse_args(argv)

    if args.command == "test":
        return runner.run_tests(Path.cwd(), timeout=args.timeout)
    if args.command == "import":
        base = (Path.cwd() / args.dir).resolve()
        base.mkdir(parents=True, exist_ok=True)
        return importer.import_tasks(base, args.html)
    if args.command == "bookmarklet":
        print(bookmarklet_url())
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
