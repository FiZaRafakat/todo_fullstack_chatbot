# Tasks: Cohere AI Agent

**Input**: Design documents from `/specs/006-cohere-agent/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/chat.yaml

**Tests**: NOT explicitly requested in spec - test tasks omitted. Add tests with `/sp.tasks --tests` if needed.

**Organization**: Tasks grouped by user story (6 stories from spec.md) to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story (US1-US6) this task belongs to
- All paths relative to `backend/` directory

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, dependencies, and environment configuration

- [x] T001 Add Cohere SDK and httpx to backend/requirements.txt
- [x] T002 Add Cohere environment variables to backend/.env.example (COHERE_API_KEY, COHERE_MODEL, COHERE_MAX_TOKENS, COHERE_TEMPERATURE, AGENT_MAX_TOOL_ITERATIONS)
- [x] T003 [P] Create backend/app/agent/ directory structure per plan.md
- [x] T004 [P] Update backend/app/config.py with Cohere configuration settings

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database Models

- [x] T005 [P] Create Conversation model in backend/app/models/conversation.py per data-model.md
- [x] T006 [P] Create Message model in backend/app/models/message.py per data-model.md
- [x] T007 Update backend/app/models/__init__.py to export Conversation and Message
- [x] T008 Update backend/app/main.py to import new models for SQLModel metadata registration

### Agent Type Definitions

- [x] T009 [P] Create MessageRole enum in backend/app/agent/types.py
- [x] T010 [P] Create TaskIntent enum in backend/app/agent/types.py
- [x] T011 [P] Create ToolCall Pydantic model in backend/app/agent/types.py
- [x] T012 [P] Create ToolResult Pydantic model in backend/app/agent/types.py
- [x] T013 [P] Create AgentResponse Pydantic model in backend/app/agent/types.py

### API Schemas

- [x] T014 [P] Create ChatRequest schema in backend/app/schemas/chat.py per contracts/chat.yaml
- [x] T015 [P] Create ChatResponse schema in backend/app/schemas/chat.py per contracts/chat.yaml
- [x] T016 Update backend/app/schemas/__init__.py to export ChatRequest and ChatResponse

### Cohere Client

- [x] T017 Create CohereClient wrapper class in backend/app/services/cohere_client.py with client initialization from environment
- [x] T018 Add chat method to CohereClient that accepts messages and tools arrays
- [x] T019 Add error handling for missing API key and API failures in CohereClient

### MCP Tool Definitions

- [x] T020 Create MCP_TOOLS list with add_task tool definition in backend/app/agent/tools.py
- [x] T021 Add list_tasks tool definition to MCP_TOOLS in backend/app/agent/tools.py
- [x] T022 Add get_task tool definition to MCP_TOOLS in backend/app/agent/tools.py
- [x] T023 Add complete_task tool definition to MCP_TOOLS in backend/app/agent/tools.py
- [x] T024 Add delete_task tool definition to MCP_TOOLS in backend/app/agent/tools.py

### System Prompts

- [x] T025 Create SYSTEM_PROMPT constant in backend/app/agent/prompts.py per plan.md

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Interpret Natural Language Commands (Priority: P1) 🎯 MVP

**Goal**: Agent interprets natural language and extracts task management intent

**Independent Test**: Send "Add a task to buy groceries" and verify agent identifies add_task intent with extracted title

### Implementation for User Story 1

- [x] T026 [US1] Create run_agent async function signature in backend/app/agent/runner.py (accepts user_id, message, conversation_id)
- [x] T027 [US1] Implement conversation loading logic in runner.py - fetch existing conversation or create new one
- [x] T028 [US1] Implement message history retrieval from database in runner.py
- [x] T029 [US1] Implement Cohere API call with messages and MCP_TOOLS in runner.py
- [x] T030 [US1] Parse tool_calls from Cohere response in runner.py
- [x] T031 [US1] Update backend/app/agent/__init__.py to export run_agent and MCP_TOOLS

**Checkpoint**: Agent can receive messages and interpret intent via Cohere

---

## Phase 4: User Story 2 - Call Correct MCP Tools (Priority: P1)

**Goal**: Agent invokes correct MCP tool for each recognized intent

**Independent Test**: Verify add_task intent results in add_task MCP tool being called with correct parameters

### Implementation for User Story 2

- [x] T032 [US2] Create MCPToolExecutor class in backend/app/agent/tools.py with base_url and auth_token initialization
- [x] T033 [US2] Implement add_task method in MCPToolExecutor - POST to /api/tasks
- [x] T034 [US2] Implement list_tasks method in MCPToolExecutor - GET /api/tasks with optional completed filter
- [x] T035 [US2] Implement get_task method in MCPToolExecutor - GET /api/tasks/{task_id}
- [x] T036 [US2] Implement complete_task method in MCPToolExecutor - PATCH /api/tasks/{task_id} with completed=true
- [x] T037 [US2] Implement delete_task method in MCPToolExecutor - DELETE /api/tasks/{task_id}
- [x] T038 [US2] Add execute_tool dispatch method in MCPToolExecutor that routes by tool name
- [x] T039 [US2] Integrate MCPToolExecutor into runner.py - execute tools when Cohere returns tool_calls
- [x] T040 [US2] Implement tool result feedback loop in runner.py - send tool results back to Cohere

**Checkpoint**: Agent can execute MCP tools and process results

---

## Phase 5: User Story 3 - Provide Confirmation Messages (Priority: P1)

**Goal**: Agent provides clear confirmation messages after every action

**Independent Test**: After adding a task, verify agent responds with confirmation including task details

### Implementation for User Story 3

- [x] T041 [US3] Implement final response extraction from Cohere when finish_reason != TOOL_CALL in runner.py
- [x] T042 [US3] Store user message in database after processing in runner.py
- [x] T043 [US3] Store assistant response message in database in runner.py
- [x] T044 [US3] Build AgentResponse with message, tool_calls, and conversation_id in runner.py
- [x] T045 [US3] Create chat endpoint POST /api/{user_id}/chat in backend/app/api/routes/chat.py
- [x] T046 [US3] Add authentication dependency to chat endpoint (get_current_user_id)
- [x] T047 [US3] Register chat router in backend/app/main.py

**Checkpoint**: Complete request-response cycle with confirmations working

---

## Phase 6: User Story 4 - Handle Ambiguous Commands (Priority: P2)

**Goal**: Agent asks for clarification when requests are unclear

**Independent Test**: Send "Delete the task" without specifying which one, verify agent asks for clarification

### Implementation for User Story 4

- [x] T048 [US4] Update SYSTEM_PROMPT in prompts.py with clarification guidelines (list-before-act pattern)
- [x] T049 [US4] Add confirmation requirement for destructive actions to SYSTEM_PROMPT in prompts.py
- [x] T050 [US4] Handle ambiguous references in runner.py - if Cohere returns clarification request, return without tool execution

**Checkpoint**: Agent properly handles ambiguous commands with clarification requests

---

## Phase 7: User Story 5 - Handle Multi-Step Commands (Priority: P2)

**Goal**: Complex requests handled in one interaction via sequential tool calls

**Independent Test**: Send "Show my tasks and delete the completed ones", verify agent executes both operations

### Implementation for User Story 5

- [x] T051 [US5] Implement tool call iteration loop in runner.py with MAX_ITERATIONS limit (5)
- [x] T052 [US5] Accumulate tool_calls across iterations in runner.py for final response
- [x] T053 [US5] Store intermediate tool messages in database during multi-step execution
- [x] T054 [US5] Handle partial success - if one tool fails, report what succeeded and what failed

**Checkpoint**: Multi-step commands execute correctly with proper iteration

---

## Phase 8: User Story 6 - Handle Errors Gracefully (Priority: P2)

**Goal**: Helpful error messages when something goes wrong

**Independent Test**: Simulate tool failure and verify agent returns user-friendly error message

### Implementation for User Story 6

- [x] T055 [US6] Add try/except handling around MCPToolExecutor calls in runner.py
- [x] T056 [US6] Create error message translation in runner.py - convert HTTP errors to friendly messages
- [x] T057 [US6] Handle task not found (404) with suggestion to check task list
- [x] T058 [US6] Handle Cohere API errors (rate limit, timeout) with appropriate messages
- [x] T059 [US6] Handle missing COHERE_API_KEY with clear configuration error message
- [x] T060 [US6] Return AgentResponse with success=false and error message on failures

**Checkpoint**: All error scenarios handled with user-friendly messages

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T061 [P] Add logging throughout runner.py for observability
- [x] T062 [P] Add logging to MCPToolExecutor for tool call tracing
- [x] T063 [P] Update backend/.env.example with complete documentation comments
- [ ] T064 Validate complete flow using quickstart.md scenarios
- [ ] T065 Code review for Constitution compliance (stateless, tool-driven, agent-first)

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1 (Setup)
    ↓
Phase 2 (Foundational) ← BLOCKS ALL USER STORIES
    ↓
┌───────────────────────────────────────────────────────────┐
│  Phase 3 (US1) → Phase 4 (US2) → Phase 5 (US3)           │
│  [Must be sequential - each builds on previous]           │
│                                                           │
│  Phase 6 (US4), Phase 7 (US5), Phase 8 (US6)             │
│  [Can be parallel after US1-3 complete]                   │
└───────────────────────────────────────────────────────────┘
    ↓
Phase 9 (Polish)
```

### User Story Dependencies

| Story | Depends On | Can Parallelize With |
|-------|------------|---------------------|
| US1 (Interpret) | Phase 2 | - |
| US2 (Tools) | US1 | - |
| US3 (Confirm) | US2 | - |
| US4 (Ambiguous) | US3 | US5, US6 |
| US5 (Multi-Step) | US3 | US4, US6 |
| US6 (Errors) | US3 | US4, US5 |

### Critical Path

**MVP (Minimum Viable Product)**: T001 → T002 → T003-T004 → T005-T025 → T026-T047

After completing through T047, you have a working agent that can:
- Receive natural language commands
- Interpret intent via Cohere
- Execute MCP tools
- Return confirmation messages

### Parallel Opportunities by Phase

**Phase 2 (Foundational)**:
```bash
# Run in parallel - different files
T005 & T006  # Models
T009 & T010 & T011 & T012 & T013  # Agent types
T014 & T015  # Schemas
T020 & T021 & T022 & T023 & T024  # Tool definitions
```

**After US3 Complete**:
```bash
# US4, US5, US6 can run in parallel
T048-T050 & T051-T054 & T055-T060
```

---

## Implementation Strategy

### MVP First (Recommended)

1. **Complete Setup + Foundational** (T001-T025)
2. **Implement US1-US3** (T026-T047) - Core functionality
3. **Test with quickstart.md** scenarios
4. **Add US4-US6** incrementally (T048-T060) - Enhanced UX

### Task Count Summary

| Phase | Task Range | Count | Purpose |
|-------|------------|-------|---------|
| 1. Setup | T001-T004 | 4 | Dependencies & config |
| 2. Foundational | T005-T025 | 21 | Core infrastructure |
| 3. US1 (Interpret) | T026-T031 | 6 | Intent parsing |
| 4. US2 (Tools) | T032-T040 | 9 | MCP tool execution |
| 5. US3 (Confirm) | T041-T047 | 7 | Response & API |
| 6. US4 (Ambiguous) | T048-T050 | 3 | Clarification |
| 7. US5 (Multi-Step) | T051-T054 | 4 | Iteration loop |
| 8. US6 (Errors) | T055-T060 | 6 | Error handling |
| 9. Polish | T061-T065 | 5 | Quality & docs |
| **Total** | T001-T065 | **65** | |

### Task Count by User Story

| User Story | Task Count | Priority |
|------------|------------|----------|
| US1 - Interpret Commands | 6 | P1 |
| US2 - Call MCP Tools | 9 | P1 |
| US3 - Confirmations | 7 | P1 |
| US4 - Ambiguous | 3 | P2 |
| US5 - Multi-Step | 4 | P2 |
| US6 - Errors | 6 | P2 |
| **Story Total** | **35** | |

---

## Validation Checklist

Before marking complete, verify:

- [ ] All 65 tasks follow checklist format: `- [ ] [TaskID] [P?] [Story?] Description with file path`
- [ ] Tasks organized by user story for independent testing
- [ ] Dependencies correctly mapped in execution order
- [ ] File paths use consistent `backend/app/` prefix
- [ ] MVP scope clearly identified (T001-T047)
- [ ] Parallel opportunities documented per phase
