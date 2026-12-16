# mcp-todo-client

外部API（[JSONPlaceholder](https://jsonplaceholder.typicode.com)）から Todo を1件取得する MCP Server の MVP。

GitHub リポジトリ: https://github.com/ryota-coder/mcp-todo-client

## Project 6 の目的

MCP Tool から Python 経由で外部 Web API を呼び出し、その結果を Claude Code に返す流れを最小構成で体験すること。
正常系だけでなく、存在しない ID や通信失敗などの異常系を、Claude が理解できるエラーメッセージとして返せることも確認する。

## 処理フロー

```
Claude Code
   │  get_todo(todo_id=1) を呼び出し
   ▼
MCP Tool（server.py の get_todo）
   │  入力チェック（todo_id >= 1）
   ▼
Python（httpx.AsyncClient）
   │  HTTP GET https://jsonplaceholder.typicode.com/todos/{id}
   ▼
外部API（JSONPlaceholder）
   │  ステータスコード + JSON を返す
   ▼
結果返却
   ├ 200 → JSON を dict にして Claude Code へ返す
   └ 404 / その他 / 通信失敗 → ToolError としてメッセージを返す
```

## 動作確認

### 正常系：ID 1 の Todo を取得できた

`get_todo(todo_id=1)` の結果：

```json
{
  "userId": 1,
  "id": 1,
  "title": "delectus aut autem",
  "completed": false
}
```

### 異常系：ID 99999 で「見つからない」エラーを確認できた

`get_todo(todo_id=99999)` の結果：

```
Error executing tool get_todo: ID=99999 の Todo は見つかりませんでした
```

外部API が HTTP 404 を返し、それを ToolError に変換して Claude Code に伝えられることを確認した。

## 今回学んだこと

### HTTP GET

- データを「取得する」ためのリクエスト。URL にリソースの場所と ID を含める（`/todos/1`）。
- `Accept: application/json` ヘッダーで、JSON で返してほしいことをサーバーに伝える。

### JSON

- 外部API のレスポンス本文は JSON 形式のテキスト。
- `response.json()` で Python の dict に変換し、そのまま MCP Tool の戻り値にできる。
- JSON でない本文が返ると `ValueError` になるため、これも例外として扱う。

### ステータスコード

| コード | 意味 | このツールでの扱い |
|---|---|---|
| 200 | 成功 | JSON を返す |
| 404 | リソースが存在しない | 「見つかりませんでした」エラー |
| それ以外 | サーバー側のエラーなど | `HTTP {コード}` を含むエラー |

レスポンスが返ってきても成功とは限らないので、本文を読む前にステータスコードを確認する。

### 例外処理

エラーを発生する段階ごとに分けて扱う：

1. **入力エラー**：`todo_id < 1` は HTTP を呼ぶ前に弾く。
2. **通信エラー**：`httpx.TimeoutException`（タイムアウト）や `httpx.RequestError`（接続失敗）で、レスポンス自体が返ってこないケース。
3. **応答エラー**：レスポンスは返ったがステータスコードが 200 以外のケース。

どの場合も `ToolError` に分かりやすい日本語メッセージを入れて送出し、Claude Code 側で原因が分かるようにしている。

## セットアップ

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
python server.py  # stdio で起動
```
