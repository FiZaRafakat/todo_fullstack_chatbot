# Research: MCP Server Implementation

**Feature**: 007-mcp-server
**Date**: 2026-02-10

## Research Tasks

1. **MCP SDK Python Integration** - How to use the Official MCP SDK with Python/FastAPI
2. **MCP Authentication Context** - How to pass user_id securely through MCP protocol
3. **Tool Definition Patterns** - MCP SDK tool schema requirements
4. **Error Handling** - MCP-compliant error response format
5. **Transport Options** - stdio vs SSE for MCP communication

---

## 1. MCP SDK Python Integration

### Decision: Use `mcp` Python package with FastAPI integration

### Rationale

The Official MCP SDK (`mcp` package) provides:
- `@mcp.tool()` decorator for defining tools
- Built-in parameter validation from type hints
- JSON-RPC 2.0 compliant protocol handling
- Support for both stdio and SSE transports

### Implementation Pattern

```python
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.types import Tool, TextContent

server = Server("task-mcp-server")

@server.tool()
async def add_task(title: str, description: str | None = None) -> str:
    """Add a new task to the user's todo list."""
    # user_id extracted from context, not parameters
    user_id = get_current_user_id()
    task = await create_task(user_id, title, description)
    return f"Created task: {task.title} (ID: {task.id})"
```

### Alternatives Considered

| Option | Rejected Because |
|--------|------------------|
| Custom JSON-RPC implementation | Duplicates SDK functionality, error-prone |
| REST-to-MCP wrapper | Adds unnecessary HTTP layer |
| Direct database access | Violates Tool-Driven principle |

---

## 2. MCP Authentication Context

### Decision: Context injection via dependency injection pattern

### Rationale

MCP protocol doesn't natively support authentication headers. Options:

1. **Session-based context**: Store user_id in server-side context per connection
2. **Message-level context**: Include user_id in request metadata
3. **Wrapper injection**: FastAPI injects user_id before MCP processing

### Chosen Approach: Context Manager Pattern

```python
from contextvars import ContextVar

current_user_id: ContextVar[str] = ContextVar("current_user_id")

class MCPToolContext:
    """Provides authenticated user context to MCP tools."""

    def __init__(self, user_id: str):
        self.user_id = user_id
        self._token = None

    def __enter__(self):
        self._token = current_user_id.set(self.user_id)
        return self

    def __exit__(self, *args):
        if self._token:
            current_user_id.reset(self._token)

# In tool implementation
def get_current_user_id() -> str:
    user_id = current_user_id.get(None)
    if not user_id:
        raise MCPError(code=-32001, message="Authentication required")
    return user_id
```

### Security Considerations

- User ID is NEVER accepted as a tool parameter
- Context is set by authenticated FastAPI route BEFORE MCP processing
- Each request gets isolated context via `contextvars`
- Tools cannot access other users' data

---

## 3. Tool Definition Patterns

### Decision: Use MCP SDK native tool decorator with typed parameters

### MCP Tool Schema Structure

```python
@server.tool()
async def add_task(
    title: Annotated[str, Field(description="Task title (1-200 chars)")],
    description: Annotated[str | None, Field(description="Optional description")] = None
) -> str:
    """Add a new task to the user's todo list.

    Use this when the user wants to create, add, or remember a new task.
    """
    ...
```

### Tool Definitions Summary

| Tool | Required Params | Optional Params | Returns |
|------|-----------------|-----------------|---------|
| `add_task` | title | description | Task object JSON |
| `list_tasks` | - | status | Array of tasks JSON |
| `complete_task` | task_id | - | Updated task JSON |
| `delete_task` | task_id | - | Confirmation JSON |
| `update_task` | task_id | title, description | Updated task JSON |

### Return Format

All tools return JSON-serialized responses:

```json
{
  "success": true,
  "data": { /* task or tasks array */ },
  "metadata": {
    "operation": "add_task",
    "timestamp": "2026-02-10T12:00:00Z"
  }
}
```

---

## 4. Error Handling

### Decision: MCP-compliant JSON-RPC 2.0 error codes

### Error Code Mapping

| HTTP Status | MCP Error Code | Description |
|-------------|----------------|-------------|
| 400 | -32602 | Invalid parameters |
| 401 | -32001 | Authentication required |
| 403 | -32003 | Forbidden (not owner) |
| 404 | -32002 | Resource not found |
| 500 | -32603 | Internal error |

### Implementation Pattern

```python
from mcp.types import MCPError

class TaskNotFoundError(MCPError):
    def __init__(self, task_id: int):
        super().__init__(
            code=-32002,
            message=f"Task not found: {task_id}"
        )

class AuthenticationRequiredError(MCPError):
    def __init__(self):
        super().__init__(
            code=-32001,
            message="Authentication required"
        )

class OwnershipError(MCPError):
    def __init__(self):
        super().__init__(
            code=-32003,
            message="You don't have permission to access this task"
        )
```

### Error Response Format

```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32002,
    "message": "Task not found: 42"
  },
  "id": "request-123"
}
```

---

## 5. Transport Options

### Decision: SSE (Server-Sent Events) transport for HTTP integration

### Rationale

| Transport | Pros | Cons |
|-----------|------|------|
| **stdio** | Simple, direct | Requires subprocess, not HTTP-friendly |
| **SSE** | HTTP-native, works with FastAPI | Slightly more complex |

SSE transport chosen because:
1. Integrates naturally with FastAPI
2. Works over HTTP (web-native)
3. Cohere agent can call via standard HTTP
4. Supports async operations

### Integration Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Application                        │
├─────────────────────────────────────────────────────────────────┤
│  /api/chat              →  Cohere Agent Runner                  │
│  /api/mcp               →  MCP Server (SSE transport)           │
│  /api/tasks/*           →  Existing REST endpoints              │
└─────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                      MCP Server Instance                        │
├─────────────────────────────────────────────────────────────────┤
│  @tool add_task                                                 │
│  @tool list_tasks                                               │
│  @tool complete_task    →    Database Operations                │
│  @tool delete_task                                              │
│  @tool update_task                                              │
└─────────────────────────────────────────────────────────────────┘
```

---

## Key Decisions Summary

| Area | Decision | Rationale |
|------|----------|-----------|
| SDK | Official MCP SDK (`mcp` package) | Constitution mandate |
| Auth | Context injection via contextvars | Secure, isolated per-request |
| Transport | SSE | HTTP-native, FastAPI compatible |
| Errors | JSON-RPC 2.0 codes | MCP protocol compliance |
| Tools | 5 task tools, no user_id param | Security by design |

---

## Dependencies to Install

```txt
mcp>=1.0.0
sse-starlette>=2.0.0
```

---

## Resolved Clarifications

1. ✅ MCP SDK integration pattern confirmed
2. ✅ Authentication context approach defined
3. ✅ Error code mapping established
4. ✅ Transport decision made (SSE)
5. ✅ Tool schema patterns documented
