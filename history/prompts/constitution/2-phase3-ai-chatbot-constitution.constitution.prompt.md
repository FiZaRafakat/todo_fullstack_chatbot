---
id: 2
title: Phase III AI Chatbot Constitution
stage: constitution
date: 2026-02-09
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: user
command: /sp.constitution
labels: ["constitution", "phase3", "ai-chatbot", "mcp", "agents"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - none
---

## Prompt

/sp.constitution

# Phase III Constitution – AI-Powered Todo Chatbot

## Project
Phase III – Conversational AI Todo Management using MCP and Agentic Dev Stack

## Objective
Transform the existing Todo application into an AI-native system where users manage tasks through natural language, using a stateless, tool-driven agent architecture.

This phase is evaluated on architecture correctness, agent behavior clarity, statelessness, and strict process discipline.

---

## Core Principles

### 1. Agent-First Architecture
- The AI agent is the primary decision-maker.
- Backend routes requests only; it must not contain task business logic.
- All task operations must go through MCP tools.

### 2. Stateless by Design
- No in-memory or server-held session state.
- Every request must be independently reproducible.
- All state (tasks, conversations, messages) is persisted in the database.

### 3. Tool-Driven Behavior
- Agents must never manipulate data directly.
- All task mutations must occur through MCP tools.
- MCP tools must be deterministic, auditable, and minimal.

### 4. Spec-Driven Development
- Every implementation artifact must trace back to a spec.
- No manual coding outside Claude Code execution.
- Any change requires updating specs first.

### 5. Separation of Concerns
- UI, Agent logic, and MCP/Backend are defined in separate specs.
- No cross-layer responsibility leakage.
- Each spec must be independently reviewable.

---

## Quality Standards

### AI & Agent Logic
- Deterministic tool invocation for clear intents
- Graceful handling of ambiguity and errors
- Mandatory confirmation after every mutating action

### Backend & MCP
- MCP tools must strictly follow declared schemas
- Stateless request lifecycle must be enforced
- Database is the single source of truth

### API Design
- Single conversational endpoint
- Clear request and response contracts
- Tool calls returned for observability and debugging

---

## Technology Constraints

- Frontend: OpenAI ChatKit
- Backend: Python FastAPI
- AI Framework: OpenAI Agents SDK
- MCP Server: Official MCP SDK
- ORM: SQLModel
- Database: Neon Serverless PostgreSQL
- Authentication: Better Auth

No substitutions are allowed without explicit justification in specs.

---

## Development Rules

- Mandatory workflow:
  specify → plan → task → implement
- No skipping steps
- No manual coding
- All prompts and iterations must be reviewable

---

## Validation & Acceptance Criteria

Phase III is successful only if:
- Tasks can be fully managed via natural language
- Agent correctly selects and invokes MCP tools
- Conversation context survives server restarts
- Backend remains stateless under all conditions
- Implementation exactly matches specifications
- Codebase is modular, clean, and spec-aligned

Violation of any core principle invalidates the phase.

---

## Explicit Non-Goals

- Model fine-tuning
- Advanced long-term agent memory systems
- Ethical or bias analysis
- Vendor or product comparisons
- Voice or real-time streaming interfaces

## Response snapshot

Created Phase III Constitution v2.0.0 for AI-Powered Todo Chatbot project.

**Key changes from Phase II:**
- MAJOR version bump (1.0.0 → 2.0.0) due to architectural redefinition
- 5 core principles: Agent-First, Stateless, Tool-Driven, Spec-Driven, Separation of Concerns
- Technology stack: OpenAI ChatKit, FastAPI, OpenAI Agents SDK, MCP SDK, SQLModel, Neon PostgreSQL, Better Auth
- Quality standards for AI/Agent, Backend/MCP, and API Design
- Explicit validation criteria and non-goals defined

**Sync Impact Report included** as HTML comment at top of constitution file documenting all changes.

## Outcome

- ✅ Impact: Complete constitution redefinition for Phase III AI-native architecture
- 🧪 Tests: none (governance document)
- 📁 Files: .specify/memory/constitution.md (created/updated)
- 🔁 Next prompts: /sp.specify to create feature specs for agent, MCP, and UI layers
- 🧠 Reflection: Constitution establishes clear boundaries for agent-first architecture with MCP tool-driven behavior

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): N/A (governance document)
- Prompt variant (if applicable): standard /sp.constitution
- Next experiment (smallest change to try): Validate constitution against first feature spec
