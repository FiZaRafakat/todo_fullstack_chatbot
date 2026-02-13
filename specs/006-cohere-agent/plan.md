# Implementation Plan: Cohere AI Agent

**Branch**: `006-cohere-agent` | **Date**: 2026-02-09 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/006-cohere-agent/spec.md`

## Summary

Implement an AI agent using the Cohere API that interprets natural language todo commands, maps them to MCP tools, executes tool calls, and provides user-friendly confirmations. The agent follows the Agent-First architecture (Constitution Principle I) while remaining stateless (Principle II) and delegating all data operations to MCP tools (Principle III).

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: Cohere SDK (cohere), FastAPI, SQLModel
**Storage**: Neon Serverless PostgreSQL (via existing database layer)
**Testing**: pytest with mocked Cohere API responses
**Target Platform**: Linux server (Render/Railway deployment)
**Project Type**: web (backend API extension)
**Performance Goals**: <5s response time for agent interactions
**Constraints**: Stateless execution, no in-memory state, API key from environment
**Scale/Scope**: Single user conversations, ~100 req/min per instance

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Status | Notes |
|-----------|------------|--------|-------|
| I. Agent-First | Agent is primary decision-maker | ✅ PASS | Agent interprets intent and orchestrates tools |
| II. Stateless | No server-held session state | ✅ PASS | Each request is independent; conversation context from DB |
| III. Tool-Driven | Mutations via MCP tools only | ✅ PASS | Agent calls tools, never accesses DB directly |
| IV. Spec-Driven | Implementation traces to spec | ✅ PASS | All features map to spec requirements |
| V. Separation | Layers independently reviewable | ✅ PASS | Agent logic separate from routing and MCP |

### Technology Deviation

**Issue**: Constitution specifies OpenAI Agents SDK; this spec uses Cohere API.

**Justification**: User explicitly requested Cohere as the AI provider. The core principles (Agent-First, Stateless, Tool-Driven) are preserved regardless of the underlying LLM provider.

**Mitigation**: Agent interface abstracted to allow future provider swaps.

## Project Structure

### Documentation (this feature)

```text
specs/006-cohere-agent/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (API schemas)
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── agent/
│   │   ├── __init__.py       # Module exports
│   │   ├── runner.py         # Main agent orchestration loop
│   │   ├── tools.py          # MCP tool definitions for Cohere
│   │   ├── prompts.py        # System prompts and templates
│   │   └── types.py          # Type definitions (Intent, ToolCall, etc.)
│   ├── api/
│   │   └── routes/
│   │       └── chat.py       # New chat endpoint (/api/{user_id}/chat)
│   └── services/
│       └── cohere_client.py  # Cohere API client wrapper
└── tests/
    ├── unit/
    │   └── test_agent_intent.py
    └── integration/
        └── test_chat_endpoint.py
```

**Structure Decision**: Extending existing web application backend with new agent module and chat route.

## Complexity Tracking

| Deviation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Cohere instead of OpenAI | User requirement | N/A - explicit request |
| Tool-call loop in runner | Multi-step commands need sequential execution | Single-call insufficient for complex requests |

---

## Phase 0: Research

### Research Tasks

1. **Cohere Tool Use API** - How to define tools and handle tool_calls in responses
2. **MCP Tool Patterns** - Best practices for tool definition schemas
3. **Conversation State** - How to pass context without server-side state

### Findings

#### 1. Cohere Tool Use API

**Decision**: Use Cohere v2 Chat API with `tools` parameter

**Rationale**:
- Native tool_use support via `tools` array in request
- Model returns `tool_calls` with `id`, `name`, `arguments`
- Results provided via `role: "tool"` messages with `tool_call_id`
- Supports `tool_choice: "REQUIRED"` to force tool use

**API Pattern**:
```python
from cohere import Client

client = Client(api_key=os.environ["COHERE_API_KEY"])

response = client.chat(
    model="command-r-plus",
    messages=[{"role": "user", "content": user_message}],
    tools=[{
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Add a new task to the user's todo list",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Task title"},
                    "description": {"type": "string", "description": "Optional description"}
                },
                "required": ["title"]
            }
        }
    }]
)
```

**Alternatives Considered**:
- OpenAI Agents SDK: Rejected per user request for Cohere
- LangChain abstraction: Rejected - adds complexity without benefit

#### 2. MCP Tool Definitions

**Decision**: Define 5 core tools mapping to existing Task CRUD endpoints

**Tool Mapping**:

| Tool Name | Description | Parameters |
|-----------|-------------|------------|
| `add_task` | Create new task | title (required), description (optional) |
| `list_tasks` | List user's tasks | completed (optional filter) |
| `get_task` | Get task by ID | task_id (required) |
| `complete_task` | Mark task complete | task_id (required) |
| `delete_task` | Delete a task | task_id (required) |

**Rationale**: 1:1 mapping to existing REST endpoints ensures consistency and testability.

#### 3. Stateless Conversation Context

**Decision**: Pass conversation history in each request from frontend

**Rationale**:
- Frontend persists `conversation_id` in localStorage
- Backend fetches message history from database per request
- No server-side session state required
- Complies with Constitution Principle II

**Pattern**:
```python
# Chat endpoint receives user_id from auth context
# Fetches conversation history from database
# Passes history to Cohere as messages array
# Stores new messages in database
# Returns response without holding state
```

---

## Phase 1: Design & Contracts

### Data Model

See [data-model.md](./data-model.md) for full entity definitions.

**Key Entities**:

```python
# Intent enumeration
class TaskIntent(str, Enum):
    ADD = "add_task"
    LIST = "list_tasks"
    GET = "get_task"
    COMPLETE = "complete_task"
    DELETE = "delete_task"
    UNKNOWN = "unknown"

# Tool call representation
class ToolCall(BaseModel):
    id: str
    name: str
    arguments: dict[str, Any]

# Agent response
class AgentResponse(BaseModel):
    message: str
    tool_calls: list[ToolCall]
    success: bool
    error: Optional[str] = None
```

### API Contracts

See [contracts/](./contracts/) directory for OpenAPI schemas.

**Chat Endpoint**: `POST /api/{user_id}/chat`

```yaml
Request:
  content:
    message: string (required) - User's natural language input
    conversation_id: string (optional) - For conversation continuity

Response:
  200:
    message: string - Agent's response text
    tool_calls: array - Tools invoked (for observability)
    conversation_id: string - Conversation identifier
  400:
    error: string - Invalid request
  401:
    error: string - Unauthorized
  500:
    error: string - Agent/tool failure
```

### Component Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Chat Endpoint                           │
│                  POST /api/{user_id}/chat                       │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Agent Runner                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐ │
│  │ Load History│→ │ Call Cohere │→ │ Process Tool Calls      │ │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘ │
│                                              │                   │
│                                              ▼                   │
│                                    ┌─────────────────────┐      │
│                                    │ Execute MCP Tools   │      │
│                                    │ (via REST endpoints)│      │
│                                    └─────────────────────┘      │
│                                              │                   │
│                                              ▼                   │
│                                    ┌─────────────────────┐      │
│                                    │ Generate Response   │      │
│                                    └─────────────────────┘      │
└─────────────────────────────────────────────────────────────────┘
```

### Agent Runner Flow

1. **Receive Request**: Extract user_id, message, conversation_id
2. **Load Context**: Fetch conversation history from database
3. **Prepare Tools**: Build tools array with MCP tool definitions
4. **Call Cohere**: Send messages + tools to Cohere Chat API
5. **Process Response**:
   - If `finish_reason == "TOOL_CALL"`: Execute tool(s), feed results back
   - If `finish_reason == "COMPLETE"`: Return final message
6. **Loop Limit**: Max 5 tool call iterations to prevent infinite loops
7. **Store Messages**: Persist user message and assistant response
8. **Return Response**: Return message + tool_calls for observability

### System Prompt

```text
You are a helpful task management assistant. You help users manage their todo list
through natural language commands.

Available actions:
- Add tasks: "Add a task to buy groceries", "Remember to call mom"
- List tasks: "Show my tasks", "What do I need to do?"
- Complete tasks: "Mark groceries as done", "I finished the report"
- Delete tasks: "Delete the old meeting task", "Remove completed tasks"

Guidelines:
- Always confirm actions with the user
- If a task reference is ambiguous, list matching tasks first
- Be concise but friendly in responses
- Use bullet points when listing multiple tasks
```

### Environment Configuration

```bash
# Required
COHERE_API_KEY=co_xxxxxxxxxxxxxxxxxxxx

# Optional (defaults)
COHERE_MODEL=command-r-plus
COHERE_MAX_TOKENS=1024
COHERE_TEMPERATURE=0.3
AGENT_MAX_TOOL_ITERATIONS=5
```

---

## Risk Analysis

| Risk | Impact | Mitigation |
|------|--------|------------|
| Cohere API latency | Slow responses | Set timeout, show loading state |
| Token limit exceeded | Truncated context | Limit conversation history to 20 messages |
| Ambiguous tool calls | Wrong action | Require confirmation for destructive ops |

---

## Acceptance Criteria

- [ ] Agent correctly identifies intent from natural language commands
- [ ] MCP tools are invoked via Cohere tool_use feature
- [ ] Confirmation messages after every successful action
- [ ] Clarification requested for ambiguous commands
- [ ] Multi-step commands execute sequentially
- [ ] Errors translated to user-friendly messages
- [ ] COHERE_API_KEY read from environment
- [ ] Stateless execution verified

---

## Next Steps

1. Run `/sp.tasks` to generate implementation tasks
2. Create `research.md` with detailed API findings
3. Create `data-model.md` with SQLModel entities
4. Create `contracts/chat.yaml` with OpenAPI schema
