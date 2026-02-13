<!--
  ============================================================================
  SYNC IMPACT REPORT
  ============================================================================
  Version Change: 1.0.0 → 2.0.0 (MAJOR bump)

  Rationale: Complete governance redefinition for Phase III - AI-native
  architecture with new principles (Agent-First, Stateless, Tool-Driven).
  This is a backward-incompatible change from Phase II's web-app-focused
  constitution.

  Modified Principles:
  - Spec-First Development → Spec-Driven Development (refined scope)
  - Determinism → Stateless by Design (architecture focus)
  - Separation of Concerns → retained, enhanced for agent layers
  - (NEW) Agent-First Architecture
  - (NEW) Tool-Driven Behavior

  Removed Sections:
  - Backend Constraints (moved to Technology Constraints)
  - Frontend Constraints (replaced with ChatKit)
  - Authentication & Security Rules (integrated into Quality Standards)

  Added Sections:
  - Quality Standards (AI & Agent Logic, Backend & MCP, API Design)
  - Technology Constraints (comprehensive stack definition)
  - Validation & Acceptance Criteria
  - Explicit Non-Goals

  Templates Requiring Updates:
  - ✅ plan-template.md: Constitution Check aligns with new principles
  - ✅ spec-template.md: Requirements structure compatible
  - ✅ tasks-template.md: Phase structure compatible with MCP-driven tasks

  Deferred Items: None
  ============================================================================
-->

# Phase III Constitution – AI-Powered Todo Chatbot

## Core Principles

### I. Agent-First Architecture
The AI agent is the primary decision-maker in the system. The backend serves only
as a routing layer and MUST NOT contain task business logic. All task operations
MUST flow through MCP tools. The agent orchestrates user intent into deterministic
tool invocations.

**Rationale**: Centralizing decision-making in the agent ensures consistent behavior,
clear audit trails, and separation between orchestration (agent) and execution (MCP).

### II. Stateless by Design
No in-memory or server-held session state is permitted. Every request MUST be
independently reproducible given the same inputs. All state—including tasks,
conversations, and messages—MUST be persisted in the database.

**Rationale**: Statelessness enables horizontal scaling, simplifies debugging, and
ensures conversation context survives server restarts without complex session management.

### III. Tool-Driven Behavior
Agents MUST never manipulate data directly. All task mutations MUST occur through
MCP tools. MCP tools MUST be deterministic, auditable, and minimal in scope. Each
tool performs exactly one well-defined operation.

**Rationale**: Tool-driven architecture provides observability, enables replay/debugging,
and ensures all mutations are traceable and reversible.

### IV. Spec-Driven Development
Every implementation artifact MUST trace back to a specification. No manual coding
outside Claude Code execution is permitted. Any change requires updating specs first.
The workflow is mandatory: specify → plan → task → implement.

**Rationale**: Spec-driven development ensures reproducibility, auditability, and
alignment between documentation and implementation.

### V. Separation of Concerns
UI, Agent logic, and MCP/Backend are defined in separate specifications. No
cross-layer responsibility leakage is permitted. Each spec MUST be independently
reviewable and testable.

**Rationale**: Clear boundaries prevent coupling, enable parallel development, and
ensure each layer can evolve independently.

## Quality Standards

### AI & Agent Logic
- Deterministic tool invocation for clear intents
- Graceful handling of ambiguity and errors
- Mandatory confirmation after every mutating action
- Agent MUST explain tool selection reasoning when ambiguous

### Backend & MCP
- MCP tools MUST strictly follow declared schemas
- Stateless request lifecycle MUST be enforced
- Database is the single source of truth
- Tool responses MUST include operation metadata for debugging

### API Design
- Single conversational endpoint for all interactions
- Clear request and response contracts
- Tool calls returned for observability and debugging
- All errors MUST include actionable context

## Technology Constraints

| Layer | Technology | Notes |
|-------|------------|-------|
| Frontend | OpenAI ChatKit | Conversational UI only |
| Backend | Python FastAPI | Routing and MCP hosting |
| AI Framework | OpenAI Agents SDK | Agent orchestration |
| MCP Server | Official MCP SDK | Tool definitions and execution |
| ORM | SQLModel | Database models |
| Database | Neon Serverless PostgreSQL | Persistent state |
| Authentication | Better Auth | User identity |

No substitutions are allowed without explicit justification in specifications.

## Development Rules

### Mandatory Workflow
1. **Specify**: Define requirements in `/specs/<feature>/spec.md`
2. **Plan**: Create architecture in `/specs/<feature>/plan.md`
3. **Task**: Generate tasks in `/specs/<feature>/tasks.md`
4. **Implement**: Execute via Claude Code

### Prohibited Actions
- Skipping workflow steps
- Manual coding outside Claude Code
- Hardcoded credentials or secrets
- Direct database manipulation by agents
- Undocumented logic in any layer
- Deviating from declared technology stack

## Validation & Acceptance Criteria

Phase III is successful only if ALL of the following are true:

- [ ] Tasks can be fully managed via natural language
- [ ] Agent correctly selects and invokes MCP tools
- [ ] Conversation context survives server restarts
- [ ] Backend remains stateless under all conditions
- [ ] Implementation exactly matches specifications
- [ ] Codebase is modular, clean, and spec-aligned

Violation of any core principle invalidates the phase.

## Explicit Non-Goals

The following are explicitly out of scope for Phase III:

- Model fine-tuning or custom training
- Advanced long-term agent memory systems
- Ethical or bias analysis
- Vendor or product comparisons
- Voice or real-time streaming interfaces

## Governance

This constitution supersedes all other project practices for Phase III. Amendments
require:
1. Documentation of the proposed change
2. Impact analysis on existing specs and implementations
3. Approval via PHR record
4. Migration plan if backward-incompatible

All specifications, plans, and implementations MUST verify compliance with this
constitution. Complexity MUST be justified against these principles.

Use `CLAUDE.md` for runtime development guidance and agent-specific instructions.

**Version**: 2.0.0 | **Ratified**: 2026-02-09 | **Last Amended**: 2026-02-09
