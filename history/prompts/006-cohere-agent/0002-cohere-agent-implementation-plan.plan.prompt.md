---
id: "0002"
title: "Cohere Agent Implementation Plan"
stage: plan
date: 2026-02-09
surface: agent
model: claude-sonnet-4-5
feature: 006-cohere-agent
branch: 005-chat-interface
user: developer
command: /sp.plan
labels: ["cohere", "agent", "mcp-tools", "chat", "planning"]
links:
  spec: specs/006-cohere-agent/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/006-cohere-agent/plan.md
  - specs/006-cohere-agent/research.md
  - specs/006-cohere-agent/data-model.md
  - specs/006-cohere-agent/contracts/chat.yaml
  - specs/006-cohere-agent/quickstart.md
  - CLAUDE.md
tests:
  - N/A (planning phase - no code implemented yet)
---

## Prompt

```text
# Plan: Spec 6 – Cohere AI Agent

## Architecture

Frontend → Chat API → Cohere Agent → MCP Tools → Response

---

## Phases

### 1. Agent Setup

* Initialize **Cohere client** via environment variable:

```python
import os
from cohere import Client

COHERE_API_KEY = os.environ["COHERE_API_KEY"]
cohere_client = Client(COHERE_API_KEY)
```

* Configure system prompt / instructions

### 2. Intent Parsing

* Map natural language commands to MCP tools (add_task, list_tasks, etc.)
* Handle ambiguous or multi-step commands

### 3. Tool Orchestration

* Route commands to MCP tools manually
* Support sequential or multi-tool calls
* Aggregate responses for user-friendly confirmation

### 4. Response Generation

* Generate clear confirmations
* Handle errors gracefully

### Key Decisions

* Use Cohere API instead of OpenAI SDK
* Stateless execution for scalability
* API key via environment variable

### Testing

* Verify commands → correct tool mapping
* Test multi-step flows
* Confirm COHERE_API_KEY is read from environment
```

## Response snapshot

Created comprehensive implementation plan for Cohere AI Agent (Spec 006):

**Plan Summary:**
- Defined 4-phase architecture: Agent Setup → Intent Parsing → Tool Orchestration → Response Generation
- Documented Cohere v2 Chat API tool_use patterns with Python SDK examples
- Designed 5 MCP tools mapping to existing Task CRUD endpoints (add_task, list_tasks, get_task, complete_task, delete_task)
- Created database schema for stateless conversation management (Conversation, Message tables)
- Defined OpenAPI contract for POST /api/{user_id}/chat endpoint
- Established safety patterns: list-before-act, confirmation for destructive actions

**Key Artifacts Created:**
1. `plan.md` - Full implementation plan with constitution check, architecture, and phases
2. `research.md` - Research findings on Cohere API, tool patterns, and state management
3. `data-model.md` - SQLModel entity definitions for Conversation, Message, and agent types
4. `contracts/chat.yaml` - OpenAPI 3.1 schema for chat endpoint
5. `quickstart.md` - Setup and testing guide

**Technology Deviation:** Using Cohere API instead of OpenAI Agents SDK per user request. Core principles (Agent-First, Stateless, Tool-Driven) preserved.

## Outcome

- ✅ Impact: Complete implementation plan ready for task generation
- 🧪 Tests: N/A (planning phase)
- 📁 Files: 6 files created/modified
- 🔁 Next prompts: Run `/sp.tasks` to generate implementation tasks
- 🧠 Reflection: Plan successfully captures Cohere-specific patterns while maintaining constitution compliance

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A (planning)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Implement agent runner with mocked Cohere responses for testing
