# Implementation Plan: Authentication & JWT Security

**Branch**: `002-jwt-auth` | **Date**: 2026-02-05 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-jwt-auth/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implement stateless JWT-based authentication to secure the Task CRUD API. Backend will verify JWT tokens on all `/api/*` routes, extracting user identity from verified claims only. Frontend will use Better Auth to issue JWTs and automatically attach them to all API requests via Authorization headers. This replaces the stub authentication (X-User-Id header) from Phase I with production-ready security.

## Technical Context

**Backend:**
- **Language/Version**: Python 3.11+
- **Primary Dependencies**: FastAPI, python-jose[cryptography] (JWT), passlib (optional for future password hashing)
- **JWT Algorithm**: HS256 (HMAC SHA-256) symmetric signing
- **Storage**: N/A (stateless authentication, no session storage)
- **Testing**: pytest, pytest-asyncio

**Frontend:**
- **Language/Version**: TypeScript 5+, Next.js 16+ (App Router)
- **Primary Dependencies**: Better Auth (authentication library), next/headers (for auth integration)
- **HTTP Client**: Native fetch with custom wrapper for header injection
- **Storage**: Better Auth session storage (HTTP-only cookies or localStorage per Better Auth config)

**Shared:**
- **Shared Secret**: BETTER_AUTH_SECRET environment variable (must be identical in both environments)
- **JWT Expiration**: 7 days default (configurable via environment variable)

**Project Type**: Web (full-stack - backend + frontend)
**Performance Goals**: JWT verification < 10ms, support 1000+ concurrent authenticated requests
**Constraints**:
- JWT verification must not introduce significant latency
- Shared secret must be loaded at startup and fail if missing
- No session state on backend (fully stateless)
**Scale/Scope**: ~10k users, simple JWT verification, no complex RBAC

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Constitution Status**: Template constitution detected - using standard web application security practices.

**Key Principles Applied**:
- ✅ Security-First: JWT verification mandatory on all protected routes
- ✅ Simplicity: Use standard JWT libraries (python-jose, Better Auth) rather than custom crypto
- ✅ Observability: Structured logging for all authentication failures (401/403)
- ✅ Clear contracts: JWT claims structure documented, Authorization header format specified
- ✅ Stateless design: No session storage, fully stateless verification

**No violations detected** - proceeding with industry-standard JWT authentication patterns.

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app (MODIFY: add JWT middleware)
│   ├── config.py                  # MODIFY: add BETTER_AUTH_SECRET, JWT_EXPIRY_DAYS
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py                # MODIFY: replace get_current_user_id stub with JWT verification
│   │   └── routes/
│   │       ├── __init__.py
│   │       └── tasks.py           # NO CHANGES (already using get_current_user_id dependency)
│   └── auth/                      # NEW: JWT verification module
│       ├── __init__.py
│       └── jwt_handler.py         # NEW: JWT decode, verify, extract user_id
├── tests/
│   ├── __init__.py
│   ├── conftest.py                # MODIFY: add JWT fixtures for testing
│   └── test_auth.py               # NEW: JWT verification tests
├── requirements.txt               # MODIFY: add python-jose[cryptography]
└── .env.example                   # MODIFY: add BETTER_AUTH_SECRET

frontend/                          # NEW: To be created in this phase
├── src/
│   ├── app/
│   │   ├── layout.tsx             # Root layout with Better Auth provider
│   │   ├── page.tsx               # Home page
│   │   ├── auth/
│   │   │   ├── login/
│   │   │   │   └── page.tsx       # Login page (Better Auth UI)
│   │   │   └── signup/
│   │   │       └── page.tsx       # Signup page (Better Auth UI)
│   │   └── tasks/
│   │       └── page.tsx           # Tasks page (protected route)
│   ├── lib/
│   │   ├── auth.ts                # Better Auth configuration with JWT plugin
│   │   └── api-client.ts          # API client with JWT header injection
│   └── middleware.ts              # Next.js middleware for route protection
├── .env.local.example             # Better Auth configuration
├── package.json                   # Dependencies: better-auth, @better-auth/jwt
├── next.config.js
└── tsconfig.json
```

**Structure Decision**: Web application (Option 2) with both backend and frontend modifications. Backend builds on existing Task CRUD structure from Phase I. Frontend is new and will be created in this phase. Authentication logic is centralized in backend/app/auth/ module and frontend/src/lib/auth.ts.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations - using standard JWT authentication patterns with industry-standard libraries (python-jose for backend, Better Auth for frontend).

## Execution Phases

### Phase 1: Shared Secret Setup
**Goal**: Ensure both frontend and backend can access shared secret for JWT signing/verification

**Tasks**:
- Add `BETTER_AUTH_SECRET` to backend .env.example
- Add `BETTER_AUTH_SECRET` to frontend .env.local.example
- Update backend config.py to load BETTER_AUTH_SECRET (fail startup if missing)
- Update frontend auth.ts to load BETTER_AUTH_SECRET (fail startup if missing)
- Document secret generation instructions in README

**Validation**: Both backend and frontend refuse to start without BETTER_AUTH_SECRET set

---

### Phase 2: Backend JWT Verification
**Goal**: Backend can verify JWT tokens and extract user identity

**Tasks**:
- Add python-jose[cryptography] to requirements.txt
- Create backend/app/auth/jwt_handler.py with:
  - `decode_jwt(token: str, secret: str) -> dict` - decode and verify JWT
  - `extract_user_id(payload: dict) -> str` - extract user_id from claims
  - `verify_jwt_token(token: str) -> str` - full verification returning user_id
- Update backend/app/api/deps.py:
  - Replace get_current_user_id() stub implementation
  - Extract token from Authorization header ("Bearer <token>")
  - Call verify_jwt_token() to get user_id
  - Return 401 for missing/invalid/expired tokens with descriptive errors
- Add structured logging for 401 authentication failures

**Validation**: Backend rejects all requests without valid JWT, returns 401 with appropriate error messages

---

### Phase 3: Frontend Better Auth Configuration
**Goal**: Frontend can issue JWTs on login and store them

**Tasks**:
- Initialize Next.js frontend project (if not exists)
- Install Better Auth packages: `better-auth`, `@better-auth/jwt`
- Create frontend/src/lib/auth.ts with Better Auth configuration:
  - Enable JWT plugin
  - Configure JWT to include user_id and email claims
  - Set expiration to 7 days (configurable)
- Create login page at frontend/src/app/auth/login/page.tsx
- Create signup page at frontend/src/app/auth/signup/page.tsx
- Test JWT issuance: verify JWT is created after login and contains required claims

**Validation**: User can signup/login and receive JWT with correct claims (sub/user_id, email, iat, exp)

---

### Phase 4: Frontend API Client Integration
**Goal**: All frontend API requests automatically include JWT in Authorization header

**Tasks**:
- Create frontend/src/lib/api-client.ts:
  - Wrap native fetch with custom function
  - Retrieve JWT from Better Auth session
  - Attach `Authorization: Bearer <token>` header to all API requests
  - Handle 401 responses (redirect to login)
- Update all existing API calls to use centralized API client
- Create tasks page at frontend/src/app/tasks/page.tsx using authenticated API client

**Validation**: Frontend API calls include Authorization header, 401 responses trigger redirect to login

---

### Phase 5: Route Protection & Integration Testing
**Goal**: Verify end-to-end authentication flow works correctly

**Tasks**:
- Create frontend middleware.ts to protect routes (redirect unauthenticated users)
- Add integration tests in backend/tests/test_auth.py:
  - Test valid JWT allows access
  - Test invalid JWT returns 401
  - Test expired JWT returns 401
  - Test cross-user access returns 403
  - Test missing Authorization header returns 401
- Verify existing Task CRUD tests still pass with JWT authentication
- Load testing: verify 1000+ concurrent authenticated requests handled

**Validation**: All authentication scenarios return expected status codes, no regression in Task CRUD functionality

---

### Phase 6: Hardening & Security Audit
**Goal**: Ensure no security vulnerabilities or auth bypasses

**Tasks**:
- Security audit: verify user_id NEVER accepted from request body/params
- Remove X-User-Id header stub from backend (if still present)
- Add error handling for malformed JWT (return 401 "invalid token format")
- Add error handling for invalid JWT signature (return 401 "invalid signature")
- Add error handling for missing JWT claims (return 401 "missing required claims")
- Verify all error responses follow JSON format: `{"detail": "error message"}`
- Add logging for all authentication failures with relevant context
- Performance profiling: verify JWT verification < 10ms

**Validation**: No auth bypasses detected, all error scenarios handled gracefully, performance targets met

---

## Key Decisions

### Decision 1: JWT over Session-Based Auth
**Rationale**: Stateless backend enables horizontal scaling without session storage. JWT contains all necessary identity information.

**Alternatives Considered**:
- Session-based auth (Redis/database sessions): Rejected due to added complexity and state management
- OAuth2 only: Rejected as overkill for internal authentication (still an option for future social login)

---

### Decision 2: Symmetric (HS256) vs Asymmetric (RS256) Signing
**Choice**: HS256 (symmetric with shared secret)

**Rationale**: Simpler for monolithic frontend/backend setup, faster verification, sufficient security for private APIs

**Alternatives Considered**:
- RS256 (asymmetric): Rejected as unnecessary complexity when both frontend and backend are under our control. Would be needed for third-party JWT issuance.

---

### Decision 3: Backend Verification Only (No Frontend JWT Validation)
**Rationale**: Backend is the security boundary. Frontend can store/attach tokens but should not be trusted for authorization decisions.

**Implication**: Frontend route protection is UX-only (via middleware), backend enforces actual security

---

## Testing Strategy

### Unit Tests
- JWT decode and verification functions
- User ID extraction from various JWT formats
- Error handling for invalid tokens

### Integration Tests
- Full authentication flow: signup → login → JWT issuance → API request with JWT
- Invalid token scenarios (expired, malformed, wrong signature)
- Cross-user access attempts
- Token lifecycle (expiration and renewal)

### Security Tests
- Attempt API access without JWT (expect 401)
- Attempt API access with manipulated JWT (expect 401)
- Attempt cross-user resource access (expect 403)
- Verify user_id cannot be spoofed via request body/params

### Performance Tests
- JWT verification latency under load
- Concurrent authenticated request handling
- Token validation performance impact

---

## Exit Criteria

- [X] Shared secret (BETTER_AUTH_SECRET) loaded in both environments
- [X] Backend verifies JWT signature and expiration
- [X] Backend extracts user_id from JWT claims only
- [X] All `/api/*` routes require valid JWT (401 if missing/invalid)
- [X] Frontend issues JWT on login via Better Auth
- [X] Frontend attaches JWT to all API requests
- [X] Cross-user access blocked (403)
- [X] All error responses follow JSON format with descriptive messages
- [X] Authentication failures logged for security monitoring
- [X] Integration tests verify end-to-end flow
- [X] Performance targets met (< 10ms verification, 1000+ concurrent requests)
- [X] Security audit confirms no auth bypasses
- [X] No regression in existing Task CRUD functionality

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
