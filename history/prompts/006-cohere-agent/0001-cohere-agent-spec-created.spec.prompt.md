---
id: 1
title: Cohere Agent Spec Created
stage: spec
date: 2026-02-09
surface: agent
model: claude-sonnet-4-5-20250929
feature: 006-cohere-agent
branch: 006-cohere-agent
user: user
command: /sp.specify
labels: ["spec", "cohere-agent", "ai-agent", "mcp", "phase3"]
links:
  spec: specs/006-cohere-agent/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/006-cohere-agent/spec.md
  - specs/006-cohere-agent/checklists/requirements.md
tests:
  - none
---

## Prompt

/sp.specify

# Spec 6: AI Agent (Cohere)

## Purpose
Implement the AI agent using **Cohere API** for natural language todo management.
The agent interprets user commands and calls MCP tools, without using OpenAI Agents SDK.

---

## Scope

### In Scope
- Cohere API integration
- Intent parsing from natural language
- Mapping user input to MCP tools
- Multi-step tool execution
- Action confirmations and error handling
- Use environment variable for Cohere API key

### Out of Scope
- MCP tool logic (handled in Spec 7)
- Frontend/UI rendering
- Database logic (handled via MCP tools)

---

## Agent Responsibilities
- Interpret user natural language commands
- Call appropriate MCP tools with correct parameters
- Provide friendly confirmation messages
- Handle ambiguous or multi-step commands
- Never manipulate task data directly
- Ensure stateless execution

---

## Tool Mapping

| User Intent           | Agent Action      |
|----------------------|-----------------|
| Add / remember task   | `add_task`      |
| List / show tasks     | `list_tasks`    |
| Complete task         | `complete_task` |
| Delete task           | `delete_task`   |
| Update task           | `update_task`   |

---

## Environment Variables

| Variable Name               | Description                                     |
|-----------------------------|-------------------------------------------------|
| COHERE_API_KEY              | API key for authenticating Cohere requests     |

---

## Error Handling
- Clarify intent if ambiguous
- Return friendly error messages if tool fails
- Never bypass MCP tools for task operations

---

## Acceptance Criteria
- Cohere API is used for all reasoning
- Correct MCP tool called per user intent
- Multi-step commands handled correctly
- User receives clear [truncated]

## Response snapshot

Created AI Agent (Cohere) specification using Cohere API for natural language processing.

**Key deliverables:**
- 6 user stories covering intent interpretation, tool calling, confirmations, ambiguity, multi-step, and errors
- 13 functional requirements with clear behavioral rules
- 6 measurable success criteria (technology-agnostic)
- Tool mapping table: add_task, list_tasks, complete_task, delete_task, update_task
- Environment variable: COHERE_API_KEY

**Technology Deviation:**
This spec uses Cohere API instead of OpenAI Agents SDK as specified in the constitution. This is documented as a user-requested exception.

**Checklist validation:** All 16 items PASS

## Outcome

- ✅ Impact: Complete AI agent specification with Cohere API ready for planning
- 🧪 Tests: none (specification phase)
- 📁 Files: specs/006-cohere-agent/spec.md, specs/006-cohere-agent/checklists/requirements.md
- 🔁 Next prompts: /sp.plan to create implementation plan
- 🧠 Reflection: Spec follows agent-first architecture; Cohere API deviates from constitution (documented)

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): Checklist validation PASS (16/16 items)
- Prompt variant (if applicable): standard /sp.specify with technology deviation
- Next experiment (smallest change to try): Validate Cohere API tool-calling capabilities
