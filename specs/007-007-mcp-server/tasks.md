# Tasks: MCP Server

**Input**: Design documents from `/specs/007-007-mcp-server/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅

**Tests**: No explicit test requirements in spec - tests included as optional polish phase.

**Organization**: Tasks grouped by user story for independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4, US5)
- Include exact file paths in descriptions

## Path Conventions

- **Web app backend**: `backend/app/` for source code
- **Tests**: `backend/tests/` for test files

---

## Phase 1: Setup (MCP Module Infrastructure)

**Purpose**: Create MCP module structure and install dependencies

- [x] T001 Add MCP SDK dependencies (`mcp>=1.0.0`, `sse-starlette>=2.0.0`) to backend/requirements.txt
- [x] T002 [P] Create MCP module directory structure at backend/app/mcp/
- [x] T003 [P] Create module init file at backend/app/mcp/__init__.py with exports

---

## Phase 2: Foundational (Core MCP Infrastructure)

**Purpose**: Core MCP infrastructure that MUST be complete before ANY tool can be implemented

**⚠️ CRITICAL**: No tool implementation can begin until this phase is complete

- [x] T004 Create MCP error types with JSON-RPC 2.0 codes in backend/app/mcp/errors.py
- [x] T005 [P] Create auth context manager using contextvars in backend/app/mcp/context.py
- [x] T006 [P] Create MCP server instance with initialization in backend/app/mcp/server.py
- [x] T007 Create database operations module (get_task with ownership check) in backend/app/mcp/operations.py
- [x] T008 Create FastAPI route for MCP endpoint at backend/app/api/routes/mcp.py
- [x] T009 Register MCP route in main app router at backend/app/main.py

**Checkpoint**: MCP infrastructure ready - tool implementation can begin

---

## Phase 3: User Story 1 - Add Task (Priority: P1) 🎯 MVP

**Goal**: Enable AI agent to create tasks for authenticated users

**Independent Test**: Call `add_task` tool with title, verify task created in database with correct user_id

### Implementation for User Story 1

- [x] T010 [US1] Implement `create_task` database operation in backend/app/mcp/operations.py
- [x] T011 [US1] Implement `add_task` MCP tool with @server.tool() in backend/app/mcp/server.py
- [x] T012 [US1] Add input validation for title (1-200 chars) and description (max 1000 chars)
- [x] T013 [US1] Add auth context extraction in add_task tool (raise error if no context)
- [x] T014 [US1] Return task object with id, title, description, completed, timestamps

**Checkpoint**: add_task tool functional - can create tasks via MCP

---

## Phase 4: User Story 2 - List Tasks (Priority: P1)

**Goal**: Enable AI agent to retrieve user's tasks with optional filtering

**Independent Test**: Call `list_tasks` tool, verify only authenticated user's tasks returned

### Implementation for User Story 2

- [x] T015 [US2] Implement `list_tasks_for_user` database operation in backend/app/mcp/operations.py
- [x] T016 [US2] Implement `list_tasks` MCP tool with @server.tool() in backend/app/mcp/server.py
- [x] T017 [US2] Add status filter logic (all/pending/completed) in list_tasks
- [x] T018 [US2] Ensure user isolation - WHERE user_id = current_user_id
- [x] T019 [US2] Return array of task objects with total count and filter_applied

**Checkpoint**: list_tasks tool functional - can view user's tasks

---

## Phase 5: User Story 3 - Complete Task (Priority: P1)

**Goal**: Enable AI agent to mark tasks as completed

**Independent Test**: Call `complete_task` with valid task_id, verify completed=true in database

### Implementation for User Story 3

- [x] T020 [US3] Implement `mark_task_complete` database operation in backend/app/mcp/operations.py
- [x] T021 [US3] Implement `complete_task` MCP tool with @server.tool() in backend/app/mcp/server.py
- [x] T022 [US3] Add ownership verification before completing (raise FORBIDDEN if not owner)
- [x] T023 [US3] Add task_id validation (must exist, raise NOT_FOUND if missing)
- [x] T024 [US3] Update task.updated_at timestamp on completion

**Checkpoint**: complete_task tool functional - can mark tasks done

---

## Phase 6: User Story 4 - Delete Task (Priority: P1)

**Goal**: Enable AI agent to remove tasks from user's list

**Independent Test**: Call `delete_task` with valid task_id, verify task removed from database

### Implementation for User Story 4

- [x] T025 [US4] Implement `remove_task` database operation in backend/app/mcp/operations.py
- [x] T026 [US4] Implement `delete_task` MCP tool with @server.tool() in backend/app/mcp/server.py
- [x] T027 [US4] Add ownership verification before deleting (raise FORBIDDEN if not owner)
- [x] T028 [US4] Add task_id validation (must exist, raise NOT_FOUND if missing)
- [x] T029 [US4] Return deletion confirmation with task_id

**Checkpoint**: delete_task tool functional - can remove tasks

---

## Phase 7: User Story 5 - Update Task (Priority: P2)

**Goal**: Enable AI agent to modify task title and description

**Independent Test**: Call `update_task` with task_id and new title, verify updated in database

### Implementation for User Story 5

- [x] T030 [US5] Implement `modify_task` database operation in backend/app/mcp/operations.py
- [x] T031 [US5] Implement `update_task` MCP tool with @server.tool() in backend/app/mcp/server.py
- [x] T032 [US5] Add ownership verification before updating (raise FORBIDDEN if not owner)
- [x] T033 [US5] Add validation - at least one of title/description must be provided
- [x] T034 [US5] Add input validation for title (1-200 chars) and description (max 1000 chars)
- [x] T035 [US5] Update task.updated_at timestamp on modification

**Checkpoint**: update_task tool functional - can modify tasks

---

## Phase 8: Integration & Polish

**Purpose**: Connect MCP server to Cohere agent and final cleanup

- [x] T036 Update Cohere agent tools.py to use MCP server instead of HTTP calls in backend/app/agent/tools.py
- [x] T037 [P] Add tools/list handler to return all 5 tool definitions in backend/app/mcp/server.py
- [x] T038 [P] Add logging for all MCP tool executions in backend/app/mcp/server.py
- [x] T039 [P] Create MCP tool unit tests in backend/tests/unit/test_mcp_tools.py
- [x] T040 Run quickstart.md validation - verify all tools work end-to-end

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies - start immediately
- **Phase 2 (Foundational)**: Depends on Phase 1 - BLOCKS all user stories
- **Phases 3-7 (User Stories)**: All depend on Phase 2 completion
  - User Stories 1-4 (P1) can run in parallel once Phase 2 complete
  - User Story 5 (P2) can start after Phase 2
- **Phase 8 (Integration)**: Depends on all user stories being complete

### User Story Dependencies

```
Phase 2 (Foundational)
       │
       ▼
   ┌───┴───┬───────┬───────┐
   │       │       │       │
   ▼       ▼       ▼       ▼
  US1     US2     US3     US4    ← All P1, can run in parallel
(add)   (list)  (complete)(delete)
   │       │       │       │
   └───┬───┴───────┴───────┘
       │
       ▼
      US5                        ← P2, can also start after Phase 2
   (update)
       │
       ▼
   Phase 8
  (Integration)
```

### Within Each User Story

1. Database operation first (operations.py)
2. Tool implementation second (server.py)
3. Validation and error handling
4. Return format finalization

### Parallel Opportunities

**Phase 1 (Setup)**:
```bash
# Can run in parallel:
T002 + T003 (directory + init file)
```

**Phase 2 (Foundational)**:
```bash
# Can run in parallel:
T005 + T006 (context + server)
```

**User Stories (After Phase 2)**:
```bash
# All P1 stories can run in parallel:
Phase 3 (US1: add_task)
Phase 4 (US2: list_tasks)
Phase 5 (US3: complete_task)
Phase 6 (US4: delete_task)
```

**Phase 8 (Polish)**:
```bash
# Can run in parallel:
T037 + T038 + T039 (tools list, logging, tests)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL)
3. Complete Phase 3: User Story 1 (add_task)
4. **STOP and VALIDATE**: Test add_task independently
5. Continue to remaining stories

### Incremental Delivery

1. Setup + Foundational → MCP infrastructure ready
2. Add US1 (add_task) → Test → Agent can add tasks
3. Add US2 (list_tasks) → Test → Agent can view tasks
4. Add US3 (complete_task) → Test → Agent can complete tasks
5. Add US4 (delete_task) → Test → Agent can delete tasks
6. Add US5 (update_task) → Test → Agent can update tasks
7. Integration → Connect to Cohere agent

### Suggested MVP Scope

**Minimum**: Phase 1 + Phase 2 + Phase 3 (add_task only)
- Proves MCP infrastructure works
- Agent can create tasks

**Recommended**: Phase 1-6 (all P1 stories)
- Complete CRUD operations
- Full task management capability

---

## Task Summary

| Phase | Tasks | Parallel | User Story |
|-------|-------|----------|------------|
| 1. Setup | 3 | 2 | - |
| 2. Foundational | 6 | 2 | - |
| 3. Add Task | 5 | 0 | US1 (P1) |
| 4. List Tasks | 5 | 0 | US2 (P1) |
| 5. Complete Task | 5 | 0 | US3 (P1) |
| 6. Delete Task | 5 | 0 | US4 (P1) |
| 7. Update Task | 6 | 0 | US5 (P2) |
| 8. Integration | 5 | 3 | - |
| **Total** | **40** | **7** | **5 stories** |

---

## Notes

- [P] tasks = different files, no dependencies
- [US#] label maps task to specific user story
- All tools share the same auth context pattern (from Phase 2)
- Ownership checks are critical for security (FR-007)
- User ID NEVER from parameters (FR-006, FR-011)
- Commit after each task or logical group
