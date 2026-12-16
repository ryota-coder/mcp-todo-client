"""外部APIから Todo を1件取得する MCP Server（MVP）"""

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

API_BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT_SECONDS = 5.0

mcp = MCPServer("todo-client")


@mcp.tool()
async def get_todo(todo_id: int) -> dict:
    """Todo の ID を受け取り、外部APIから Todo を1件取得して返す。"""
    # 入力エラー: HTTP を呼ぶ前に弾く
    if todo_id < 1:
        raise ToolError(f"todo_id は1以上の整数で指定してください（受け取った値: {todo_id}）")

    url = f"{API_BASE_URL}/todos/{todo_id}"

    # 通信エラー: レスポンス自体が返ってこないケース
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
            response = await client.get(url, headers={"Accept": "application/json"})
    except httpx.TimeoutException:
        raise ToolError(f"外部APIが{TIMEOUT_SECONDS}秒以内に応答しませんでした: {url}")
    except httpx.RequestError as e:
        raise ToolError(f"外部APIに接続できませんでした: {url}（{type(e).__name__}）")

    # 応答エラー: レスポンスは返ったが成功ではないケース
    if response.status_code == 404:
        raise ToolError(f"ID={todo_id} の Todo は見つかりませんでした")
    if response.status_code != 200:
        raise ToolError(f"外部APIがエラーを返しました: HTTP {response.status_code}")

    try:
        return response.json()
    except ValueError:
        raise ToolError("外部APIのレスポンスが JSON ではありませんでした")


if __name__ == "__main__":
    mcp.run()  # stdio で起動
