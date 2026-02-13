# Quickstart: Cohere AI Agent

**Feature**: 006-cohere-agent
**Date**: 2026-02-09

## Prerequisites

1. Python 3.11+ installed
2. Existing backend setup from previous specs
3. Cohere API key

## Setup Steps

### 1. Get Cohere API Key

1. Sign up at [cohere.com](https://cohere.com)
2. Navigate to API Keys section
3. Create a new API key
4. Copy the key (starts with `co_`)

### 2. Configure Environment

Add to `backend/.env`:

```bash
# Cohere Configuration
COHERE_API_KEY=co_your_api_key_here
COHERE_MODEL=command-r-plus
COHERE_MAX_TOKENS=1024
COHERE_TEMPERATURE=0.3

# Agent Configuration
AGENT_MAX_TOOL_ITERATIONS=5
```

### 3. Install Dependencies

```bash
cd backend
pip install cohere httpx
```

Or add to `requirements.txt`:

```text
cohere>=5.0.0
httpx>=0.27.0
```

### 4. Run Database Migration

The agent requires new tables for conversations and messages:

```bash
# Tables will be created automatically on startup via SQLModel
# No explicit migration needed for development
```

### 5. Verify Setup

```bash
# Start the backend
cd backend
uvicorn app.main:app --reload

# Test health endpoint
curl http://localhost:8000/health
```

## Test the Agent

### Via curl

```bash
# Get auth token first (login)
TOKEN="your_jwt_token_here"

# Send a chat message
curl -X POST http://localhost:8000/api/user123/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Add a task to buy groceries"}'
```

### Expected Response

```json
{
  "message": "I've added 'Buy groceries' to your task list.",
  "tool_calls": [
    {
      "id": "call_001",
      "name": "add_task",
      "arguments": {"title": "Buy groceries"}
    }
  ],
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Continue Conversation

```bash
curl -X POST http://localhost:8000/api/user123/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Show me my tasks",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

## Common Commands

| User Says | Agent Does |
|-----------|------------|
| "Add a task to buy groceries" | Calls `add_task` tool |
| "Show my tasks" | Calls `list_tasks` tool |
| "Mark groceries as done" | Calls `list_tasks` then `complete_task` |
| "Delete the completed tasks" | Calls `list_tasks` then `delete_task` for each |

## Troubleshooting

### "COHERE_API_KEY not set"

Ensure the environment variable is set:

```bash
export COHERE_API_KEY=co_your_key
# Or add to .env file
```

### "Rate limited"

Cohere has rate limits. Wait and retry, or upgrade your plan.

### "Tool call failed"

Check backend logs for specific error. Common causes:
- Database connection issues
- Invalid task ID
- Permission denied

## Next Steps

1. Run `/sp.tasks` to generate implementation tasks
2. Implement agent runner (`backend/app/agent/runner.py`)
3. Define MCP tools (`backend/app/agent/tools.py`)
4. Create chat endpoint (`backend/app/api/routes/chat.py`)
5. Test with frontend chat interface (005-chat-interface)
