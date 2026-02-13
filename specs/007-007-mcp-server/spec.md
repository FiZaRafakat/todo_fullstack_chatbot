# Feature Specification: MCP Server

**Feature Branch**: `007-mcp-server`
**Created**: 2026-02-10
**Status**: Draft
**Input**: User description: "MCP server exposing task management tools for AI agent using Official MCP SDK with secure JWT-based user authentication"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Add Task via MCP Tool (Priority: P1)

As an AI agent, I need to create tasks for users so that I can fulfill natural language requests to add todos.

**Why this priority**: Core CRUD operation - without adding tasks, no task management is possible.

**Independent Test**: Invoke `add_task` tool with title parameter and verify a task is created in the database for the authenticated user.

**Acceptance Scenarios**:

1. **Given** an authenticated agent context with valid user_id, **When** `add_task` is invoked with title "Buy groceries", **Then** a new task is created with that title for the user and returns the task object with id.
2. **Given** an authenticated agent context, **When** `add_task` is invoked with title and description, **Then** both fields are persisted correctly.
3. **Given** no authentication context, **When** `add_task` is invoked, **Then** an MCP-compliant error is returned indicating authentication required.

---

### User Story 2 - List Tasks via MCP Tool (Priority: P1)

As an AI agent, I need to retrieve a user's tasks so that I can show them what they have to do.

**Why this priority**: Essential for users to see their tasks and for the agent to reference tasks by ID.

**Independent Test**: Invoke `list_tasks` tool and verify it returns only tasks belonging to the authenticated user.

**Acceptance Scenarios**:

1. **Given** an authenticated user with 3 tasks (2 pending, 1 completed), **When** `list_tasks` is invoked with no filter, **Then** all 3 tasks are returned with correct status.
2. **Given** an authenticated user with tasks, **When** `list_tasks` is invoked with status="pending", **Then** only pending tasks are returned.
3. **Given** an authenticated user with tasks, **When** `list_tasks` is invoked with status="completed", **Then** only completed tasks are returned.
4. **Given** an authenticated user with no tasks, **When** `list_tasks` is invoked, **Then** an empty array is returned.
5. **Given** user A's context, **When** `list_tasks` is invoked, **Then** user B's tasks are never returned (user isolation).

---

### User Story 3 - Complete Task via MCP Tool (Priority: P1)

As an AI agent, I need to mark tasks as completed so that users can track their progress.

**Why this priority**: Core workflow completion - marking tasks done is fundamental to task management.

**Independent Test**: Invoke `complete_task` with a valid task_id and verify the task's completed status changes to true.

**Acceptance Scenarios**:

1. **Given** an authenticated user with a pending task, **When** `complete_task` is invoked with that task_id, **Then** the task's completed field is set to true and updated_at is modified.
2. **Given** an authenticated user, **When** `complete_task` is invoked with a task_id belonging to another user, **Then** an error is returned (not found or forbidden).
3. **Given** an authenticated user, **When** `complete_task` is invoked with a non-existent task_id, **Then** an MCP-compliant "not found" error is returned.

---

### User Story 4 - Delete Task via MCP Tool (Priority: P1)

As an AI agent, I need to remove tasks so that users can clean up their task list.

**Why this priority**: Essential CRUD operation - users need to remove tasks they no longer need.

**Independent Test**: Invoke `delete_task` with a valid task_id and verify the task is removed from the database.

**Acceptance Scenarios**:

1. **Given** an authenticated user with a task, **When** `delete_task` is invoked with that task_id, **Then** the task is permanently removed and a confirmation is returned.
2. **Given** an authenticated user, **When** `delete_task` is invoked with a task_id belonging to another user, **Then** an error is returned (not found or forbidden).
3. **Given** an authenticated user, **When** `delete_task` is invoked with a non-existent task_id, **Then** an MCP-compliant "not found" error is returned.

---

### User Story 5 - Update Task via MCP Tool (Priority: P2)

As an AI agent, I need to modify task details so that users can correct or update their tasks.

**Why this priority**: Important but secondary to core operations - users may need to edit existing tasks.

**Independent Test**: Invoke `update_task` with task_id and new title, verify the task is updated in the database.

**Acceptance Scenarios**:

1. **Given** an authenticated user with a task, **When** `update_task` is invoked with task_id and new title, **Then** the title is updated and updated_at is modified.
2. **Given** an authenticated user with a task, **When** `update_task` is invoked with task_id and new description, **Then** the description is updated.
3. **Given** an authenticated user with a task, **When** `update_task` is invoked with task_id, title, and description, **Then** both fields are updated.
4. **Given** an authenticated user with a task, **When** `update_task` is invoked with only task_id (no changes), **Then** an error is returned indicating no update parameters provided.
5. **Given** an authenticated user, **When** `update_task` is invoked with a task_id belonging to another user, **Then** an error is returned (not found or forbidden).

---

### Edge Cases

- What happens when tool is called without authentication context? MCP error returned with code indicating auth required.
- What happens when task_id format is invalid? MCP error returned with validation details.
- What happens when title is empty or whitespace? MCP error returned with validation details.
- What happens when database is unavailable? MCP error returned with transient error indication.
- What happens when multiple tools are called concurrently? Each call is handled independently (stateless).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Server MUST implement `add_task` tool accepting title (required) and description (optional) parameters.
- **FR-002**: Server MUST implement `list_tasks` tool accepting optional status filter (all/pending/completed).
- **FR-003**: Server MUST implement `complete_task` tool accepting task_id (required) parameter.
- **FR-004**: Server MUST implement `delete_task` tool accepting task_id (required) parameter.
- **FR-005**: Server MUST implement `update_task` tool accepting task_id (required), title (optional), description (optional) parameters.
- **FR-006**: Server MUST extract user_id from authenticated session context, NOT from tool parameters.
- **FR-007**: Server MUST enforce user isolation - users can only access their own tasks.
- **FR-008**: Server MUST return MCP-compliant error responses with appropriate error codes.
- **FR-009**: Server MUST be stateless - no persistent state between requests.
- **FR-010**: Server MUST persist all task operations to the database.
- **FR-011**: Server MUST NOT accept user_id as a tool parameter (security requirement).
- **FR-012**: Server MUST return task objects with id, title, description, completed, created_at, updated_at fields.
- **FR-013**: Server MUST validate all required parameters before executing operations.

### Tool Specifications

| Tool Name | Parameters | Returns | Description |
|-----------|------------|---------|-------------|
| `add_task` | title (required), description (optional) | Task object with id, title, description, completed, timestamps | Creates a new task for authenticated user |
| `list_tasks` | status (optional: "all" \| "pending" \| "completed") | Array of task objects | Retrieves tasks for authenticated user |
| `complete_task` | task_id (required) | Updated task object | Marks a task as completed |
| `delete_task` | task_id (required) | Confirmation with deleted task_id | Permanently removes a task |
| `update_task` | task_id (required), title (optional), description (optional) | Updated task object | Modifies task title and/or description |

### Key Entities

- **Task**: Represents a user's todo item with id, user_id, title, description, completed status, and timestamps.
- **ToolCall**: An MCP tool invocation with name, parameters, and execution context.
- **AuthContext**: The authenticated user session containing user_id extracted from JWT.
- **MCPError**: Standardized error response following MCP protocol specification.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All 5 MCP tools respond within 500ms for normal operations.
- **SC-002**: User isolation is enforced - 0% cross-user data access.
- **SC-003**: 100% of invalid requests return appropriate MCP error codes.
- **SC-004**: Server handles concurrent tool calls without data corruption.
- **SC-005**: All CRUD operations correctly persist to database.
- **SC-006**: Server passes MCP protocol compliance validation.

## Scope Boundaries

### In Scope

- MCP server implementation using Official MCP SDK
- Five task management tools (add, list, complete, delete, update)
- User authentication via JWT context extraction
- User isolation enforcement
- MCP-compliant error handling
- Stateless request handling
- Database persistence of task operations

### Out of Scope

- AI agent logic and natural language processing (Spec 6)
- Frontend/UI components (Spec 4, 5)
- Conversation persistence (already implemented)
- User authentication/session management (existing infrastructure)
- Database schema changes (existing Task model)
- Transport layer decisions (implementation detail)

## Assumptions

- Task database model exists with user_id, title, description, completed, timestamps fields.
- JWT authentication infrastructure is in place and provides user_id.
- Official MCP SDK is compatible with Python backend.
- Database connection is available and configured.
- Cohere agent (Spec 6) will consume these MCP tools.

## Dependencies

- **007-mcp-server** is consumed by 006-cohere-agent for task operations.
- **007-mcp-server** depends on existing Task database model.
- **007-mcp-server** depends on existing JWT authentication middleware.
- **007-mcp-server** must align with existing backend architecture (FastAPI).

## Security Considerations

- User ID MUST be extracted from JWT token, never from request parameters.
- All task operations MUST verify ownership before execution.
- Error messages MUST NOT leak information about other users' data.
- Invalid authentication MUST result in explicit auth error, not silent failure.
