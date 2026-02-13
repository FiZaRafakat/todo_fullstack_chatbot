---
description: "Task list for Authentication & JWT Security implementation"
---

# Tasks: Authentication & JWT Security

**Input**: Design documents from `/specs/002-jwt-auth/`
**Prerequisites**: plan.md, spec.md

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

**Tests**: Tests are explicitly part of the specification (Phase 5 integration tests), so test tasks are included.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## User Story Mapping

Based on the spec's functional scope and plan's execution phases:

- **US1 (P1)**: Secure API Access with JWT - Backend JWT verification (Phases 1-2)
- **US2 (P2)**: Seamless Frontend Integration - Better Auth + API client (Phases 3-4)
- **US3 (P3)**: Token Lifecycle Management - Integration testing & hardening (Phases 5-6)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and shared secret configuration

- [X] T001 Update backend/.env.example to add BETTER_AUTH_SECRET placeholder
- [ ] T002 [P] Create frontend/.env.local.example with BETTER_AUTH_SECRET placeholder
- [X] T003 [P] Update backend/README.md with secret generation instructions (openssl rand -base64 32)
- [ ] T004 [P] Update frontend/README.md (create if needed) with setup instructions

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Backend JWT infrastructure that MUST be complete before any user story

**⚠️ CRITICAL**: Backend JWT verification must work before frontend integration

- [X] T005 Add python-jose[cryptography] to backend/requirements.txt
- [X] T006 Update backend/app/config.py to add BETTER_AUTH_SECRET and JWT_EXPIRY_DAYS settings
- [X] T007 Add startup validation in backend/app/config.py to fail if BETTER_AUTH_SECRET is missing
- [X] T008 Create backend/app/auth/__init__.py (empty package marker)

**Checkpoint**: Backend configuration ready for JWT verification module

---

## Phase 3: User Story 1 - Secure API Access with JWT (Priority: P1) 🎯 MVP

**Goal**: Backend verifies JWT tokens and enforces authenticated access to all `/api/*` routes

**Independent Test**:
- Valid JWT → 200 with tasks
- Invalid JWT → 401
- Expired JWT → 401
- Missing JWT → 401
- Cross-user JWT → 403 when accessing another user's task

### Implementation for User Story 1

- [X] T009 [P] [US1] Create backend/app/auth/jwt_handler.py with decode_jwt(token, secret) function
- [X] T010 [P] [US1] Add extract_user_id(payload) function to backend/app/auth/jwt_handler.py
- [X] T011 [US1] Add verify_jwt_token(token) function to backend/app/auth/jwt_handler.py (calls decode + extract)
- [X] T012 [US1] Update backend/app/api/deps.py get_current_user_id() to extract token from Authorization header
- [X] T013 [US1] Update backend/app/api/deps.py get_current_user_id() to call verify_jwt_token() for verification
- [X] T014 [US1] Add 401 error handling for missing Authorization header in backend/app/api/deps.py
- [X] T015 [US1] Add 401 error handling for invalid/expired JWT in backend/app/api/deps.py with descriptive messages
- [X] T016 [US1] Add structured logging for 401 authentication failures in backend/app/api/deps.py
- [X] T017 [US1] Remove X-User-Id header stub from backend/app/api/deps.py (replace with JWT-only)
- [ ] T018 [US1] Verify existing task CRUD endpoints still work (they use get_current_user_id dependency)

**Checkpoint**: Backend rejects all unauthenticated requests, extracts user_id from valid JWT only

---

## Phase 4: User Story 2 - Seamless Frontend Integration (Priority: P2)

**Goal**: Frontend issues JWTs via Better Auth and automatically attaches them to all API calls

**Independent Test**:
- User can signup/login via Better Auth
- JWT is stored after login
- All API requests include Authorization header
- User can perform CRUD operations on tasks without re-authenticating
- Logout removes JWT

### Implementation for User Story 2

#### Part A: Next.js Project Setup

- [ ] T019 [P] [US2] Initialize Next.js 16+ project in frontend/ directory (if not exists): npx create-next-app@latest
- [ ] T020 [P] [US2] Install Better Auth packages: npm install better-auth @better-auth/jwt
- [ ] T021 [P] [US2] Create frontend/src/lib/ directory for shared modules
- [ ] T022 [P] [US2] Create frontend/tsconfig.json with path aliases (@/lib, @/app)

#### Part B: Better Auth Configuration

- [ ] T023 [US2] Create frontend/src/lib/auth.ts with Better Auth client configuration
- [ ] T024 [US2] Enable JWT plugin in frontend/src/lib/auth.ts with HS256 algorithm
- [ ] T025 [US2] Configure JWT claims in frontend/src/lib/auth.ts (sub/user_id, email, iat, exp)
- [ ] T026 [US2] Set JWT expiration to 7 days in frontend/src/lib/auth.ts (from env var)
- [ ] T027 [US2] Load BETTER_AUTH_SECRET from environment in frontend/src/lib/auth.ts
- [ ] T028 [US2] Add startup validation to fail if BETTER_AUTH_SECRET missing

#### Part C: Authentication Pages

- [ ] T029 [P] [US2] Create frontend/src/app/auth/login/page.tsx with Better Auth login UI
- [ ] T030 [P] [US2] Create frontend/src/app/auth/signup/page.tsx with Better Auth signup UI
- [ ] T031 [P] [US2] Update frontend/src/app/layout.tsx to wrap with Better Auth provider

#### Part D: API Client with JWT

- [ ] T032 [US2] Create frontend/src/lib/api-client.ts with custom fetch wrapper
- [ ] T033 [US2] Implement JWT retrieval from Better Auth session in frontend/src/lib/api-client.ts
- [ ] T034 [US2] Add Authorization header injection in frontend/src/lib/api-client.ts (Bearer <token>)
- [ ] T035 [US2] Add 401 response handler in frontend/src/lib/api-client.ts (redirect to /auth/login)
- [ ] T036 [US2] Export typed API client functions in frontend/src/lib/api-client.ts (getTasks, createTask, etc.)

#### Part E: Protected Tasks Page

- [ ] T037 [US2] Create frontend/src/app/tasks/page.tsx with task list UI
- [ ] T038 [US2] Integrate API client in frontend/src/app/tasks/page.tsx to fetch tasks
- [ ] T039 [US2] Add task creation form in frontend/src/app/tasks/page.tsx using API client
- [ ] T040 [US2] Add task update/delete actions in frontend/src/app/tasks/page.tsx using API client

**Checkpoint**: Users can login, and all task operations work seamlessly with automatic JWT attachment

---

## Phase 5: User Story 3 - Token Lifecycle Management (Priority: P3)

**Goal**: JWT expiration enforced, integration tests verify all scenarios, route protection implemented

**Independent Test**:
- JWT expires after configured period (7 days default)
- Expired JWT returns 401
- Frontend redirects to login on 401
- Protected routes require authentication
- All auth scenarios work end-to-end

### Implementation for User Story 3

#### Part A: Route Protection

- [ ] T041 [US3] Create frontend/src/middleware.ts for Next.js middleware
- [ ] T042 [US3] Add authentication check in frontend/src/middleware.ts using Better Auth
- [ ] T043 [US3] Configure protected routes in frontend/src/middleware.ts (/tasks, /api/*)
- [ ] T044 [US3] Add redirect logic for unauthenticated users to /auth/login

#### Part B: Integration Tests

- [ ] T045 [P] [US3] Create backend/tests/test_auth.py file
- [ ] T046 [P] [US3] Add JWT test fixtures in backend/tests/conftest.py (valid JWT, expired JWT, invalid JWT)
- [ ] T047 [US3] Write test for valid JWT allows access in backend/tests/test_auth.py
- [ ] T048 [US3] Write test for invalid JWT returns 401 in backend/tests/test_auth.py
- [ ] T049 [US3] Write test for expired JWT returns 401 in backend/tests/test_auth.py
- [ ] T050 [US3] Write test for missing Authorization header returns 401 in backend/tests/test_auth.py
- [ ] T051 [US3] Write test for cross-user access returns 403 in backend/tests/test_auth.py
- [ ] T052 [US3] Verify existing Task CRUD tests pass with JWT authentication enabled

#### Part C: Token Lifecycle

- [ ] T053 [US3] Verify JWT expiration configuration is loaded from environment variable
- [ ] T054 [US3] Test JWT expiration behavior (create token with short TTL, verify 401 after expiry)
- [ ] T055 [US3] Test frontend logout clears JWT and redirects to login

**Checkpoint**: All authentication scenarios verified, token lifecycle working correctly

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Security hardening, performance validation, production readiness

- [ ] T056 [P] Add error handling for malformed JWT in backend/app/auth/jwt_handler.py (return 401 "invalid token format")
- [ ] T057 [P] Add error handling for invalid JWT signature in backend/app/auth/jwt_handler.py (return 401 "invalid signature")
- [ ] T058 [P] Add error handling for missing JWT claims in backend/app/auth/jwt_handler.py (return 401 "missing required claims")
- [ ] T059 [P] Verify all error responses follow JSON format {"detail": "message"} in backend/app/api/deps.py
- [ ] T060 [P] Add logging for all authentication failures with context (user attempt, reason) in backend/app/api/deps.py
- [ ] T061 Security audit: verify user_id NEVER accepted from request body or query params (grep codebase)
- [ ] T062 Security audit: attempt auth bypass scenarios (direct API calls, token manipulation)
- [ ] T063 Performance profiling: measure JWT verification latency (should be < 10ms)
- [ ] T064 Load testing: verify backend handles 1000+ concurrent authenticated requests
- [ ] T065 Update backend/README.md with JWT authentication documentation
- [ ] T066 Update frontend/README.md with Better Auth setup and usage instructions
- [ ] T067 Add troubleshooting section to documentation for common auth errors

**Checkpoint**: Production-ready authentication with comprehensive security and performance validation

---

## Dependencies

### User Story Completion Order

```
Phase 1 (Setup) → Phase 2 (Foundation) → Phase 3 (US1) 🎯 MVP
                                      ↓
                                   Phase 4 (US2)
                                      ↓
                                   Phase 5 (US3)
                                      ↓
                                   Phase 6 (Polish)
```

### Story Dependencies

- **US1 (Backend JWT)**: Depends on Foundation (Phase 2) only - can be MVP for backend security
- **US2 (Frontend Integration)**: Depends on US1 (needs working backend JWT verification)
- **US3 (Lifecycle & Testing)**: Depends on US2 (needs full frontend/backend integration)

**Note**: US1 can be fully tested independently using curl/Postman with manually created JWTs. US2 requires US1 to be complete. US3 requires both US1 and US2.

---

## Parallel Execution Examples

### During Setup (Phase 1)
Run in parallel:
```
T002 (frontend env), T003 (backend README), T004 (frontend README)
```

### During Foundation (Phase 2)
All sequential due to dependencies on config.py

### During US1 (Phase 3)
Run in parallel after T008 completes:
```
T009 (decode_jwt) + T010 (extract_user_id)
```

### During US2 - Part A (Phase 4)
Run in parallel:
```
T019 (Next.js init) + T020 (install packages) + T021 (create lib dir) + T022 (tsconfig)
```

### During US2 - Part C (Phase 4)
Run in parallel after T028 completes:
```
T029 (login page) + T030 (signup page) + T031 (layout update)
```

### During US3 - Part B (Phase 5)
Run in parallel:
```
T045 (test file) + T046 (fixtures)
Then run T047-T051 in parallel (independent test functions)
```

### During Polish (Phase 6)
Run in parallel:
```
T056, T057, T058, T059, T060, T065, T066, T067 (all [P] tasks)
```

---

## Implementation Strategy

### MVP Approach (Fastest Path to Secure API)

1. **Week 1**: Complete Phase 1-3 (Setup → Foundation → US1)
   - Result: Backend JWT verification working
   - Deliverable: All API endpoints protected, only valid JWTs allowed
   - Testing: Manual with curl/Postman using test JWTs

2. **Week 2**: Complete Phase 4 (US2)
   - Result: Frontend Better Auth integration complete
   - Deliverable: Users can signup/login, all API calls authenticated
   - Testing: Manual E2E testing via browser

3. **Week 3**: Complete Phase 5-6 (US3 → Polish)
   - Result: Full integration tested, production hardened
   - Deliverable: Production-ready authentication system
   - Testing: Automated integration tests, load tests, security audit

### Incremental Delivery

Each phase delivers independently testable value:
- **Phase 3 (US1)**: Backend security enforced - blocks unauthorized access ✅ Critical
- **Phase 4 (US2)**: Frontend UX complete - users can authenticate seamlessly
- **Phase 5 (US3)**: Integration verified - all scenarios tested
- **Phase 6 (Polish)**: Production ready - hardened and documented

---

## Task Summary

**Total Tasks**: 67
**Parallelizable Tasks**: 24 (marked with [P])

**Tasks per Phase**:
- Phase 1 (Setup): 4 tasks
- Phase 2 (Foundation): 4 tasks
- Phase 3 (US1 - Backend JWT): 10 tasks
- Phase 4 (US2 - Frontend Integration): 22 tasks (5 parts)
- Phase 5 (US3 - Lifecycle & Testing): 15 tasks (3 parts)
- Phase 6 (Polish): 12 tasks

**Independent Test Criteria**: Each user story phase includes clear test criteria showing it can be validated independently.

**Suggested MVP Scope**: Phase 1-3 (18 tasks) delivers backend JWT verification - API is secure but requires manual JWT creation for testing.

**Recommended First Milestone**: Phase 1-4 (40 tasks) delivers full authentication flow - users can signup/login and use the app.

---

## Format Validation

✅ All tasks follow checklist format: `- [ ] [ID] [P?] [Story?] Description`
✅ All implementation tasks include exact file paths
✅ All tasks have sequential IDs (T001-T067)
✅ Parallelizable tasks marked with [P]
✅ User story tasks marked with [US1], [US2], [US3]
✅ Setup and Foundation tasks have no story label (as required)
✅ Dependencies clearly documented
✅ Independent test criteria for each story
