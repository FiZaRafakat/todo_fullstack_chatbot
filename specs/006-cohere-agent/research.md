# Research: Cohere AI Agent

**Feature**: 006-cohere-agent
**Date**: 2026-02-09
**Status**: Complete

## Research Questions

### RQ-1: How does Cohere Tool Use work?

**Question**: What is the API pattern for defining tools and processing tool_calls in Cohere?

**Findings**:

The Cohere v2 Chat API (`POST https://api.cohere.com/v2/chat`) supports native tool use through the `tools` parameter.

**Tool Definition Format**:
```json
{
  "type": "function",
  "function": {
    "name": "function_name",
    "description": "What the function does",
    "parameters": {
      "type": "object",
      "properties": {
        "param_name": {
          "type": "string",
          "description": "Parameter description"
        }
      },
      "required": ["param_name"]
    }
  }
}
```

**Response Structure**:
- When tools are provided, model may return `tool_calls` array
- Each tool call contains: `id`, `type: "function"`, `function.name`, `function.arguments`
- `finish_reason` is `"TOOL_CALL"` when tools were invoked
- Model generates `tool_plan` describing reasoning

**Returning Tool Results**:
```json
{
  "role": "tool",
  "tool_call_id": "call_xxx",
  "content": "{\"result\": \"success\"}"
}
```

**Control Parameters**:
- `tool_choice: "REQUIRED"` - Force tool use
- `tool_choice: "NONE"` - Prevent tool use
- `strict_tools: true` - Enforce strict schema adherence

**Decision**: Use Cohere v2 Chat API with tools parameter for native tool support.

---

### RQ-2: What Python SDK pattern should we use?

**Question**: How to initialize and use the Cohere Python SDK for tool-enabled chat?

**Findings**:

**Installation**:
```bash
pip install cohere
```

**Basic Usage**:
```python
import os
from cohere import Client

# Initialize client
client = Client(api_key=os.environ["COHERE_API_KEY"])

# Define tools
tools = [
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Add a new task to the todo list",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Task title"},
                    "description": {"type": "string", "description": "Optional details"}
                },
                "required": ["title"]
            }
        }
    }
]

# Make chat request with tools
response = client.chat(
    model="command-r-plus",
    messages=[
        {"role": "system", "content": "You are a task assistant..."},
        {"role": "user", "content": "Add a task to buy groceries"}
    ],
    tools=tools,
    temperature=0.3
)

# Check for tool calls
if response.finish_reason == "TOOL_CALL":
    tool_calls = response.message.tool_calls
    # Execute tools and continue conversation
```

**Multi-Turn Tool Loop**:
```python
messages = [{"role": "user", "content": user_input}]

for _ in range(MAX_ITERATIONS):
    response = client.chat(model="command-r-plus", messages=messages, tools=tools)

    if response.finish_reason != "TOOL_CALL":
        break  # Done

    # Process tool calls
    tool_results = []
    for call in response.message.tool_calls:
        result = execute_tool(call.function.name, call.function.arguments)
        tool_results.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": json.dumps(result)
        })

    # Add assistant message and tool results
    messages.append({"role": "assistant", "tool_calls": response.message.tool_calls})
    messages.extend(tool_results)

final_response = response.message.content
```

**Decision**: Use `cohere.Client` with multi-turn loop pattern for tool execution.

---

### RQ-3: How to implement MCP tools for task operations?

**Question**: What's the best pattern for defining MCP-compatible tools that map to existing endpoints?

**Findings**:

**Option A: Direct Database Access**
- Tools directly query/modify database
- Violates Constitution Principle III (Tool-Driven Behavior)
- Rejected

**Option B: Internal Function Calls**
- Tools call Python functions that replicate endpoint logic
- Code duplication, maintenance burden
- Rejected

**Option C: HTTP Calls to Own Endpoints**
- Tools make HTTP requests to existing REST endpoints
- Clean separation, uses validated endpoint logic
- Small overhead but ensures consistency
- **Selected**

**Implementation Pattern**:
```python
import httpx

class MCPToolExecutor:
    def __init__(self, base_url: str, auth_token: str):
        self.base_url = base_url
        self.headers = {"Authorization": f"Bearer {auth_token}"}

    async def add_task(self, title: str, description: str = None) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/tasks",
                json={"title": title, "description": description},
                headers=self.headers
            )
            return response.json()

    async def list_tasks(self, completed: bool = None) -> dict:
        params = {}
        if completed is not None:
            params["completed"] = completed
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/tasks",
                params=params,
                headers=self.headers
            )
            return response.json()
```

**Alternative Considered**: Using dependency injection to call service layer directly. Rejected because it tightly couples agent to backend internals.

**Decision**: Tools execute via HTTP calls to existing REST endpoints for clean separation.

---

### RQ-4: How to handle conversation state statelessly?

**Question**: How to maintain conversation context without server-side session state?

**Findings**:

**Option A: Client-Side State Only**
- Frontend sends full message history with each request
- Large payloads, no persistence across devices
- Rejected

**Option B: Database-Backed Conversations**
- Store messages in database with conversation_id
- Frontend only sends conversation_id
- Backend fetches history, appends new messages
- **Selected**

**Database Schema**:
```python
class Conversation(SQLModel, table=True):
    id: str = Field(primary_key=True, default_factory=uuid4)
    user_id: str = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Message(SQLModel, table=True):
    id: int = Field(primary_key=True)
    conversation_id: str = Field(foreign_key="conversation.id", index=True)
    role: str  # "user", "assistant", "tool"
    content: str
    tool_calls: Optional[str] = None  # JSON if role="assistant" with tools
    tool_call_id: Optional[str] = None  # If role="tool"
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

**Flow**:
1. Request includes `conversation_id` (or null for new conversation)
2. Backend fetches messages for conversation_id
3. Constructs Cohere messages array from history
4. Processes request, appends new messages to database
5. Returns response with conversation_id

**Stateless Verification**: Each request is independent - backend holds no in-memory state between requests.

**Decision**: Use database-backed conversations with conversation_id for stateless operation.

---

### RQ-5: How to handle ambiguous commands safely?

**Question**: What patterns prevent unintended destructive actions?

**Findings**:

**Pattern 1: List-Before-Act**
- Before modifying by reference (e.g., "delete the groceries task"), first list matching tasks
- If multiple matches, ask user to clarify
- Implementation: Agent calls `list_tasks` before `delete_task` when task reference is ambiguous

**Pattern 2: Confirmation for Destructive Actions**
- System prompt instructs agent to confirm before delete operations
- Agent responds with "Are you sure you want to delete X?" before executing

**Pattern 3: Intent Classification Confidence**
- If confidence is low, agent asks for clarification
- "I'm not sure what you mean. Did you want to add a task or complete one?"

**Implementation**:
- System prompt includes explicit guidelines
- Tool definitions include clear descriptions
- Agent runner limits destructive operations in single turn

**Decision**: Combine all three patterns via system prompt and agent runner logic.

---

## Summary of Decisions

| Area | Decision | Rationale |
|------|----------|-----------|
| API | Cohere v2 Chat API | Native tool support, good documentation |
| SDK | cohere.Client | Official Python SDK |
| Tool Execution | HTTP calls to REST endpoints | Clean separation, validated logic |
| State | Database-backed conversations | Stateless compliance, persistence |
| Safety | List-before-act + confirmation | Prevent unintended destructive actions |

## References

- [Cohere Chat API Reference](https://docs.cohere.com/reference/chat)
- [Cohere Python SDK](https://github.com/cohere-ai/cohere-python)
- Phase III Constitution (../../../.specify/memory/constitution.md)
