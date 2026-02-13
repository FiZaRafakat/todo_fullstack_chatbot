---
id: 1
title: Initialize Phase II Constitution
stage: constitution
date: 2026-02-05
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: master
user: user
command: /sp.constitution
labels: ["constitution", "initialization", "hackathon", "phase2"]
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

Project: Phase II – Todo Full-Stack Web Application (Hackathon)

Purpose:
Transform a console-based todo application into a production-grade, multi-user,
full-stack web application using a strictly spec-driven, agentic development workflow.
All development must be traceable, reproducible, and judgeable.

Core principles:
- Spec-first development: No implementation without an approved spec
- Determinism: Same spec must always lead to the same system behavior
- Separation of concerns: Features, auth, API, database, and UI are isolated in specs
- Zero manual coding: All code is generated via Claude Code
- Auditability: Every decision traceable to a spec or constitution rule

Development standards:
- All behavior must be defined in markdown specs under /specs
- Specs must be written before any plan or implementation
- Plans must reference specs explicitly (e.g. @specs/features/task-crud.md)
- Code generation must follow CLAUDE.md instructions at all levels
- No undocumented logic is allowed in frontend or backend

Spec structure requirements:
- Feature specs define WHAT (user stories, rules, acceptance criteria)
- API specs define CONTRACTS (routes, payloads, auth requirements)
- Database specs define DATA (schema, constraints, relations)
- UI specs define INTERACTION (pages, components, states)
- No spec may mix responsibilities across layers

Authentication & security rules:
- All API endpoints require JWT authentication
- JWT must be issued by Better Auth on the frontend
- Backend must verify JWT using a shared secret
- User identity must be derived from JWT, not request body
- Data access must be strictly scoped to authenticated user
- Unauthorized access must return HTTP 401 or 403 explicitly

Backend constraints:
- Framework: FastAPI only
- ORM: SQLModel only
- Database: Neon Serverless PostgreSQL
- All routes must live under /api/
- All database access must be filtered by authenticated user_id
- Errors must use HTTPException with explicit status codes

Frontend constraints:
- Framework: Next.js 16+ with App Router
- Styling: Tailwind CSS only
- API access via centralized client module
- JWT must be attached via Authorization header
- Client components only when required
- No direct database or backend logic in frontend

Agentic workflow constraints:
- Order is mandatory: Spec → Plan → Tasks → Implementation
- Skipping steps is a violation
- Mixing multiple specs in one implementation pass is prohibited
- Each spec iteration must be complete before moving to the next
- Refactors require spec updates first

Evaluation criteria (hackathon):
- Correctness: Features behave exactly as specified
- Isolation: Users can only access their own data
- Consistency: Frontend, backend, and database align with specs
- Reproducibility: Project can be regenerated from specs alone
- Clarity: Judges can understand system behavior by reading specs

Prohibited actions:
- Manual edits to generated code
- Hardcoded user IDs
- Auth checks in frontend only
- Hidden logic not documented in specs
- Skipping error handling
- Deviating from declared tech stack

Success criteria:
- All Phase II requirements implemented via specs
- All API endpoints secured with JWT
- Multi-user task isolation enforced at every layer
- Project can be rebuilt from scratch using specs + Claude Code
- No undocumented behavior detected during review

## Response snapshot

Constitution created for Phase II hackathon todo application. Documented all core principles including spec-first development, authentication/security rules, tech stack constraints (FastAPI/SQLModel/Neon backend, Next.js/Tailwind frontend), and agentic workflow requirements. Constitution establishes mandatory Spec → Plan → Tasks → Implementation order and prohibits manual code edits or undocumented logic.

## Outcome

- ✅ Impact: Project constitution established with all Phase II hackathon requirements
- 🧪 Tests: No tests (constitutional document)
- 📁 Files: Created .specify/memory/constitution.md
- 🔁 Next prompts: Begin feature spec creation under /specs, starting with authentication or core task CRUD
- 🧠 Reflection: Constitution provides clear guardrails for spec-driven development with explicit tech stack and security requirements

## Evaluation notes (flywheel)

- Failure modes observed: None (initial constitution)
- Graders run and results (PASS/FAIL): N/A (constitutional document)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Create first feature spec following constitution structure
