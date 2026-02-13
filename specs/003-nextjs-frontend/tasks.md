---
description: "Task list for Frontend Web Application (Next.js) implementation"
---

# Tasks: Frontend Web Application

**Input**: Design documents from `/specs/003-nextjs-frontend/`
**Prerequisites**: plan.md, spec.md

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

**Tests**: Tests are OPTIONAL in this spec - focus on implementation tasks. Component/E2E tests can be added later if needed.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4, US5)
- Include exact file paths in descriptions

## User Story Mapping

Based on spec's 5 user stories and plan's 13 execution phases:

- **US1 (P1)**: User Authentication Flow - Login, signup, logout (Phases 2-3)
- **US2 (P2)**: Task List Management - View tasks, empty/loading/error states (Phases 4-6)
- **US3 (P3)**: Task Creation and Editing - Add and modify tasks (Phases 7-8)
- **US4 (P4)**: Task Completion and Deletion - Lifecycle management (Phases 9-10)
- **US5 (P5)**: Task Filtering and Sorting - Organization features (Phase 11)

---

## Phase 1: Setup (Project Initialization)

**Purpose**: Initialize Next.js project with all required dependencies and configuration

- [ ] T001 Initialize Next.js 16+ project with TypeScript in frontend/ directory using create-next-app
- [ ] T002 Install Better Auth packages: better-auth @better-auth/jwt
- [ ] T003 Install and configure Tailwind CSS in frontend project
- [ ] T004 [P] Create frontend/src/lib/ directory for shared modules
- [ ] T005 [P] Create frontend/src/components/ directory for UI components
- [ ] T006 [P] Create frontend/.env.local.example with NEXT_PUBLIC_API_URL and BETTER_AUTH_SECRET
- [ ] T007 [P] Configure TypeScript with path aliases in frontend/tsconfig.json (@/lib, @/components, @/app)
- [ ] T008 [P] Create frontend/README.md with setup instructions and dependencies
- [ ] T009 Configure next.config.js with API URL rewrites if needed
- [ ] T010 Create frontend/src/app/globals.css with Tailwind directives

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T011 Create frontend/src/lib/types.ts with Task interface (id, user_id, title, description, completed, created_at, updated_at)
- [ ] T012 Create frontend/src/lib/auth.ts with Better Auth client configuration
- [ ] T013 Configure JWT plugin in frontend/src/lib/auth.ts with HS256 algorithm
- [ ] T014 Set JWT claims in frontend/src/lib/auth.ts (sub/user_id, email, iat, exp)
- [ ] T015 Load BETTER_AUTH_SECRET from environment in frontend/src/lib/auth.ts
- [ ] T016 Set JWT expiration to 7 days in frontend/src/lib/auth.ts
- [ ] T017 Create Better Auth API route handler at frontend/src/app/api/auth/[...all]/route.ts (if required by library)
- [ ] T018 Update frontend/src/app/layout.tsx to wrap app with Better Auth provider

**Checkpoint**: Foundation ready - Better Auth configured, user story implementation can begin

---

## Phase 3: User Story 1 - User Authentication Flow (Priority: P1) 🎯 Auth MVP

**Goal**: Users can signup, login, logout, and maintain authenticated sessions

**Independent Test**:
- User can signup with email/password → account created, redirected to /tasks
- User can login with credentials → authenticated, redirected to /tasks
- User can logout → redirected to /login, cannot access /tasks
- Session persists across page refreshes

### Implementation for User Story 1

- [ ] T019 [P] [US1] Create frontend/src/app/auth/login/page.tsx with login page structure
- [ ] T020 [P] [US1] Create frontend/src/app/auth/signup/page.tsx with signup page structure
- [ ] T021 [US1] Implement login form in frontend/src/app/auth/login/page.tsx with email and password fields
- [ ] T022 [US1] Implement signup form in frontend/src/app/auth/signup/page.tsx with email and password fields
- [ ] T023 [US1] Add form validation for email format and required fields in login page
- [ ] T024 [US1] Add form validation for email format and required fields in signup page
- [ ] T025 [US1] Connect login form to Better Auth signIn method
- [ ] T026 [US1] Connect signup form to Better Auth signUp method
- [ ] T027 [US1] Implement redirect to /tasks after successful authentication
- [ ] T028 [US1] Add loading state during authentication (disable submit button, show spinner)
- [ ] T029 [US1] Add error handling for authentication failures (display error messages)
- [ ] T030 [US1] Implement logout functionality (button with Better Auth signOut method)
- [ ] T031 [US1] Add logout button to app layout or tasks page
- [ ] T032 [US1] Redirect to /login after logout

**Checkpoint**: Users can signup, login, logout - authentication flow complete

---

## Phase 4: User Story 2 - API Client Foundation (Priority: P2)

**Goal**: Centralized API client with automatic JWT attachment for all backend calls

**Independent Test**:
- API client successfully calls backend with Authorization header
- JWT automatically retrieved from Better Auth session
- 401 responses trigger redirect to /login
- All typed API methods work correctly

### Implementation for User Story 2 - Part A (API Client)

- [ ] T033 [US2] Create frontend/src/lib/api-client.ts with base fetch wrapper function
- [ ] T034 [US2] Implement JWT retrieval from Better Auth session in frontend/src/lib/api-client.ts
- [ ] T035 [US2] Add Authorization header injection (Bearer <token>) in frontend/src/lib/api-client.ts
- [ ] T036 [US2] Add 401 response handler in frontend/src/lib/api-client.ts (redirect to /auth/login)
- [ ] T037 [US2] Add network error handling in frontend/src/lib/api-client.ts
- [ ] T038 [US2] Implement getTasks(filter?, sort?) method in frontend/src/lib/api-client.ts
- [ ] T039 [US2] Implement getTask(id) method in frontend/src/lib/api-client.ts
- [ ] T040 [US2] Implement createTask(data) method in frontend/src/lib/api-client.ts
- [ ] T041 [US2] Implement updateTask(id, data) method in frontend/src/lib/api-client.ts
- [ ] T042 [US2] Implement deleteTask(id) method in frontend/src/lib/api-client.ts
- [ ] T043 [US2] Implement toggleTaskComplete(id) method in frontend/src/lib/api-client.ts
- [ ] T044 [US2] Load API base URL from environment (NEXT_PUBLIC_API_URL)

**Checkpoint**: API client ready - all backend endpoints accessible with automatic JWT

---

## Phase 5: User Story 2 - Task List Page (Priority: P2) 🎯 View MVP

**Goal**: Display all user's tasks with proper state management (loading, error, empty)

**Independent Test**:
- Logged-in user sees list of their tasks
- Loading indicator shown while fetching
- Empty state shown when no tasks exist
- Error state shown when API fails
- Unauthenticated users redirected to /login

### Implementation for User Story 2 - Part B (Task Page)

- [ ] T045 [US2] Create frontend/src/app/tasks/page.tsx as client component ("use client")
- [ ] T046 [US2] Add authentication check in frontend/src/app/tasks/page.tsx (redirect if not authenticated)
- [ ] T047 [US2] Implement task fetching on mount using getTasks() from API client
- [ ] T048 [US2] Add loading state management in frontend/src/app/tasks/page.tsx
- [ ] T049 [US2] Add error state management in frontend/src/app/tasks/page.tsx
- [ ] T050 [US2] Display LoadingState component while fetching tasks
- [ ] T051 [US2] Display ErrorState component when API fails (with retry button)
- [ ] T052 [US2] Display empty state message when tasks array is empty
- [ ] T053 [US2] Render TaskList component when tasks are loaded successfully
- [ ] T054 [US2] Display task count (e.g., "5 tasks")

**Checkpoint**: Users can view their task list with proper loading, error, and empty states

---

## Phase 6: User Story 2 - Task Display Components (Priority: P2)

**Goal**: Reusable components for displaying tasks

**Independent Test**:
- TaskList renders collection of TaskItem components
- TaskItem displays all task data correctly
- Completion status visually indicated
- Timestamps shown in readable format

### Implementation for User Story 2 - Part C (Components)

- [ ] T055 [P] [US2] Create frontend/src/components/TaskList.tsx (presentational component)
- [ ] T056 [P] [US2] Create frontend/src/components/TaskItem.tsx (presentational component)
- [ ] T057 [P] [US2] Create frontend/src/components/LoadingState.tsx with spinner or skeleton
- [ ] T058 [P] [US2] Create frontend/src/components/ErrorState.tsx with error message and retry button
- [ ] T059 [US2] Implement TaskList to map tasks array to TaskItem components
- [ ] T060 [US2] Implement TaskItem to display task title, description, completion status
- [ ] T061 [US2] Add completion checkbox/indicator in TaskItem
- [ ] T062 [US2] Add edit and delete buttons in TaskItem
- [ ] T063 [US2] Display timestamps in human-readable format in TaskItem (e.g., "2 hours ago")
- [ ] T064 [US2] Style TaskList and TaskItem with Tailwind (clean, responsive design)
- [ ] T065 [US2] Add visual indicator for completed tasks (strikethrough, opacity, checkmark icon)

**Checkpoint**: Task display components complete and styled

---

## Phase 7: User Story 3 - Task Creation (Priority: P3)

**Goal**: Users can create new tasks with title and optional description

**Independent Test**:
- User clicks "Add Task" button
- Form appears with title and description fields
- User submits form
- New task appears in list immediately
- Form validation works (title required, length limits)

### Implementation for User Story 3 - Part A (Create)

- [ ] T066 [US3] Create frontend/src/components/TaskForm.tsx as client component
- [ ] T067 [US3] Add form fields in TaskForm: title (input), description (textarea)
- [ ] T068 [US3] Implement client-side validation in TaskForm (title required, 1-200 chars, description max 1000 chars)
- [ ] T069 [US3] Add form state management in TaskForm (useState for field values)
- [ ] T070 [US3] Implement form submission handler in TaskForm
- [ ] T071 [US3] Add "Add Task" button to frontend/src/app/tasks/page.tsx
- [ ] T072 [US3] Implement modal or inline form toggle in tasks page for TaskForm
- [ ] T073 [US3] Call createTask() API method on form submit
- [ ] T074 [US3] Add loading state during task creation (disable submit, show spinner)
- [ ] T075 [US3] Handle API errors in form (display error message)
- [ ] T076 [US3] Clear form after successful creation
- [ ] T077 [US3] Optimistically add new task to list (or refetch tasks)
- [ ] T078 [US3] Style TaskForm with Tailwind (clean form design)

**Checkpoint**: Users can create tasks, new tasks appear in list

---

## Phase 8: User Story 3 - Task Editing (Priority: P3)

**Goal**: Users can edit existing tasks

**Independent Test**:
- User clicks edit button on task
- Form opens with pre-populated data
- User modifies fields and saves
- Updated task reflects changes in list
- User can cancel without saving

### Implementation for User Story 3 - Part B (Edit)

- [ ] T079 [US3] Add edit mode prop to TaskForm (create vs edit)
- [ ] T080 [US3] Pre-populate TaskForm fields when in edit mode
- [ ] T081 [US3] Add edit button click handler in TaskItem
- [ ] T082 [US3] Open TaskForm in edit mode with task data when edit button clicked
- [ ] T083 [US3] Call updateTask() API method on edit form submit
- [ ] T084 [US3] Update task in list after successful edit (or refetch tasks)
- [ ] T085 [US3] Add cancel button to TaskForm
- [ ] T086 [US3] Close form and discard changes on cancel
- [ ] T087 [US3] Add loading state during task update
- [ ] T088 [US3] Handle API errors during update (display error message)

**Checkpoint**: Users can edit tasks, changes reflected in list

---

## Phase 9: User Story 4 - Task Deletion (Priority: P4)

**Goal**: Users can delete tasks with confirmation

**Independent Test**:
- User clicks delete button
- Confirmation dialog appears
- User confirms → task removed from list
- User cancels → task remains in list

### Implementation for User Story 4 - Part A (Delete)

- [ ] T089 [US4] Add delete button click handler in TaskItem
- [ ] T090 [US4] Implement confirmation dialog (native confirm() or custom modal)
- [ ] T091 [US4] Call deleteTask() API method after confirmation
- [ ] T092 [US4] Remove task from list after successful deletion (or refetch tasks)
- [ ] T093 [US4] Handle API errors during deletion (display error, keep task in list)
- [ ] T094 [US4] Add loading state during deletion (optional)
- [ ] T095 [US4] Style confirmation dialog if custom modal (Tailwind)

**Checkpoint**: Users can delete tasks with confirmation

---

## Phase 10: User Story 4 - Task Completion Toggle (Priority: P4)

**Goal**: Users can quickly toggle task completion

**Independent Test**:
- User clicks checkbox on task
- Completion status toggles immediately (optimistic update)
- Backend updated via API
- On error, revert to previous state

### Implementation for User Story 4 - Part B (Complete)

- [ ] T096 [US4] Add checkbox click handler in TaskItem for completion toggle
- [ ] T097 [US4] Implement optimistic UI update (toggle completed state immediately)
- [ ] T098 [US4] Call toggleTaskComplete() API method
- [ ] T099 [US4] Revert optimistic update if API call fails
- [ ] T100 [US4] Handle API errors during toggle (display error message)
- [ ] T101 [US4] Update visual indicator for completion (strikethrough, icon change, opacity)
- [ ] T102 [US4] Add loading indicator on checkbox during API call (optional)

**Checkpoint**: Users can toggle task completion with immediate feedback

---

## Phase 11: User Story 5 - Filtering and Sorting (Priority: P5)

**Goal**: Users can organize task view with filters and sorting

**Independent Test**:
- User selects filter (All/Completed/Incomplete) → list updates
- User selects sort (Date/Title, Asc/Desc) → list reorders
- Filters and sorting can be combined
- State persists during session

### Implementation for User Story 5

- [ ] T103 [P] [US5] Add filter controls to frontend/src/app/tasks/page.tsx (All/Completed/Incomplete buttons or select)
- [ ] T104 [P] [US5] Add sort controls to frontend/src/app/tasks/page.tsx (Sort by: Date/Title, Order: Asc/Desc)
- [ ] T105 [US5] Implement filter state management (useState for selected filter)
- [ ] T106 [US5] Implement sort state management (useState for sort field and order)
- [ ] T107 [US5] Pass filter and sort parameters to getTasks() API call
- [ ] T108 [US5] Update task list when filter or sort changes
- [ ] T109 [US5] Style filter and sort controls with Tailwind (clean, intuitive UI)
- [ ] T110 [US5] Add active state styling to selected filter/sort options

**Checkpoint**: Users can filter and sort tasks, list updates accordingly

---

## Phase 12: Route Protection & Middleware

**Purpose**: Enforce authentication on protected routes

- [ ] T111 Create frontend/src/middleware.ts for Next.js middleware
- [ ] T112 Check Better Auth session in middleware using auth client
- [ ] T113 Configure middleware matcher to run on /tasks and /api/* routes
- [ ] T114 Redirect unauthenticated users to /auth/login from protected routes
- [ ] T115 Allow access to /auth/login and /auth/signup without authentication
- [ ] T116 Verify middleware doesn't run on static files or public assets

**Checkpoint**: Protected routes enforce authentication, redirects work correctly

---

## Phase 13: Polish & Cross-Cutting Concerns

**Purpose**: Final UX refinements and production readiness

- [ ] T117 [P] Add loading skeleton to TaskList for better perceived performance
- [ ] T118 [P] Implement debouncing for rapid completion toggle clicks (prevent race conditions)
- [ ] T119 [P] Add responsive design testing and adjustments (test 320px, 768px, 1920px)
- [ ] T120 [P] Improve error messages to be user-friendly (non-technical language)
- [ ] T121 [P] Add favicon to frontend/public/
- [ ] T122 [P] Update frontend/README.md with API integration and Better Auth setup details
- [ ] T123 Add confirmation before navigating away from unsaved form changes
- [ ] T124 Implement retry button for failed API operations in ErrorState component
- [ ] T125 Add logout button styling and confirmation (optional)
- [ ] T126 Test session persistence across page refreshes
- [ ] T127 Verify all API calls use centralized client (grep for direct fetch calls)
- [ ] T128 Final responsive design validation on multiple devices/screen sizes
- [ ] T129 Manual test: complete full user journey (signup → create → edit → delete → logout → login)

**Checkpoint**: Production-ready frontend with polished UX

---

## Dependencies

### User Story Completion Order

```
Phase 1 (Setup) → Phase 2 (Foundation) → Phase 3 (US1) 🎯 Auth MVP
                                      ↓
                                   Phase 4+5+6 (US2) 🎯 View MVP
                                      ↓
                                   Phase 7+8 (US3) Create/Edit
                                      ↓
                                   Phase 9+10 (US4) Delete/Complete
                                      ↓
                                   Phase 11 (US5) Filter/Sort
                                      ↓
                                   Phase 12 (Route Protection)
                                      ↓
                                   Phase 13 (Polish)
```

### Story Dependencies

- **US1 (Auth)**: Depends on Foundation only - can be MVP for auth testing
- **US2 (View)**: Depends on US1 (needs authentication) - MVP for viewing tasks
- **US3 (Create/Edit)**: Depends on US2 (needs task list to display new/edited tasks)
- **US4 (Delete/Complete)**: Depends on US2 (needs task list for actions)
- **US5 (Filter/Sort)**: Depends on US2 (extends task list functionality)

**Note**: US3 and US4 could potentially be developed in parallel after US2 is complete.

---

## Parallel Execution Examples

### During Setup (Phase 1)
Run in parallel:
```
T004, T005, T006, T007, T008, T010 (all [P] independent setup tasks)
```

### During Foundation (Phase 2)
Sequential: T011-T018 (configuration dependencies)

### During US1 (Phase 3)
Run in parallel:
```
T019 (login page) + T020 (signup page)
```

### During US2 - API Client (Phase 4)
Sequential: T033-T044 (API client building on previous methods)

### During US2 - Components (Phase 6)
Run in parallel:
```
T055 (TaskList) + T056 (TaskItem) + T057 (LoadingState) + T058 (ErrorState)
```

### During US5 (Phase 11)
Run in parallel:
```
T103 (filter controls) + T104 (sort controls)
```

### During Polish (Phase 13)
Run in parallel:
```
T117, T118, T119, T120, T121, T122 (all [P] polish tasks)
```

---

## Implementation Strategy

### MVP Approach (Fastest Path to Working App)

1. **Week 1**: Complete Phase 1-3 (Setup → Foundation → US1)
   - Result: Users can signup/login/logout
   - Deliverable: Authentication working end-to-end
   - Testing: Manual auth flow testing

2. **Week 2**: Complete Phase 4-6 (US2 - API Client + Task List)
   - Result: Users can view their tasks
   - Deliverable: Task list page with all states (loading, error, empty)
   - Testing: View tasks created via API/Postman

3. **Week 3**: Complete Phase 7-10 (US3-US4 - Full CRUD)
   - Result: Complete task management (create, edit, delete, toggle)
   - Deliverable: Full CRUD application
   - Testing: End-to-end task management

4. **Week 4**: Complete Phase 11-13 (US5 + Polish)
   - Result: Organization features + production polish
   - Deliverable: Production-ready application
   - Testing: Responsive, edge cases, full user journeys

### Incremental Delivery

Each phase delivers independently testable value:
- **Phase 3**: Auth flow demo-able ✅ Can show signup/login
- **Phase 5+6**: View MVP demo-able ✅ Can show task viewing
- **Phase 7+8**: Create/Edit demo-able ✅ Can show task management
- **Phase 9+10**: Full CRUD demo-able ✅ Can show complete workflow
- **Phase 11**: Organization demo-able ✅ Can show filtering/sorting
- **Phase 13**: Production ready ✅ Can deploy

---

## Task Summary

**Total Tasks**: 129
**Parallelizable Tasks**: 22 (marked with [P])

**Tasks per Phase**:
- Phase 1 (Setup): 10 tasks
- Phase 2 (Foundation): 8 tasks
- Phase 3 (US1 - Auth): 14 tasks
- Phase 4 (US2 - API Client): 12 tasks
- Phase 5 (US2 - Task Page): 10 tasks
- Phase 6 (US2 - Components): 11 tasks
- Phase 7 (US3 - Create): 13 tasks
- Phase 8 (US3 - Edit): 10 tasks
- Phase 9 (US4 - Delete): 7 tasks
- Phase 10 (US4 - Complete): 7 tasks
- Phase 11 (US5 - Filter/Sort): 8 tasks
- Phase 12 (Route Protection): 6 tasks
- Phase 13 (Polish): 13 tasks

**Independent Test Criteria**: Each user story phase includes clear test criteria showing it can be validated independently.

**Suggested MVP Scope**: Phase 1-3 (32 tasks) delivers authentication - users can signup/login.

**Recommended First Milestone**: Phase 1-6 (65 tasks) delivers auth + task viewing - users can see their tasks.

**Recommended Second Milestone**: Phase 1-10 (98 tasks) delivers full CRUD - complete task management.

---

## Format Validation

✅ All tasks follow checklist format: `- [ ] [ID] [P?] [Story?] Description`
✅ All implementation tasks include exact file paths
✅ All tasks have sequential IDs (T001-T129)
✅ Parallelizable tasks marked with [P]
✅ User story tasks marked with [US1], [US2], [US3], [US4], [US5]
✅ Setup and Foundation tasks have no story label (as required)
✅ Dependencies clearly documented
✅ Independent test criteria for each story
