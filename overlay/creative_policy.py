# SPDX-License-Identifier: AGPL-3.0-only
"""Application feature policy, not a security sandbox.

Use segment boundaries so e.g. /api/training-other is not accidentally denied.
Shared model loaders, media APIs, account settings and auth remain upstream.
"""
from starlette.responses import JSONResponse

DISABLED_PREFIXES = (
    "/api/train",
    "/api/data-recipe",
    "/api/export",
    "/api/inference/chat/completions",
    "/api/inference/chat-runs",
    "/api/inference/tool-tasks",
    "/api/chat/research-runs",
    "/api/computer-use",
    "/api/browser",
    "/api/rag",
    "/api/scheduled-tasks",
    "/api/mcp/agent-apps",
    "/api/characters",
    "/v1/chat/completions",
    "/v1/completions",
    "/v1/responses",
    "/v1/messages",
    "/v1/fine_tuning",
    "/v1/embeddings",
    "/api/inference/embeddings",
    "/mcp",
)
DISABLED_WRITE_PATHS = (
    "/api/llama/update",
)

def matches(path: str, prefix: str) -> bool:
    return path == prefix or path.startswith(prefix + "/")

def disabled(path: str, method: str = "GET") -> bool:
    if any(matches(path, prefix) for prefix in DISABLED_PREFIXES):
        return True
    return method not in {"GET", "HEAD", "OPTIONS"} and any(
        matches(path, prefix) for prefix in DISABLED_WRITE_PATHS
    )

class CreativePolicy:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] in {"http", "websocket"} and disabled(
            scope.get("path", ""), scope.get("method", "GET")
        ):
            if scope["type"] == "websocket":
                await send({"type": "websocket.close", "code": 1008})
                return
            response = JSONResponse(
                status_code=404, content={"detail": "Not available in Unsloth Creative"}
            )
            await response(scope, receive, send)
            return
        await self.app(scope, receive, send)
