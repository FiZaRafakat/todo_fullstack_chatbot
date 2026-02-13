# Implementation Plan: Frontend Web Application

**Branch**: `003-nextjs-frontend` | **Date**: 2026-02-05 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-nextjs-frontend/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build Next.js 16+ frontend application with Better Auth integration that consumes JWT-secured Task CRUD API. Frontend provides user authentication flow, task list management, CRUD operations, and filtering/sorting capabilities. All UI components are presentational only with centralized API client handling authentication and network operations.

## Technical Context

**Language/Version**: TypeScript 5+, Node.js 18+
**Primary Dependencies**:
- Next.js 16+ (App Router)
- Better Auth (authentication library)
- @better-auth/jwt (JWT plugin for Better Auth)
- Tailwind CSS (styling)
- React 19+ (UI framework)
**Storage**: N/A (frontend - all data from backend API)
**Testing**: Jest + React Testing Library (component tests), Playwright (E2E tests - optional)
**Target Platform**: Modern web browsers (Chrome, Firefox, Safari, Edge - last 2 versions)
**Project Type**: Web (frontend SPA)
**Performance Goals**:
- Page load < 1 second (task list with 100 tasks)
- Task creation feedback within 2 seconds
- Responsive interactions < 100ms
**Constraints**:
- Must use Next.js App Router (not Pages Router)
- Server Components by default, Client Components only where needed
- Responsive design (min width 320px, mobile-first)
- Centralized API client (no direct fetch in components)
- No authentication business logic in frontend (handled by Better Auth + backend)
**Scale/Scope**: ~10k users, 3 main pages, 5 core components, simple task management UI

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Constitution Status**: Template constitution detected - using standard frontend development practices.

**Key Principles Applied**:
- ✅ Simplicity: No state management library, use React state + Server Components
- ✅ Separation of Concerns: Components are presentational only, no business logic
- ✅ Library-First: Use Better Auth for authentication, not custom implementation
- ✅ Clear Contracts: Centralized API client with typed methods, no scattered fetch calls
- ✅ Observability: Error states visible to users, retry mechanisms provided

**No violations detected** - proceeding with standard Next.js App Router + Better Auth patterns.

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
frontend/                        # NEW: Next.js application
├── src/
│   ├── app/                     # Next.js App Router
│   │   ├── layout.tsx           # Root layout with Better Auth provider
│   │   ├── page.tsx             # Landing/home page (redirect to /tasks or /auth/login)
│   │   ├── globals.css          # Global Tailwind imports
│   │   ├── auth/
│   │   │   ├── login/
│   │   │   │   └── page.tsx     # Login page (Better Auth integration)
│   │   │   └── signup/
│   │   │       └── page.tsx     # Signup page (Better Auth integration)
│   │   └── tasks/
│   │       └── page.tsx         # Protected task management page
│   ├── components/              # Reusable UI components
│   │   ├── TaskList.tsx         # Task list container (presentational)
│   │   ├── TaskItem.tsx         # Individual task display
│   │   ├── TaskForm.tsx         # Create/edit task form
│   │   ├── ErrorState.tsx       # Error display with retry
│   │   └── LoadingState.tsx     # Loading indicators
│   ├── lib/                     # Shared utilities and services
│   │   ├── auth.ts              # Better Auth client configuration
│   │   ├── api-client.ts        # Centralized API client with JWT injection
│   │   └── types.ts             # TypeScript types for Task, etc.
│   └── middleware.ts            # Next.js middleware for route protection
├── public/                      # Static assets
├── .env.local.example           # Environment variables template
├── next.config.js               # Next.js configuration
├── tailwind.config.js           # Tailwind CSS configuration
├── tsconfig.json                # TypeScript configuration
├── package.json                 # Dependencies and scripts
└── README.md                    # Setup and usage instructions

backend/                         # EXISTING: No changes to backend structure
├── app/                         # (Already implemented in Specs 1 & 2)
└── ...
```

**Structure Decision**: Web application (Option 2) with frontend created as new Next.js project. Backend already exists from Specs 1 & 2. This feature focuses exclusively on frontend/ directory. Using Next.js App Router architecture with src/app/ for pages and src/components/ for reusable UI.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations - using standard Next.js App Router patterns with Server Components by default and minimal client-side complexity.

## Execution Phases

### Phase 1: Project Initialization
**Goal**: Set up Next.js project with required dependencies and configuration

**Tasks**:
- Initialize Next.js 16+ project with TypeScript
- Install dependencies: Better Auth, @better-auth/jwt, Tailwind CSS
- Configure TypeScript with path aliases
- Configure Tailwind CSS
- Set up project structure (app/, components/, lib/)
- Create .env.local.example

**Validation**: Project builds successfully, dev server starts

---

### Phase 2: Better Auth Integration
**Goal**: Configure Better Auth for JWT-based authentication

**Tasks**:
- Create lib/auth.ts with Better Auth client
- Enable JWT plugin with HS256 algorithm
- Configure JWT claims (sub/user_id, email, iat, exp)
- Set BETTER_AUTH_SECRET from environment
- Set JWT expiration (7 days default)
- Create Better Auth API route handler (if needed by library)
- Update root layout to include Better Auth provider

**Validation**: Better Auth initializes successfully, no startup errors

---

### Phase 3: Authentication Pages (US1)
**Goal**: Users can signup, login, and logout

**Tasks**:
- Create login page (app/auth/login/page.tsx)
- Create signup page (app/auth/signup/page.tsx)
- Implement login form with email/password fields
- Implement signup form with email/password fields
- Add form validation (required fields, email format)
- Connect forms to Better Auth methods
- Add loading states during authentication
- Handle auth errors (display error messages)
- Implement logout functionality

**Validation**: Users can signup, login, and logout successfully

---

### Phase 4: API Client (US2 Foundation)
**Goal**: Centralized API client that automatically attaches JWT to all requests

**Tasks**:
- Create lib/api-client.ts
- Define TypeScript types for Task (lib/types.ts)
- Implement fetch wrapper that retrieves JWT from Better Auth session
- Attach Authorization header automatically (Bearer <token>)
- Handle 401 responses (redirect to /auth/login)
- Handle network errors
- Implement typed API methods:
  - getTasks(filter?, sort?) → Task[]
  - getTask(id) → Task
  - createTask(data) → Task
  - updateTask(id, data) → Task
  - deleteTask(id) → void
  - toggleTaskComplete(id) → Task

**Validation**: API client successfully calls backend with JWT, handles errors appropriately

---

### Phase 5: Task List Page (US2)
**Goal**: Display all user's tasks with loading and error states

**Tasks**:
- Create tasks page (app/tasks/page.tsx)
- Implement route protection (redirect if not authenticated)
- Fetch tasks on page load using API client
- Display loading state while fetching
- Display empty state if no tasks
- Display error state if API fails
- Implement task list rendering (TaskList component)
- Show task count

**Validation**: Logged-in users see their tasks, unauthenticated users redirected to login

---

### Phase 6: Task Components (US2-US3)
**Goal**: Reusable components for task display

**Tasks**:
- Create TaskList component (components/TaskList.tsx)
- Create TaskItem component (components/TaskItem.tsx)
- Display task title, description, completion status
- Display timestamps (created_at, updated_at) in human-readable format
- Add completion checkbox/button
- Add edit button
- Add delete button
- Style with Tailwind (responsive, clean design)

**Validation**: Tasks display correctly with all information and action buttons

---

### Phase 7: Task Creation (US3)
**Goal**: Users can create new tasks

**Tasks**:
- Create TaskForm component (components/TaskForm.tsx)
- Add form fields (title required, description optional)
- Implement client-side validation (title 1-200 chars, description max 1000 chars)
- Add "Create Task" button on tasks page
- Implement form submission via API client
- Show loading state during creation
- Handle errors (display error message)
- Clear form after successful creation
- Optimistically add task to list

**Validation**: Users can create tasks, new tasks appear in list immediately

---

### Phase 8: Task Editing (US3)
**Goal**: Users can edit existing tasks

**Tasks**:
- Add edit mode to TaskForm (reuse for create and edit)
- Pre-populate form with existing task data when editing
- Implement inline editing or modal (modal recommended)
- Handle edit submission via API client
- Update task in list after successful edit
- Add cancel button to discard changes
- Show loading state during update

**Validation**: Users can edit tasks, changes reflected in list immediately

---

### Phase 9: Task Deletion (US4)
**Goal**: Users can delete tasks with confirmation

**Tasks**:
- Implement delete confirmation dialog/modal
- Add "Are you sure?" message with task title
- Implement delete action via API client
- Remove task from list after successful deletion
- Handle delete errors (show error, keep task in list)
- Add cancel option in confirmation

**Validation**: Users can delete tasks after confirmation, canceled deletes preserve tasks

---

### Phase 10: Task Completion Toggle (US4)
**Goal**: Users can quickly mark tasks complete/incomplete

**Tasks**:
- Wire up completion checkbox to API client
- Call toggleTaskComplete() on click
- Update UI optimistically (immediate visual feedback)
- Revert on error
- Show loading indicator on checkbox (optional)
- Add strikethrough or visual indicator for completed tasks

**Validation**: Users can toggle completion with single click, visual feedback is immediate

---

### Phase 11: Filtering and Sorting (US5)
**Goal**: Users can organize task list view

**Tasks**:
- Add filter controls (All/Completed/Incomplete)
- Add sort controls (Date/Title, Asc/Desc)
- Implement client-side filtering logic
- Implement client-side sorting logic (or use API query params)
- Persist filter/sort preferences in component state
- Update URL query params for shareable filtered views (optional)

**Validation**: Filters and sorting work correctly, task list updates immediately

---

### Phase 12: Route Protection & Middleware
**Goal**: Enforce authentication on protected routes

**Tasks**:
- Create middleware.ts
- Check Better Auth session in middleware
- Redirect unauthenticated users to /auth/login
- Protect /tasks route
- Allow public access to /auth/* routes
- Handle edge cases (middleware on static files, API routes)

**Validation**: Unauthenticated users cannot access /tasks, authenticated users can access freely

---

### Phase 13: Polish & UX Refinements
**Goal**: Production-ready UI with smooth interactions

**Tasks**:
- Add loading skeletons for task list
- Add toast notifications for success/error (optional)
- Implement debouncing for rapid interactions
- Add confirmation before navigating away from unsaved forms
- Improve error messages (user-friendly language)
- Add responsive design testing (320px to 4K)
- Optimize images and assets
- Add favicon and meta tags

**Validation**: App feels polished, responsive, and handles edge cases gracefully

---

## Key Decisions

### Decision 1: Server Components vs Client Components
**Choice**: Server Components by default, Client Components only for interactivity

**Rationale**: Better performance, smaller bundle size, improved SEO. Only forms, buttons with onClick, and interactive elements need "use client".

**Alternatives Considered**:
- All Client Components: Rejected due to larger bundle, slower initial load
- Pages Router: Rejected as Next.js 16+ recommends App Router

---

### Decision 2: Centralized API Client vs Direct Fetch
**Choice**: Centralized API client in lib/api-client.ts

**Rationale**: Single place for JWT attachment, error handling, and API method definitions. Prevents scattered fetch calls with duplicated JWT logic.

**Alternatives Considered**:
- Direct fetch in components: Rejected due to code duplication and JWT handling complexity
- React Query/SWR: Rejected as unnecessary complexity for simple CRUD operations

---

### Decision 3: Modal vs Inline Editing
**Choice**: Modal for edit form, inline for completion toggle

**Rationale**: Modal provides focused editing experience without page navigation. Inline toggle is faster for quick actions.

**Alternatives Considered**:
- All inline editing: Rejected as cluttered UI for forms with multiple fields
- Navigate to edit page: Rejected as adds unnecessary navigation friction

---

## Testing Strategy

### Manual Testing
- Unauthenticated access → redirect to login
- Valid session → tasks load successfully
- API errors → error states displayed
- CRUD operations → backend changes reflected
- Mobile responsive → test on 320px, 768px, 1920px viewports

### Component Testing (Optional)
- TaskList renders with empty state
- TaskItem displays task data correctly
- TaskForm validates input
- Error and loading states display correctly

### E2E Testing (Optional)
- Full user journey: signup → create task → edit → delete → logout
- Filter and sort functionality
- Session persistence across page refreshes

---

## Exit Criteria

- [X] All pages functional (login, signup, tasks)
- [X] Auth flow enforced (unauthenticated users redirected)
- [X] API integration spec-compliant (JWT attached, errors handled)
- [X] Frontend reproducible from spec + plan
- [X] Responsive design (320px to desktop)
- [X] No business logic in components
- [X] Centralized API client used throughout
- [X] Loading and error states implemented
- [X] Task CRUD operations working end-to-end
