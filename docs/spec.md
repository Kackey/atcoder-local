# atcoder-local 全体仕様

## 目的
- AtCoderの問題をローカルのVSCodeで解き、問題単位でテストを実行する
- paiza-local（https://github.com/Kackey/paiza-local）と同等の仕様を AtCoder 向けにしたもの
- 取り込みは、ブラウザで開いた問題ページからブックマークレットで行う（ツールはAtCoderのサーバーにアクセスしない）
- インストール不要（Python 3.9 以上・標準ライブラリのみ）

## paiza-local との違い
| 項目 | paiza-local | atcoder-local |
| --- | --- | --- |
| 取り込み単位 | 1問 | 1問、またはコンテスト全問（印刷用ページ） |
| フォルダ構成 | `problems/C174_文字列の比較/` | `problems/abc300/a/` |
| 制限時間 | 既定2秒 | 問題ページの「実行時間制限」を使う |
| ページの言語 | 日本語のみ | 日本語・英語が同じページにある。日本語の入出力例を使い、なければ英語 |
| ツールのモジュール名 | `pztool` | `atctool` |

## スコープ
対象:
- ブックマークレットによる入出力例の取り込みとテストケースファイル化（1問・コンテスト全問）
- 1問題分のテスト実行と結果表示
- VSCodeのデバッガでのステップ実行（テストケースを選んで標準入力に渡す）
- VSCodeタスクからの実行

対象外:
- 全問題の一括テスト
- AtCoderへの提出
- AtCoderのサーバーへの自動アクセス
- 小数誤差の許容、答えが複数ある問題の判定（将来検討）

## ディレクトリ構成
```
atcoder-local/
├── CLAUDE.md            Claudeへの入口
├── README.md            公開用の説明（日本語）
├── LICENSE              MIT
├── docs/                仕様書
├── tool/                ツール（Pythonパッケージ atctool）
│   ├── CLAUDE.md        ツール開発専用ルール
│   ├── bookmarklet.js   ブックマークレットのソース
│   ├── src/atctool/     cli / importer / parse / runner
│   └── tests/           ツール自体のテスト（fixtures は架空のダミーHTML）
├── problems/            問題ごとの作業フォルダ（gitignore・非公開）
│   └── <コンテスト名>/<問題記号>/
│       ├── main.py
│       ├── problem.json
│       └── test/sample-N.in, sample-N.out
├── templates/main.py    解答の雛形（初期状態は空）
└── .vscode/             VSCodeのタスク（tasks.json）・デバッグ構成（launch.json）・推奨拡張機能（extensions.json）
```

## VSCode連携
- `atcoder: import` … クリップボードの内容から `problems/` に問題フォルダを作る
- `atcoder: test` … いま開いているファイルのフォルダ（`${fileDirname}`）でテストを実行する。既定のテストタスク
- `atcoder: bookmarklet` … ブックマークに登録する `javascript:` のURLを表示する
- デバッグ構成 `atcoder: debug`（launch.json）… `main.py` を開いた状態で起動すると、`test/` の `.in` をクイックピックで選び、それを標準入力にしてデバッグ実行する。終了後に `.out` と比べて判定を表示する。ファイルの選択には拡張機能 Command Variable（rioj7.command-variable）を使う

## 公開方針
- 公開するのはツール、テンプレート、ドキュメント、VSCode設定のみ
- `problems/`（問題の入出力例・解答）は公開しない。解答は別の private リポジトリで管理する
- 実ページの保存HTMLは `tool/tests/fixtures/local/` に置き公開しない。公開用のテストには構造だけを再現した架空のダミーHTMLを使う
