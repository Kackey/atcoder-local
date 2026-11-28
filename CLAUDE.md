# atcoder-local

AtCoderの問題をローカルのVSCodeで解くための非公式ツール（paiza-local の AtCoder 版）。
仕様の詳細は @docs/spec.md と @docs/tool-spec.md を参照。

## 基本ルール
- 問題は problems/<コンテスト名>/<問題記号>/ に作る（例: problems/abc300/a/）
- 解答は main.py、テストケースは test/sample-N.in と test/sample-N.out（oj互換）
- テスト実行: VSCodeタスク「atcoder: test」（中身は python3 -m atctool test、PYTHONPATH=tool/src）
- デバッグ実行: launch.json「atcoder: debug」（中身は python3 -m atctool debug <選んだ.in>。テストケースは Command Variable 拡張のクイックピックで選ぶ）
- 制限時間は problem.json の time_limit（問題ページの実行時間制限）を使う
- ツールは標準ライブラリのみ・Python 3.9 以上で動くこと（インストール不要を維持する）
- 出力比較は各行の末尾空白と末尾の空行を無視する

## 公開・コミットのルール
- このリポジトリは公開リポジトリ
- problems/、tool/tests/fixtures/local/ は公開しない（gitignore済み）。コミットに含めない
- ツールからAtCoderのサーバーへ自動アクセスしない（問題の取り込みはブラウザのブックマークレット経由）
- README は日本語（README.md）と英語（README.en.md）の2つ。片方を変更したら、もう片方も同じ内容に更新する
- README 以外のドキュメントは日本語で書く
- ツールが表示するメッセージ（CLIの出力・ヘルプ・エラー、ブックマークレットのアラート）は英語で書く（海外のユーザーも対象のため）。コード中のコメントは日本語でよい
- コミットメッセージは日本語で書く
- 意味のある単位でコミットする
