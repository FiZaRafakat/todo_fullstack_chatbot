# Quickstart: MCP Server

**Feature**: 007-mcp-server
**Date**: 2026-02-10

## Prerequisites

- Python 3.11+
- Existing backend running (`backend/`)
- Database configured (Neon PostgreSQL)
- JWT authentication working

## Installation

```bash
cd backend
pip install mcp sse-starlette
```

## Directory Structure

```
backend/
├── app/
│   ├── mcp/
│   │   ├── __init__.py       # MCP module exports
│   │   ├── server.py         # MCP server instance and tools
│   │   ├── context.py        # Auth context management
│   │   └── errors.py         # MCP error types
│   └── api/
│       └── routes/
│           └── mcp.py        # FastAPI route for MCP
```

## Quick Implementation

### 1. Create MCP Context Manager

```python
# backend/app/mcp/context.py
from contextvars import ContextVar

current_user_id: ContextVar[str] = ContextVar("current_user_id")

def get_current_user_id() -> str:
    """Get authenticated user ID from context."""
    user_id = current_user_id.get(None)
    if not user_id:
        from app.mcp.errors import AuthenticationRequiredError
        raise AuthenticationRequiredError()
    return user_id

class MCPToolContext:
    """Context manager for authenticated tool execution."""

    def __init__(self, user_id: str):
        self.user_id = user_id
        self._token = None

    def __enter__(self):
        self._token = current_user_id.set(self.user_id)
        return self

    def __exit__(self, *args):
        if self._token:
            current_user_id.reset(self._token)
```

### 2. Define MCP Tools

```python
# backend/app/mcp/server.py
from mcp.server import Server
from app.mcp.context import get_current_user_id
from app.database import get_db_session
from app.models.task import Task

server = Server("task-mcp-server")

@server.tool()
async def add_task(title: str, description: str | None = None) -> str:
    """Add a new task to the user's todo list."""
    user_id = get_current_user_id()

    async with get_db_session() as db:
        task = Task(user_id=user_id, title=title, description=description)
        db.add(task)
        await db.commit()
        await db.refresh(task)

    return json.dumps({
        "success": True,
        "data": {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed
        }
    })

@server.tool()
async def list_tasks(status: str = "all") -> str:
    """List user's tasks with optional status filter."""
    user_id = get_current_user_id()

    async with get_db_session() as db:
        query = select(Task).where(Task.user_id == user_id)

        if status == "pending":
            query = query.where(Task.completed == False)
        elif status == "completed":
            query = query.where(Task.completed == True)

        result = await db.execute(query)
        tasks = result.scalars().all()

    return json.dumps({
        "success": True,
        "data": {
            "tasks": [task.dict() for task in tasks],
            "total": len(tasks),
            "filter_applied": status
        }
    })

# ... complete_task, delete_task, update_task similarly
```

### 3. Create FastAPI Route

```python
# backend/app/api/routes/mcp.py
from fastapi import APIRouter, Depends
from sse_starlette.sse import EventSourceResponse
from app.auth.dependencies import get_current_user
from app.mcp.server import server
from app.mcp.context import MCPToolContext

router = APIRouter(prefix="/api/mcp", tags=["mcp"])

@router.get("")
async def mcp_sse_endpoint(user_id: str = Depends(get_current_user)):
    """MCP Server-Sent Events endpoint."""

    async def event_generator():
        with MCPToolContext(user_id):
            async for event in server.run_sse():
                yield event

    return EventSourceResponse(event_generator())

@router.post("")
async def mcp_post_endpoint(
    request: dict,
    user_id: str = Depends(get_current_user)
):
    """MCP JSON-RPC endpoint."""
    with MCPToolContext(user_id):
        response = await server.handle_request(request)
    return response
```

## Testing

### Test Add Task

```bash
curl -X POST http://localhost:8000/api/mcp \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "tools/call",
    "params": {
      "name": "add_task",
      "arguments": {
        "title": "Test task",
        "description": "Created via MCP"
      }
    },
    "id": "1"
  }'
```

### Test List Tasks

```bash
curl -X POST http://localhost:8000/api/mcp \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "tools/call",
    "params": {
      "name": "list_tasks",
      "arguments": {
        "status": "pending"
      }
    },
    "id": "2"
  }'
```

## Integration with Cohere Agent

Update `backend/app/agent/tools.py` to use MCP server instead of HTTP calls:

```python
from app.mcp.server import server
from app.mcp.context import MCPToolContext

class MCPToolExecutor:
    def __init__(self, user_id: str):
        self.user_id = user_id

    async def execute_tool(self, tool_name: str, arguments: dict) -> ToolResult:
        with MCPToolContext(self.user_id):
            result = await server.call_tool(tool_name, arguments)
        return ToolResult(success=True, data=result)
```

## Environment Variables

```bash
# No new environment variables required
# Uses existing database and auth configuration
```

## Verification Checklist

- [ ] MCP server responds to tool/list request
- [ ] add_task creates task for authenticated user
- [ ] list_tasks returns only user's tasks
- [ ] complete_task marks task completed
- [ ] delete_task removes task
- [ ] update_task modifies task fields
- [ ] Errors return MCP-compliant codes
- [ ] No cross-user data access possible
