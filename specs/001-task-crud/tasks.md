---
description: "Task list for Task CRUD Domain & REST API implementation"
---

# Tasks: Task CRUD Domain & REST API

**Input**: Design documents from `/specs/001-task-crud/`
**Prerequisites**: plan.md, spec.md

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

**Tests**: Tests are NOT explicitly requested in the spec, so this plan focuses on implementation tasks only. Tests can be added in a follow-up iteration if needed.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## User Story Mapping

Based on the spec's functional scope, tasks are organized around these user stories:

- **US1 (P1)**: Create and list tasks - Core MVP functionality
- **US2 (P2)**: Read, update, and delete individual tasks
- **US3 (P3)**: Toggle task completion status
- **US4 (P4)**: Add filtering and sorting to task list

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create backend directory structure per plan.md (backend/app/ and subdirectories)
- [X] T002 Create requirements.txt with FastAPI, SQLModel, psycopg2-binary, pydantic-settings, python-dotenv
- [X] T003 [P] Create .env.example file with DATABASE_URL placeholder
- [X] T004 [P] Create backend/README.md with setup instructions

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 Create backend/app/__init__.py (empty, marks as Python package)
- [X] T006 Create backend/app/config.py with Settings class using pydantic_settings (DATABASE_URL, environment vars)
- [X] T007 Create backend/app/database.py with async engine, async_sessionmaker, get_db dependency
- [X] T008 [P] Create backend/app/models/__init__.py (empty)
- [X] T009 [P] Create backend/app/schemas/__init__.py (empty)
- [X] T010 [P] Create backend/app/api/__init__.py (empty)
- [X] T011 [P] Create backend/app/api/routes/__init__.py (empty)
- [X] T012 [P] Create backend/app/services/__init__.py (empty)
- [X] T013 Create backend/app/api/deps.py with get_db() and get_current_user_id() stub dependency
- [X] T014 Create backend/app/main.py with FastAPI app initialization, CORS middleware, and router registration placeholder

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create and List Tasks (Priority: P1) 🎯 MVP

**Goal**: Users can create new tasks and see a list of all their tasks

**Independent Test**:
- POST /api/tasks with title and optional description → returns 201 with task object
- GET /api/tasks → returns 200 with array of tasks (filtered by user_id from auth context)

### Implementation for User Story 1

- [X] T015 [P] [US1] Create backend/app/models/task.py with Task SQLModel (id, user_id, title, description, completed, created_at, updated_at)
- [X] T016 [P] [US1] Create backend/app/schemas/task.py with TaskCreate, TaskResponse, TaskListResponse Pydantic schemas
- [X] T017 [US1] Update backend/app/models/__init__.py to export Task model
- [X] T018 [US1] Update backend/app/schemas/__init__.py to export task schemas
- [X] T019 [US1] Create backend/app/api/routes/tasks.py with router initialization
- [X] T020 [US1] Implement POST /api/tasks endpoint in backend/app/api/routes/tasks.py (create task, enforce user_id from deps.get_current_user_id)
- [X] T021 [US1] Add validation for title length (1-200 chars) and description length (max 1000 chars) in POST endpoint
- [X] T022 [US1] Implement GET /api/tasks endpoint in backend/app/api/routes/tasks.py (list tasks filtered by user_id)
- [X] T023 [US1] Update backend/app/main.py to register tasks router with prefix /api
- [X] T024 [US1] Add error handling for invalid payloads (422/400 responses) in tasks routes
- [X] T025 [US1] Verify user_id is NEVER accepted from request body, only from auth context

**Checkpoint**: At this point, users can create and list their own tasks. This is a viable MVP.

---

## Phase 4: User Story 2 - Read, Update, Delete Tasks (Priority: P2)

**Goal**: Users can view details of a specific task, update task fields, and delete tasks they own

**Independent Test**:
- GET /api/tasks/{id} → returns 200 with task object (if owned by user), 404 if not found, 403 if not owned
- PUT /api/tasks/{id} with updated fields → returns 200 with updated task (only if owned)
- DELETE /api/tasks/{id} → returns 204 (only if owned), 403 if not owned, 404 if not found

### Implementation for User Story 2

- [X] T026 [P] [US2] Create backend/app/schemas/task.py TaskUpdate schema for partial updates
- [X] T027 [P] [US2] Implement GET /api/tasks/{id} endpoint in backend/app/api/routes/tasks.py with ownership check
- [X] T028 [P] [US2] Implement PUT /api/tasks/{id} endpoint in backend/app/api/routes/tasks.py with ownership check
- [X] T029 [P] [US2] Implement DELETE /api/tasks/{id} endpoint in backend/app/api/routes/tasks.py with ownership check
- [X] T030 [US2] Add 404 error handling for non-existent task IDs in all three endpoints
- [X] T031 [US2] Add 403 error handling for cross-user access attempts in all three endpoints
- [X] T032 [US2] Ensure PUT endpoint allows partial updates but prohibits ownership changes
- [X] T033 [US2] Add validation for title/description length in PUT endpoint (same rules as POST)

**Checkpoint**: Users can now perform full CRUD operations on their tasks with proper ownership enforcement.

---

## Phase 5: User Story 3 - Toggle Task Completion (Priority: P3)

**Goal**: Users can quickly mark tasks as completed or incomplete without full update

**Independent Test**:
- PATCH /api/tasks/{id}/complete → returns 200 with task where completed=opposite of previous state
- Only works for tasks owned by user (403 if not owned, 404 if not found)

### Implementation for User Story 3

- [X] T034 [US3] Implement PATCH /api/tasks/{id}/complete endpoint in backend/app/api/routes/tasks.py
- [X] T035 [US3] Add ownership check (403 for cross-user access, 404 for not found)
- [X] T036 [US3] Toggle completed field (if true → false, if false → true)
- [X] T037 [US3] Update updated_at timestamp on toggle
- [X] T038 [US3] Return updated task object in response

**Checkpoint**: Users have a dedicated endpoint for the common operation of completing tasks.

---

## Phase 6: User Story 4 - Filter and Sort Tasks (Priority: P4)

**Goal**: Users can filter tasks by completion status and sort by various fields

**Independent Test**:
- GET /api/tasks?completed=true → returns only completed tasks
- GET /api/tasks?completed=false → returns only incomplete tasks
- GET /api/tasks?sort_by=created_at&order=desc → returns tasks sorted by creation date (newest first)
- GET /api/tasks?sort_by=title&order=asc → returns tasks sorted alphabetically

### Implementation for User Story 4

- [X] T039 [US4] Add query parameters to GET /api/tasks endpoint: completed (optional bool), sort_by (optional str), order (optional str)
- [X] T040 [US4] Implement filtering logic for completed parameter in backend/app/api/routes/tasks.py
- [X] T041 [US4] Implement sorting logic for sort_by and order parameters (support: created_at, updated_at, title)
- [X] T042 [US4] Add validation for sort_by and order parameters (reject invalid values with 400)
- [X] T043 [US4] Ensure filtering and sorting still enforce user_id isolation

**Checkpoint**: Users can efficiently find and organize their tasks using filters and sorting.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final touches, documentation, and production readiness

- [X] T044 [P] Add structured logging for all 403 (forbidden) events in backend/app/api/routes/tasks.py
- [X] T045 [P] Add structured logging for all 404 (not found) events in backend/app/api/routes/tasks.py
- [X] T046 [P] Ensure all error responses follow JSON format: {"detail": "error message"}
- [X] T047 [P] Add OpenAPI documentation tags and descriptions to all endpoints
- [X] T048 [P] Update backend/README.md with API endpoint documentation
- [X] T049 [P] Add database indexes on (user_id, completed) for query performance
- [X] T050 [P] Add database index on user_id for ownership checks
- [X] T051 Verify all endpoints use async/await patterns per plan.md constraints
- [X] T052 Final security audit: confirm user_id never accepted from request body anywhere
- [X] T053 Final validation audit: confirm all title/description length limits enforced
- [ ] T054 Manual test: attempt cross-user access (should return 403)
- [ ] T055 Manual test: verify timestamps (created_at, updated_at) are system-managed

**Checkpoint**: Production-ready Task CRUD API with all security and validation requirements met.

---

## Dependencies

### User Story Completion Order

```
Phase 1 (Setup) → Phase 2 (Foundation) → Phase 3 (US1) 🎯 MVP
                                      ↓
                                   Phase 4 (US2)
                                      ↓
                                   Phase 5 (US3)
                                      ↓
                                   Phase 6 (US4)
                                      ↓
                                   Phase 7 (Polish)
```

### Story Dependencies

- **US1**: Depends on Foundation (Phase 2) only - can be MVP
- **US2**: Depends on US1 (needs Task model and basic routes structure)
- **US3**: Depends on US2 (needs individual task access endpoints)
- **US4**: Depends on US1 (extends GET /api/tasks endpoint)

**Note**: US3 and US4 could potentially be implemented in parallel after US2 is complete, as they modify different endpoints.

---

## Parallel Execution Examples

### During Foundation (Phase 2)
Run in parallel after T005-T007 complete:
```
T008, T009, T010, T011, T012 (all [P] tasks creating __init__.py files)
```

### During US1 (Phase 3)
Run in parallel:
```
T015 (Task model) + T016 (Task schemas)
```

### During US2 (Phase 4)
Run in parallel after T026 completes:
```
T027 (GET by id) + T028 (PUT) + T029 (DELETE)
```

### During Polish (Phase 7)
Run in parallel:
```
T044, T045, T046, T047, T048, T049, T050 (all [P] tasks)
```

---

## Implementation Strategy

### MVP Approach (Fastest Path to Working Product)

1. **Week 1**: Complete Phase 1-3 (Setup → Foundation → US1)
   - Result: Users can create and list tasks
   - Deliverable: Basic working API with user isolation

2. **Week 2**: Complete Phase 4-5 (US2 → US3)
   - Result: Full CRUD + quick completion toggle
   - Deliverable: Complete task management

3. **Week 3**: Complete Phase 6-7 (US4 → Polish)
   - Result: Filtering, sorting, production hardening
   - Deliverable: Production-ready API

### Incremental Delivery

Each phase delivers independently testable value:
- **Phase 3**: MVP demo-able to stakeholders
- **Phase 4**: Full CRUD for user testing
- **Phase 5**: Enhanced UX feature
- **Phase 6**: Advanced features for power users
- **Phase 7**: Production deployment ready

---

## Task Summary

**Total Tasks**: 55
**Parallelizable Tasks**: 22 (marked with [P])

**Tasks per Phase**:
- Phase 1 (Setup): 4 tasks
- Phase 2 (Foundation): 10 tasks
- Phase 3 (US1 - MVP): 11 tasks
- Phase 4 (US2): 8 tasks
- Phase 5 (US3): 5 tasks
- Phase 6 (US4): 5 tasks
- Phase 7 (Polish): 12 tasks

**Independent Test Criteria**: Each user story phase includes clear test criteria showing it can be validated independently.

**Suggested MVP Scope**: Phase 1-3 (25 tasks) delivers a working API where users can create and list their tasks with proper isolation.

---

## Format Validation

✅ All tasks follow checklist format: `- [ ] [ID] [P?] [Story?] Description`
✅ All implementation tasks include exact file paths
✅ All tasks have sequential IDs (T001-T055)
✅ Parallelizable tasks marked with [P]
✅ User story tasks marked with [US1], [US2], [US3], [US4]
✅ Setup and Foundation tasks have no story label (as required)
✅ Dependencies clearly documented
✅ Independent test criteria for each story
