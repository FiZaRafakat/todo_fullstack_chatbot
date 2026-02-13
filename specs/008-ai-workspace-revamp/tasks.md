# Tasks: Creative AI Workspace UI Revamp

**Input**: Design documents from `/specs/008-ai-workspace-revamp/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/api-contracts.md

**Tests**: Not explicitly requested. Test tasks are omitted.

**Organization**: Tasks grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story (US1-US7) from spec.md
- Exact file paths included in descriptions

## Path Conventions

- **Backend**: `backend/app/`
- **Frontend**: `frontend/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Install new dependencies, configure tooling needed by all stories

- [x] T001 Install frontend dependencies: `next-themes`, `framer-motion`, `date-fns`, `cmdk` in `frontend/package.json`
- [x] T002 [P] Install Radix UI components: `@radix-ui/react-dialog`, `@radix-ui/react-dropdown-menu`, `@radix-ui/react-tabs`, `@radix-ui/react-select`, `@radix-ui/react-tooltip` in `frontend/package.json`
- [x] T003 [P] Add `darkMode: 'class'` and register all CSS variables as Tailwind theme colors in `frontend/tailwind.config.ts`

**Checkpoint**: All dependencies installed, Tailwind configured for dark mode.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Design system tokens and backend schema changes that ALL user stories depend on

**CRITICAL**: No user story work can begin until this phase is complete.

### Design System Foundation

- [x] T004 Add dark theme CSS variables (`.dark` block) with glassmorphism and gradient tokens to `frontend/app/globals.css`
- [x] T005 Wrap application with `ThemeProvider` from `next-themes` in `frontend/app/layout.tsx`
- [x] T006 [P] Update all shadcn/ui primitives to use Tailwind theme classes instead of inline `style={{ color: "hsl(var(...))" }}` in `frontend/components/ui/button.tsx`, `card.tsx`, `input.tsx`, `label.tsx`, `checkbox.tsx`

### Backend Schema Foundation

- [x] T007 [P] Add `priority` (string enum), `due_date` (datetime nullable), `category_id` (FK nullable), `display_order` (integer) fields to Task model in `backend/app/models/task.py`
- [x] T008 [P] Create Category model with `id`, `name`, `color`, `user_id`, `is_default` fields in `backend/app/models/category.py`
- [x] T009 [P] Add `email_verified`, `email_verify_token`, `email_verify_expires`, `password_reset_token`, `password_reset_expires`, `refresh_token_hash` fields to User model in `backend/app/models/user.py`
- [x] T010 Register Category model import in `backend/app/models/__init__.py` and `backend/app/main.py` for table creation
- [x] T011 Update `TaskCreate`, `TaskUpdate`, `TaskResponse` schemas to include `priority`, `due_date`, `category_id`, `display_order` in `backend/app/schemas/task.py`
- [x] T012 [P] Create `CategoryCreate`, `CategoryResponse`, `CategoryListResponse` schemas in `backend/app/schemas/category.py`
- [x] T013 Update frontend `Task`, `TaskCreate`, `TaskUpdate` TypeScript interfaces to include `priority`, `due_date`, `category_id`, `display_order` in `frontend/lib/types.ts`

**Checkpoint**: Foundation ready — design tokens active, backend schema extended, types updated.

---

## Phase 3: User Story 1 — Dark/Light Theme Toggle (Priority: P1) MVP

**Goal**: Users can toggle dark/light mode with persistence and system detection.

**Independent Test**: Toggle the theme switch, refresh the page, verify theme persists and all elements render correctly in both modes.

### Implementation

- [x] T014 [US1] Create `ThemeToggle` component (sun/moon icon toggle button with smooth animation) in `frontend/components/theme/ThemeToggle.tsx`
- [x] T015 [US1] Add `ThemeToggle` to tasks page header in `frontend/components/tasks/Header.tsx`
- [x] T016 [P] [US1] Add `ThemeToggle` to chat page header in `frontend/components/chat/ChatContainer.tsx`
- [x] T017 [P] [US1] Add `ThemeToggle` to landing page in `frontend/app/page.tsx`
- [x] T018 [US1] Add `ThemeToggle` to auth pages (signin/signup) in `frontend/app/signin/page.tsx` and `frontend/app/signup/page.tsx`

**Checkpoint**: Theme toggle works on every page, persists across sessions, detects system preference.

---

## Phase 4: User Story 2 — Premium Visual Design System (Priority: P1)

**Goal**: Cohesive glassmorphism + gradient visual system across all pages.

**Independent Test**: Navigate all pages, verify glassmorphism effects, gradient accents, typography hierarchy, and 60fps micro-interactions in both dark and light modes.

### Implementation

- [x] T019 [US2] Apply glassmorphism effect (backdrop-blur, translucent bg, subtle border) to `Card` component in `frontend/components/ui/card.tsx`
- [x] T020 [P] [US2] Add gradient accent system to `Button` component (primary gradient, hover glow) in `frontend/components/ui/button.tsx`
- [x] T021 [P] [US2] Add micro-interaction transitions (hover scale, focus ring, active press) to `Input` and `Checkbox` in `frontend/components/ui/input.tsx` and `frontend/components/ui/checkbox.tsx`
- [x] T022 [US2] Apply glassmorphism + gradient styling to `AuthCard` in `frontend/components/auth/AuthCard.tsx`
- [x] T023 [P] [US2] Apply design system to landing page components (Hero, Features, CTAButtons) in `frontend/components/landing/Hero.tsx`, `Features.tsx`, `CTAButtons.tsx`
- [x] T024 [US2] Apply consistent typography hierarchy (heading sizes, weights, spacing) via global CSS utilities in `frontend/app/globals.css`
- [x] T025 [US2] Update `ErrorState`, `LoadingState` shared components with design system styling in `frontend/components/ErrorState.tsx` and `frontend/components/LoadingState.tsx`

**Checkpoint**: All pages have consistent glassmorphism, gradients, typography, and animations in both themes.

---

## Phase 5: User Story 3 — Enhanced Task Management (Priority: P1)

**Goal**: Tasks with priorities, due dates, categories, drag-and-drop reorder, filter tabs, and progress bar.

**Independent Test**: Create tasks with different priorities/due dates/categories, filter via tabs, drag-and-drop reorder, verify progress bar updates.

### Backend

- [x] T026 [US3] Add `PATCH /api/tasks/reorder` endpoint accepting `task_ids` array in `backend/app/api/routes/tasks.py`
- [x] T027 [P] [US3] Create Category CRUD routes (`POST /api/categories`, `GET /api/categories`, `DELETE /api/categories/{id}`) in `backend/app/api/routes/categories.py`
- [x] T028 [US3] Register categories router in `backend/app/main.py`
- [x] T029 [US3] Update task list query to support `priority` and `category_id` filters and default sort by `display_order` in `backend/app/api/routes/tasks.py`
- [x] T030 [US3] Update MCP tool schemas for `add_task`, `update_task`, `list_tasks` with `priority`, `due_date`, `category_id` parameters in `backend/app/agent/tools.py`
- [x] T031 [US3] Update MCP server operations to handle new task fields in `backend/app/mcp/operations.py` and `backend/app/mcp/server.py`

### Frontend

- [x] T032 [US3] Add category and reorder API methods to frontend API client in `frontend/lib/api-client.ts`
- [x] T033 [US3] Update `TaskForm` with priority selector (Radix Select), date picker (native input), and category dropdown (Radix DropdownMenu) in `frontend/components/tasks/TaskForm.tsx`
- [x] T034 [US3] Create `CountdownBadge` component using `date-fns` for live countdown display in `frontend/components/tasks/CountdownBadge.tsx`
- [x] T035 [P] [US3] Create `FilterTabs` component with animated tab transitions using Radix Tabs in `frontend/components/tasks/FilterTabs.tsx`
- [x] T036 [P] [US3] Create `ProgressBar` component with smooth animated fill in `frontend/components/tasks/ProgressBar.tsx`
- [x] T037 [US3] Update `TaskCard` with priority color indicator, `CountdownBadge`, category tag, and drag handle in `frontend/components/tasks/TaskCard.tsx`
- [x] T038 [US3] Update `TaskList` to use `framer-motion` `Reorder` for drag-and-drop reordering in `frontend/components/tasks/TaskList.tsx`
- [x] T039 [US3] Integrate `FilterTabs`, `ProgressBar`, and updated `TaskList` into tasks page in `frontend/app/tasks/page.tsx`

**Checkpoint**: Full task management with priorities, due dates, categories, drag-and-drop, filters, and progress bar.

---

## Phase 6: User Story 4 — Chatbot UI Refinement (Priority: P2)

**Goal**: Polished chat UI with avatars, typing indicator, suggestion chips, and conversation sidebar.

**Independent Test**: Send messages, verify avatar display, typing indicator, suggestion chips, and sidebar navigation.

### Backend

- [x] T040 [US4] Add `GET /api/{user_id}/conversations` endpoint listing user's conversations in `backend/app/api/routes/chat.py`
- [x] T041 [US4] Add `GET /api/{user_id}/chat/{conversation_id}` endpoint loading conversation messages in `backend/app/api/routes/chat.py`

### Frontend

- [x] T042 [US4] Update `ChatMessage` with avatar icons and distinct left/right alignment styling in `frontend/components/chat/ChatMessage.tsx`
- [x] T043 [P] [US4] Create `TypingIndicator` component with animated bouncing dots in `frontend/components/chat/TypingIndicator.tsx`
- [x] T044 [P] [US4] Create `SuggestionChips` component with animated quick-action chips in `frontend/components/chat/SuggestionChips.tsx`
- [x] T045 [US4] Create `ConversationSidebar` component listing past conversations with titles and timestamps in `frontend/components/chat/ConversationSidebar.tsx`
- [x] T046 [US4] Add `getConversations` and fix `getConversation` methods in `frontend/lib/chat-client.ts`
- [x] T047 [US4] Update `useChat` hook to load conversation list and restore conversation history from GET endpoint in `frontend/hooks/useChat.ts`
- [x] T048 [US4] Update `ChatContainer` layout to include collapsible sidebar, integrate `SuggestionChips` and `TypingIndicator` in `frontend/components/chat/ChatContainer.tsx`
- [x] T049 [US4] Add auto-scroll to latest message with "New message" indicator in `frontend/components/chat/ChatMessages.tsx`

**Checkpoint**: Chat UI is polished with avatars, typing indicator, suggestion chips, sidebar, and smooth scroll.

---

## Phase 7: User Story 5 — AI-Powered Workspace Features (Priority: P2)

**Goal**: AI subtask generation, smart suggestions, natural language date parsing, and daily summary.

**Independent Test**: Enter a goal phrase and verify subtask generation, enter natural language dates, view daily summary.

### Backend

- [x] T050 [US5] Add `generate_subtasks` MCP tool definition in `backend/app/agent/tools.py`
- [x] T051 [P] [US5] Add `daily_summary` MCP tool definition in `backend/app/agent/tools.py`
- [x] T052 [US5] Implement `generate_subtasks` operation (uses AI to break goal into tasks) in `backend/app/mcp/server.py` and `backend/app/mcp/operations.py`
- [x] T053 [P] [US5] Implement `daily_summary` operation (queries today's tasks, overdue, generates summary) in `backend/app/mcp/server.py` and `backend/app/mcp/operations.py`
- [x] T054 [US5] Update Cohere agent system prompt to handle subtask generation, smart suggestions, daily summaries, and natural language date parsing in `backend/app/agent/prompts.py`

### Frontend

- [x] T055 [US5] Add daily summary display section to tasks dashboard in `frontend/app/tasks/page.tsx`
- [x] T056 [US5] Add smart suggestion chips (based on user patterns) to task creation area in `frontend/components/tasks/TaskForm.tsx`

**Checkpoint**: AI features working — subtask breakdown, suggestions, NL date parsing, daily summary.

---

## Phase 8: User Story 6 — Advanced Authentication (Priority: P2)

**Goal**: Production-ready auth with refresh tokens, HTTP-only cookies, email verification, password reset, animated auth pages.

**Independent Test**: Register, login, refresh page (session persists), request password reset, verify email.

### Backend

- [x] T057 [US6] Implement refresh token generation and `POST /api/auth/refresh` endpoint with token rotation in `backend/app/api/routes/auth.py`
- [x] T058 [US6] Update login/register endpoints to set HTTP-only cookies (access + refresh tokens) in `backend/app/api/routes/auth.py`
- [x] T059 [US6] Implement `POST /api/auth/forgot-password` endpoint (generates reset token, sends email via Resend) in `backend/app/api/routes/auth.py`
- [x] T060 [P] [US6] Implement `POST /api/auth/reset-password` endpoint (validates token, updates password) in `backend/app/api/routes/auth.py`
- [x] T061 [P] [US6] Implement `POST /api/auth/verify-email` endpoint (validates verification token) in `backend/app/api/routes/auth.py`
- [x] T062 [US6] Update `create_test_jwt` and add `create_refresh_token`, `verify_refresh_token`, cookie helper functions in `backend/app/auth/jwt_handler.py`
- [x] T063 [US6] Update `get_current_user_id` dependency to support both cookie and Authorization header auth in `backend/app/api/deps.py`

### Frontend

- [x] T064 [US6] Update auth client to use cookie-based auth, add auto-refresh on 401, remove manual token headers in `frontend/lib/auth.ts`
- [x] T065 [US6] Update API client to work with cookie-based auth (`credentials: 'include'`) in `frontend/lib/api-client.ts`
- [x] T066 [US6] Create `ForgotPasswordForm` component in `frontend/components/auth/ForgotPasswordForm.tsx`
- [x] T067 [P] [US6] Create `ResetPasswordForm` component in `frontend/components/auth/ResetPasswordForm.tsx`
- [x] T068 [P] [US6] Create forgot-password page in `frontend/app/forgot-password/page.tsx`
- [x] T069 [P] [US6] Create reset-password page in `frontend/app/reset-password/page.tsx`
- [x] T070 [P] [US6] Create verify-email page in `frontend/app/verify-email/page.tsx`
- [x] T071 [US6] Add "Forgot Password?" link to `SignInForm` in `frontend/components/auth/SignInForm.tsx`
- [x] T072 [US6] Add animated entry transitions (fade-in, slide-up) to auth pages using framer-motion in `frontend/app/signin/page.tsx`, `frontend/app/signup/page.tsx`

**Checkpoint**: Auth is production-ready with refresh tokens, cookies, email verification, password reset, animated pages.

---

## Phase 9: User Story 7 — Keyboard Command Palette (Priority: P3)

**Goal**: Power-user command palette with Ctrl+K shortcut for quick navigation, task search, and action execution.

**Independent Test**: Press Ctrl+K, type a query, verify filtered results, select an action.

### Implementation

- [x] T073 [US7] Create `CommandPalette` component using `cmdk` + Radix Dialog with search, task index, navigation routes, and system commands in `frontend/components/workspace/CommandPalette.tsx`
- [x] T074 [US7] Create `useCommandPalette` hook with keyboard shortcut (Ctrl+K / Cmd+K) listener in `frontend/hooks/useCommandPalette.ts`
- [x] T075 [US7] Mount `CommandPalette` in root layout so it's available on every page in `frontend/app/layout.tsx`

**Checkpoint**: Command palette opens on Ctrl+K, searches tasks/commands, executes actions.

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: Final refinements affecting multiple stories

- [x] T076 [P] Create `FocusMode` component for distraction-free single-task view in `frontend/components/workspace/FocusMode.tsx`
- [x] T077 [P] Ensure responsive layout works correctly across all pages (320px to 2560px viewport) in all modified components
- [x] T078 Verify all animations run at 60fps using browser DevTools performance profiling
- [x] T079 [P] Update 404 page with design system styling in `frontend/app/not-found.tsx`
- [x] T080 Final cross-page consistency check: verify glassmorphism, gradients, typography, and theme toggle work uniformly

**Checkpoint**: All features polished, responsive, performant, and visually consistent.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 — BLOCKS all user stories
- **US1: Theme Toggle (Phase 3)**: Depends on Phase 2 — no story dependencies
- **US2: Visual Design (Phase 4)**: Depends on Phase 3 (needs theme system active)
- **US3: Task Enhancements (Phase 5)**: Depends on Phase 2 (backend schema) + Phase 4 (design system)
- **US4: Chatbot UI (Phase 6)**: Depends on Phase 4 (design system)
- **US5: AI Features (Phase 7)**: Depends on Phase 5 (task model with priority/due_date)
- **US6: Auth Upgrade (Phase 8)**: Depends on Phase 4 (design system for auth pages)
- **US7: Command Palette (Phase 9)**: Depends on Phase 5 (task data for search index)
- **Polish (Phase 10)**: Depends on all desired story phases being complete

### User Story Dependencies

- **US1 (P1)**: Foundation only — can start immediately after Phase 2
- **US2 (P1)**: Needs US1 (theme must be active for visual design work)
- **US3 (P1)**: Needs Phase 2 (backend schema) + US2 (design system)
- **US4 (P2)**: Needs US2 (design system) — independent of US3
- **US5 (P2)**: Needs US3 (task model enhancements) — independent of US4
- **US6 (P2)**: Needs US2 (design system) — independent of US3/US4/US5
- **US7 (P3)**: Needs US3 (task data) — independent of US4/US5/US6

### Parallel Opportunities

After Foundation (Phase 2) completes:
- **US4 + US6** can run in parallel (both only need design system)
- **US5 + US7** can start once US3 completes (both need task model)
- Within each story, tasks marked [P] can run in parallel

---

## Parallel Example: User Story 3

```bash
# Backend tasks can run in parallel:
Task: T026 "PATCH /api/tasks/reorder endpoint" in backend/app/api/routes/tasks.py
Task: T027 "Category CRUD routes" in backend/app/api/routes/categories.py

# Frontend components can run in parallel:
Task: T034 "CountdownBadge component" in frontend/components/tasks/CountdownBadge.tsx
Task: T035 "FilterTabs component" in frontend/components/tasks/FilterTabs.tsx
Task: T036 "ProgressBar component" in frontend/components/tasks/ProgressBar.tsx
```

---

## Implementation Strategy

### MVP First (User Stories 1 + 2 + 3 Only)

1. Complete Phase 1: Setup (install dependencies)
2. Complete Phase 2: Foundation (schema + design tokens)
3. Complete Phase 3: US1 — Theme Toggle
4. Complete Phase 4: US2 — Visual Design System
5. Complete Phase 5: US3 — Enhanced Task Management
6. **STOP and VALIDATE**: App has premium visual design with enhanced tasks
7. Deploy/demo if ready

### Incremental Delivery

1. Setup + Foundation → Infrastructure ready
2. US1 + US2 → Premium visual identity (demo-able)
3. US3 → Enhanced task management (major feature unlock)
4. US4 → Polished chat UI
5. US5 → AI workspace features
6. US6 → Production-ready auth
7. US7 → Command palette (power-user polish)
8. Polish → Final consistency pass

### Suggested MVP Scope

**User Stories 1-3** (Theme + Visual Design + Task Enhancements) = Tasks T001-T039

This delivers: dark/light mode, glassmorphism design, and enhanced task management — the most visible and impactful changes.

---

## Summary

| Phase | Story | Task Count |
|-------|-------|------------|
| Setup | — | 3 (T001-T003) |
| Foundation | — | 10 (T004-T013) |
| US1: Theme Toggle | P1 | 5 (T014-T018) |
| US2: Visual Design | P1 | 7 (T019-T025) |
| US3: Task Enhancements | P1 | 14 (T026-T039) |
| US4: Chatbot UI | P2 | 10 (T040-T049) |
| US5: AI Features | P2 | 7 (T050-T056) |
| US6: Auth Upgrade | P2 | 16 (T057-T072) |
| US7: Command Palette | P3 | 3 (T073-T075) |
| Polish | — | 5 (T076-T080) |
| **Total** | | **80 tasks** |

## Notes

- [P] tasks = different files, no dependencies on incomplete tasks
- [Story] label maps task to specific user story for traceability
- Each user story is independently completable and testable
- No test tasks generated (not explicitly requested in spec)
