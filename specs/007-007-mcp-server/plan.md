# Implementation Plan: MCP Server

**Branch**: `007-007-mcp-server` | **Date**: 2026-02-10 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/007-007-mcp-server/spec.md`

## Summary

Implement an MCP (Model Context Protocol) server using the Official MCP SDK that exposes 5 task management tools (`add_task`, `list_tasks`, `complete_task`, `delete_task`, `update_task`) for the Cohere AI agent. The server follows stateless architecture, extracts user identity from JWT authentication context (never from parameters), and enforces user isolation on all operations.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: MCP SDK (`mcp`), FastAPI, SQLModel, sse-starlette
**Storage**: Neon Serverless PostgreSQL (via existing Task model)
**Testing**: pytest with mocked database sessions
**Target Platform**: Linux server (backend extension)
**Project Type**: web (backend API extension)
**Performance Goals**: <500ms response time per tool call
**Constraints**: Stateless execution, user isolation, no user_id in parameters
**Scale/Scope**: Handles all task operations for Cohere agent

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Status | Notes |
|-----------|------------|--------|-------|
| I. Agent-First | Backend is routing layer only | ✅ PASS | MCP server routes to DB, no business logic |
| II. Stateless | No server-held session state | ✅ PASS | Context via contextvars per request |
| III. Tool-Driven | Mutations via MCP tools only | ✅ PASS | All operations via @server.tool() |
| IV. Spec-Driven | Implementation traces to spec | ✅ PASS | All tools map to spec FR-001 to FR-005 |
| V. Separation | Layers independently reviewable | ✅ PASS | MCP module separate from agent/routing |

### Technology Compliance

**MCP SDK**: Constitution mandates Official MCP SDK → ✅ Using `mcp` package
**Database**: Constitution mandates Neon PostgreSQL → ✅ Using existing SQLModel
**Auth**: Constitution mandates Better Auth → ✅ JWT from existing auth layer

## Project Structure

### Documentation (this feature)

```text
specs/007-007-mcp-server/
├── plan.md              # This file
├── research.md          # Phase 0 output ✅
├── data-model.md        # Phase 1 output ✅
├── quickstart.md        # Phase 1 output ✅
├── contracts/           # Phase 1 output ✅
│   └── mcp-tools.yaml   # MCP tool schemas
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── mcp/                      # NEW: MCP module
│   │   ├── __init__.py           # Module exports
│   │   ├── server.py             # MCP server instance and tool definitions
│   │   ├── context.py            # Auth context management (contextvars)
│   │   ├── errors.py             # MCP error types
│   │   └── operations.py         # Database operations for tools
│   ├── api/
│   │   └── routes/
│   │       └── mcp.py            # NEW: FastAPI route for MCP
│   ├── agent/
│   │   └── tools.py              # MODIFY: Update to use MCP server
│   ├── models/
│   │   └── task.py               # EXISTING: No changes needed
│   └── auth/
│       └── jwt_handler.py        # EXISTING: No changes needed
└── tests/
    └── unit/
        └── test_mcp_tools.py     # NEW: MCP tool unit tests
```

**Structure Decision**: Extending existing backend with new `app/mcp/` module. This follows the Separation of Concerns principle by isolating MCP-specific code from agent and routing layers.

## Complexity Tracking

> No constitution violations - no complexity justification needed.

| Area | Approach | Rationale |
|------|----------|-----------|
| Auth Context | contextvars | Standard Python pattern for request-scoped state |
| Transport | SSE | HTTP-native, integrates with FastAPI |
| Tool Implementation | Direct DB access | Tools ARE the execution layer per Constitution III |

---

## Phase 0: Research Summary

See [research.md](./research.md) for detailed findings.

### Key Decisions

| Area | Decision | Rationale |
|------|----------|-----------|
| SDK | Official MCP SDK (`mcp` package) | Constitution mandate |
| Auth | Context injection via contextvars | Secure, isolated per-request |
| Transport | SSE (Server-Sent Events) | HTTP-native, FastAPI compatible |
| Errors | JSON-RPC 2.0 error codes | MCP protocol compliance |
| Tools | 5 task tools, no user_id param | Security by design |

### Dependencies

```txt
mcp>=1.0.0
sse-starlette>=2.0.0
```

---

## Phase 1: Design Summary

See [data-model.md](./data-model.md) and [contracts/](./contracts/) for details.

### MCP Tool Definitions

| Tool | Parameters | Returns | Security |
|------|------------|---------|----------|
| `add_task` | title, description? | Task object | user_id from context |
| `list_tasks` | status? | Task array | user isolation |
| `complete_task` | task_id | Updated task | ownership check |
| `delete_task` | task_id | Confirmation | ownership check |
| `update_task` | task_id, title?, description? | Updated task | ownership check |

### Error Code Mapping

| Scenario | MCP Error Code | HTTP Equivalent |
|----------|----------------|-----------------|
| No auth context | -32001 | 401 |
| Task not found | -32002 | 404 |
| Not owner | -32003 | 403 |
| Invalid params | -32602 | 400 |
| Server error | -32603 | 500 |

### Component Architecture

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
│                      MCP Server Module                          │
├─────────────────────────────────────────────────────────────────┤
│  context.py      →  Auth context (contextvars)                  │
│  server.py       →  MCP server + @tool definitions              │
│  operations.py   →  Database CRUD operations                    │
│  errors.py       →  MCP error types                             │
└─────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Database (Tasks Table)                     │
│                      [user_id isolation]                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Risk Analysis

| Risk | Impact | Mitigation |
|------|--------|------------|
| MCP SDK API changes | Breaking changes | Pin version, monitor releases |
| Context leakage | Security breach | Use contextvars, test isolation |
| Database errors | Tool failures | Return MCP-compliant errors |

---

## Acceptance Criteria

- [ ] MCP server responds to `tools/list` request with 5 tools
- [ ] `add_task` creates task for authenticated user only
- [ ] `list_tasks` returns only authenticated user's tasks
- [ ] `complete_task` marks task completed (ownership verified)
- [ ] `delete_task` removes task (ownership verified)
- [ ] `update_task` modifies task fields (ownership verified)
- [ ] No cross-user data access possible
- [ ] Errors return MCP-compliant JSON-RPC codes
- [ ] Cohere agent integrates with MCP server successfully

---

## Next Steps

1. Run `/sp.tasks` to generate implementation tasks
2. Implement MCP module (`backend/app/mcp/`)
3. Add FastAPI route for MCP endpoint
4. Update Cohere agent to use MCP server
5. Write unit tests for all tools
