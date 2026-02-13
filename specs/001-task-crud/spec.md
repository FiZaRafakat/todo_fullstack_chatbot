# Spec 1: Task CRUD Domain & REST API (Phase II)

## Project
Phase II – Todo Full-Stack Web Application (Hackathon)

## Target Audience
- Claude Code (agentic code generator)
- Hackathon judges reviewing spec-driven development
- Developers reviewing backend domain behavior

## Focus
Define the **core task management domain** and its **REST API contracts** for a multi-user web application with persistent storage, independent of authentication implementation and UI concerns.

This spec is the single source of truth for:
- Task behavior
- Data ownership rules
- API-level validation
- Backend-side guarantees

---

## Objectives
- Provide deterministic CRUD behavior for tasks
- Enforce strict per-user task isolation
- Enable reproducible backend generation using specs alone
- Serve as a stable foundation for authentication and UI specs

---

## Functional Scope

### Features Included
- Create task
- Read single task
- List tasks (with filtering & sorting)
- Update task
- Delete task
- Toggle task completion

### REST API Coverage
- GET `/api/tasks`
- POST `/api/tasks`
- GET `/api/tasks/{id}`
- PUT `/api/tasks/{id}`
- DELETE `/api/tasks/{id}`
- PATCH `/api/tasks/{id}/complete`

---

## Data Model Requirements

### Task Entity
- Persistent storage using SQLModel
- Each task belongs to exactly one user
- Task ownership is immutable after creation
- Timestamps are system-managed

Required fields:
- `id` (primary key)
- `user_id` (string, required)
- `title` (string, required, 1–200 chars)
- `description` (text, optional, max 1000 chars)
- `completed` (boolean, default false)
- `created_at` (timestamp)
- `updated_at` (timestamp)

---

## Ownership & Isolation Rules (Non-Negotiable)
- A user can only access their own tasks
- `user_id` must not be accepted from request body
- `user_id` is derived from authenticated request context
- Cross-user access attempts return HTTP 403
- Non-existent tasks return HTTP 404

---

## Validation Rules
- Title is required and length-limited
- Description length capped
- Invalid payloads rejected before database operations
- Partial updates allowed, ownership changes prohibited

---

## Error Handling Rules
- Use explicit HTTP status codes
- JSON-formatted error responses
- No silent failures
- No fallback or implicit behavior

---

## Success Criteria
This spec is successful if:
- Claude Code can generate backend CRUD logic using only this spec
- All task operations enforce user isolation
- No undocumented behavior exists in implementation
- API responses are deterministic and spec-compliant
- Hackathon judges can verify correctness by reading this file alone

---

## Constraints
- Backend framework: FastAPI
- ORM: SQLModel
- Database: Neon Serverless PostgreSQL
- All endpoints under `/api/`
- Authentication assumed but not implemented here
- Markdown format only

---

## Not Building (Explicitly Out of Scope)
- User signup or login flows
- JWT creation or verification
- Better Auth configuration
- Frontend pages or components
- UI/UX decisions
- Styling or responsiveness
- Background jobs or notifications
- Soft-delete or archive logic

---

## Dependencies
- Authenticated request context provides `user_id`
- Database connection configured via environment variables

---

## Definition of Done
- All CRUD endpoints implemented as specified
- Ownership enforced on every operation
- Validation and errors handled per spec
- Backend behavior fully reproducible from this document
