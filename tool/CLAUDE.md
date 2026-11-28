# ツール開発のルール

- 変更したら `python -m pytest tool/tests` を実行して通ることを確認する
- ツールからAtCoderのサーバーへアクセスする処理は作らない。抽出処理の確認は fixtures のHTMLで行う
- ブックマークレット（tool/bookmarklet.js）はES5相当で書き、文末のセミコロンを省略しない（1行に変換するため）
- 実ページの保存HTMLは tests/fixtures/local/ に置く（gitignore済み・公開しない）
- 公開する fixtures は構造だけを再現したダミーHTMLにし、AtCoderの問題文や入出力例を含めない
- 外部ライブラリは必要最小限にする
- ユーザーに表示するメッセージ（print、例外のメッセージ、argparse のヘルプ、alert）は英語で書く
