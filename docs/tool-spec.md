# ツール atctool 仕様

## 呼び出し方
- インストール不要。`PYTHONPATH=tool/src python3 -m atctool <コマンド>` で動く（VSCodeタスクはこの形）
- `pip install -e tool` すると `atc <コマンド>` としても使える
- 対応バージョン: Python 3.9 以上。標準ライブラリのみ使用
- AtCoderのサーバーには一切アクセスしない

## コマンド
| コマンド | 実行場所 | 動作 |
| --- | --- | --- |
| `import [--dir 出力先] [--html ファイル]` | リポジトリ直下（VSCodeタスクは `--dir problems`） | クリップボード（またはHTML）から問題フォルダを作成 |
| `test [--timeout 秒]` | 問題フォルダ | `test/` 内の全ケースで `main.py` を実行し、結果を表示 |
| `debug <.inファイル>` | どこでも（VSCodeのデバッガ「atcoder: debug」から起動） | 1つのケースを標準入力にして `main.py` を同じプロセスで実行し、判定を表示 |
| `bookmarklet` | どこでも | ブックマークに登録する `javascript:` のURLを表示 |

## ブックマークレット（tool/bookmarklet.js）
- 対象: 1問のページ（`/contests/<コンテスト名>/tasks/<問題ID>`）と印刷用ページ（`/contests/<コンテスト名>/tasks_print`）
- ページ内の各 `#task-statement` を1問として扱う
  - 問題名: 同じ親要素の `span.h2` の1行目（「解説」リンクなどは除く）。なければ `<title>`
  - 制限時間: 直前の要素にある「実行時間制限: N sec」（英語表示では「Time Limit: N sec」）
  - 入出力例: `.lang-ja` の中の `h3`「入力例 N」「出力例 N」と、同じ `section` の `pre`。見出しの「Copy」ボタンの文字は除く。`.lang-ja` に入出力例がなければ `.lang-en` の「Sample Input N」「Sample Output N」
- コンテスト名: URL の `/contests/<コンテスト名>/`
- `{"source": "atcoder-local", "url", "contest", "tasks": [{"title", "time_limit", "samples": [{"title", "body"}]}]}` のJSONをクリップボードにコピーする

## import
- 読み込み元: クリップボード（`pbpaste` → `wl-paste` → `xclip` → PowerShell の順に試す）。`--html` を付けるとブラウザで保存したHTMLから読む（コンテスト名は保存元URLから取る）
- 問題記号: 問題名「A - …」「Ex - …」の先頭部分を小文字にしたもの
- フォルダ: `<出力先>/<コンテスト名>/<問題記号>/`
- 入出力例: 番号で入力と出力を対応づける。末尾の空行を取り除き、最後に改行を1つ付ける
- 書き出し: `test/sample-N.in` / `sample-N.out`、`templates/main.py` のコピー、`problem.json`（URL・コンテスト名・問題記号・問題名・制限時間・件数・取り込み日時）
- 既存フォルダの場合: テストケースと `problem.json` だけ更新し、`main.py` は上書きしない

## test
- 対象: カレントディレクトリの `test/*.in`。対応する `.out` がないケースは実行のみ行い結果を表示する
- 実行: `python3 main.py` に `.in` を標準入力で渡す
- 比較: 各行の末尾空白を除去し、末尾の空行を除いたうえで完全一致
- 制限時間: `--timeout` → `problem.json` の `time_limit` → 2秒 の順に決める
- 判定: AC / WA / RE / TLE。WA時は期待値と実際の出力の差分、RE時は標準エラー出力を表示
- 終了コード: 全ケースACなら 0、それ以外は 1

## debug
- 用途: VSCodeのデバッガで `main.py` をステップ実行する（launch.json「atcoder: debug」から起動）。ターミナルから直接使ってもよい
- 対象: 引数の `.in` の2階層上の `main.py`（`<問題フォルダ>/test/sample-N.in` → `<問題フォルダ>/main.py`）。`.in` や `main.py` がなければエラー
- 標準入力: `sys.stdin` を `.in` に差し替え、`os.dup2` でファイル記述子0も差し替える。`input()`、`sys.stdin`、`sys.stdin.buffer`、`open(0)` のどれで読んでも動く
- 実行: `runpy.run_path(main.py, run_name="__main__")` で同じプロセス内で実行する（ブレークポイントで止まるようにするため）。カレントディレクトリは問題フォルダ
- 出力: `sys.stdout`（`sys.stdout.buffer` を含む）を、画面に書きつつ記録するラッパーに差し替え、記録した出力で判定する
- 判定: `.out` と比較（ルールは `test` と同じ）。`.out` がなければ RUN。`sys.exit()` / `sys.exit(0)` は通常終了、それ以外の終了コードは RE
- 例外: RE と表示したあと例外を投げ直す（デバッガが例外の起きた行で止まるようにするため）
- 制限時間: デバッグ中は計らない（TLE判定なし）
- 終了コード: AC なら 0、それ以外は 1
