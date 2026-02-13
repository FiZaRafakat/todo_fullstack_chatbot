# Implementation Plan: Creative AI Workspace UI Revamp

**Branch**: `008-ai-workspace-revamp` | **Date**: 2026-02-11 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/008-ai-workspace-revamp/spec.md`

## Summary

Transform the existing Todo Fullstack application into a premium AI-first creative workspace. This involves: (1) a dark/light theme system with glassmorphism design tokens, (2) enhanced task management with priority, due dates, categories, drag-and-drop, and progress tracking, (3) refined chatbot UI with avatars, typing indicators, suggestion chips, and conversation sidebar, (4) AI workspace features via the existing Cohere agent (subtask generation, smart suggestions, daily summary), (5) production-ready authentication with refresh tokens, HTTP-only cookies, email verification, and password reset, and (6) premium features including a command palette and focus mode.

## Technical Context

**Language/Version**: TypeScript 5.7 (frontend), Python 3.11+ (backend)
**Primary Dependencies**: Next.js 16 (App Router), React 19, Tailwind CSS 4.1, FastAPI, SQLModel, Cohere SDK
**New Dependencies**: next-themes, framer-motion, date-fns, cmdk, additional Radix UI components
**Storage**: Neon Serverless PostgreSQL (existing) / SQLite for dev
**Testing**: Manual testing, browser DevTools performance profiling
**Target Platform**: Responsive web application (320px - 2560px viewport)
**Project Type**: Web application (frontend + backend)
**Performance Goals**: 60fps animations, <300ms theme transitions, <500ms drag-and-drop
**Constraints**: Stateless backend (constitution), all mutations via MCP tools, no server-side sessions
**Scale/Scope**: Single-user per session, ~7 pages, ~33 new functional requirements

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Pre-Design | Post-Design | Notes |
|-----------|-----------|-------------|-------|
| Agent-First Architecture | PASS | PASS | AI features (FR-022 to FR-025) flow through Cohere agent + MCP tools |
| Stateless by Design | PASS | PASS | Theme in localStorage, auth via stateless JWT cookies, no server sessions |
| Tool-Driven Behavior | PASS | PASS | Task mutations (create, update, reorder) through MCP tools with extended schemas |
| Spec-Driven Development | PASS | PASS | Following specify -> plan -> task -> implement workflow |
| Separation of Concerns | PASS | PASS | UI layer separate from agent layer separate from MCP/backend layer |

**Technology deviations (inherited, not new)**:
- Frontend uses custom React components, not OpenAI ChatKit (pre-existing deviation from constitution)
- AI uses Cohere SDK, not OpenAI Agents SDK (pre-existing deviation)

## Project Structure

### Documentation (this feature)

```text
specs/008-ai-workspace-revamp/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0 research decisions
├── data-model.md        # Entity schema changes
├── quickstart.md        # Development setup guide
├── contracts/
│   └── api-contracts.md # API endpoint contracts
├── checklists/
│   └── requirements.md  # Spec quality checklist
└── tasks.md             # Phase 2 output (created by /sp.tasks)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── models/
│   │   ├── task.py          # Modified: +priority, +due_date, +category_id, +display_order
│   │   ├── user.py          # Modified: +email_verified, +tokens, +reset fields
│   │   ├── category.py      # New: Category model
│   │   ├── conversation.py  # Unchanged
│   │   └── message.py       # Unchanged
│   ├── schemas/
│   │   ├── task.py          # Modified: +priority, +due_date, +category_id in create/update
│   │   ├── chat.py          # Unchanged
│   │   └── category.py      # New: Category request/response schemas
│   ├── api/routes/
│   │   ├── tasks.py         # Modified: +reorder endpoint, +new query params
│   │   ├── auth.py          # Modified: +refresh, +forgot-password, +reset-password, +verify-email
│   │   ├── chat.py          # Modified: +GET conversations list, +GET conversation detail
│   │   ├── categories.py    # New: Category CRUD
│   │   └── mcp.py           # Unchanged
│   ├── agent/
│   │   └── tools.py         # Modified: +priority/due_date/category in MCP tool schemas
│   ├── mcp/
│   │   ├── server.py        # Modified: +generate_subtasks, +daily_summary tools
│   │   └── operations.py    # Modified: +new fields in task operations
│   └── auth/
│       └── jwt_handler.py   # Modified: +refresh token logic, +cookie helpers
│
frontend/
├── app/
│   ├── globals.css          # Modified: +dark theme variables, +glassmorphism utilities, +gradient tokens
│   ├── layout.tsx           # Modified: +ThemeProvider wrapper
│   ├── page.tsx             # Modified: apply design system
│   ├── signin/page.tsx      # Modified: +animated transitions
│   ├── signup/page.tsx      # Modified: +animated transitions
│   ├── tasks/page.tsx       # Modified: integrate enhanced task UI
│   ├── chat/page.tsx        # Modified: integrate refined chat UI
│   ├── forgot-password/     # New: password reset request page
│   ├── reset-password/      # New: password reset form page
│   └── verify-email/        # New: email verification page
├── components/
│   ├── ui/                  # Modified: apply glassmorphism, dark mode to all primitives
│   ├── theme/
│   │   └── ThemeToggle.tsx  # New: dark/light mode toggle button
│   ├── tasks/
│   │   ├── TaskCard.tsx     # Modified: +priority badge, +countdown, +category tag, +drag handle
│   │   ├── TaskForm.tsx     # Modified: +priority select, +date picker, +category select
│   │   ├── TaskList.tsx     # Modified: +drag-and-drop reorder via framer-motion
│   │   ├── FilterTabs.tsx   # New: animated filter tabs
│   │   ├── ProgressBar.tsx  # New: completion progress bar
│   │   └── CountdownBadge.tsx # New: live due date countdown
│   ├── chat/
│   │   ├── ChatMessage.tsx  # Modified: +avatars, +right/left alignment
│   │   ├── ChatInput.tsx    # Modified: +suggestion chips
│   │   ├── ChatContainer.tsx # Modified: +sidebar layout
│   │   ├── ConversationSidebar.tsx # New: conversation history sidebar
│   │   ├── TypingIndicator.tsx    # New: animated AI thinking indicator
│   │   └── SuggestionChips.tsx    # New: quick action chips
│   ├── auth/
│   │   ├── SignInForm.tsx   # Modified: +animated entry, +forgot password link
│   │   ├── SignUpForm.tsx   # Modified: +animated entry
│   │   ├── ForgotPasswordForm.tsx # New
│   │   └── ResetPasswordForm.tsx  # New
│   └── workspace/
│       ├── CommandPalette.tsx # New: Ctrl+K command palette
│       └── FocusMode.tsx      # New: distraction-free task view
├── hooks/
│   ├── useChat.ts           # Modified: +conversation loading from GET endpoint
│   ├── useTheme.ts          # New: theme toggle hook (wraps next-themes)
│   └── useCommandPalette.ts # New: keyboard shortcut + palette state
├── lib/
│   ├── api-client.ts        # Modified: +category endpoints, +reorder endpoint, +cookie auth
│   ├── auth.ts              # Modified: +cookie-based auth, +refresh logic, +forgot/reset
│   ├── chat-client.ts       # Modified: +getConversations, fix getConversation
│   └── types.ts             # Modified: +priority, +due_date, +category fields, +new interfaces
└── tailwind.config.ts       # Modified: +darkMode: 'class', +theme colors from CSS vars
```

**Structure Decision**: Web application (Option 2) with existing `backend/` + `frontend/` directories. No structural changes to the repository layout.

## Complexity Tracking

No constitution violations requiring justification. All changes align with existing principles.

## Implementation Phases

### Phase 1: Design System Foundation

**Scope**: FR-001 to FR-007 (Visual Design System)

1. Install `next-themes` dependency
2. Add `.dark` CSS variables to `globals.css` with glassmorphism and gradient tokens
3. Configure `darkMode: 'class'` in Tailwind config, register all CSS variables as Tailwind colors
4. Create `ThemeProvider` wrapper in `layout.tsx`
5. Create `ThemeToggle` component
6. Apply glassmorphism utilities (backdrop-blur, translucent backgrounds) to card/panel components
7. Apply gradient accent system to buttons, active states, progress indicators
8. Add micro-interaction transitions to all interactive elements
9. Update all existing components to use Tailwind theme classes instead of inline `style={{ color: "hsl(var(...))" }}`

**Dependencies**: None (foundation layer)
**Validates**: SC-001, SC-002, SC-009

### Phase 2: Task Model & Backend Enhancements

**Scope**: FR-008 to FR-015 (backend portion)

1. Add `priority`, `due_date`, `category_id`, `display_order` fields to Task model
2. Create Category model and seed default categories
3. Update task schemas (TaskCreate, TaskUpdate, TaskResponse)
4. Add `PATCH /api/tasks/reorder` endpoint
5. Add `POST/GET/DELETE /api/categories` endpoints
6. Update task list query with new filter params and default sort by display_order
7. Update MCP tool schemas for add_task, update_task, list_tasks with new parameters
8. Update MCP server operations to handle new fields

**Dependencies**: None (parallel with Phase 1)
**Validates**: SC-003, SC-010

### Phase 3: Task UI Enhancements

**Scope**: FR-008 to FR-015 (frontend portion)

1. Install `framer-motion` and `date-fns` dependencies
2. Update `TaskForm` with priority selector, date picker, category dropdown
3. Create `CountdownBadge` component with live countdown using date-fns
4. Update `TaskCard` with priority indicator, countdown badge, category tag
5. Create `FilterTabs` component with animated tab transitions
6. Implement drag-and-drop reorder using framer-motion `Reorder`
7. Create `ProgressBar` component with animated fill
8. Update `TaskList` to integrate all new components
9. Update frontend types and API client for new task fields

**Dependencies**: Phase 1 (design system), Phase 2 (backend endpoints)
**Validates**: SC-003, SC-010

### Phase 4: Chatbot UI Refinement

**Scope**: FR-016 to FR-021

1. Add `GET /api/{user_id}/conversations` backend endpoint
2. Add `GET /api/{user_id}/chat/{conversation_id}` backend endpoint
3. Update `ChatMessage` with avatars and distinct left/right alignment styling
4. Create `TypingIndicator` component with animated dots
5. Create `SuggestionChips` component below chat input
6. Create `ConversationSidebar` with conversation history list
7. Update `ChatContainer` layout to include sidebar (collapsible on mobile)
8. Update `useChat` hook to load conversation history from GET endpoint
9. Add auto-scroll behavior with "New message" indicator

**Dependencies**: Phase 1 (design system)
**Validates**: SC-002

### Phase 5: Authentication Upgrade

**Scope**: FR-026 to FR-031

1. Add email verification and password reset fields to User model
2. Create `POST /api/auth/refresh` endpoint with refresh token rotation
3. Create `POST /api/auth/forgot-password` endpoint (sends email via Resend)
4. Create `POST /api/auth/reset-password` endpoint
5. Create `POST /api/auth/verify-email` endpoint
6. Migrate token storage from localStorage to HTTP-only cookies
7. Update frontend auth client for cookie-based auth with automatic refresh
8. Create `ForgotPasswordForm` and `ResetPasswordForm` frontend components
9. Create forgot-password, reset-password, verify-email pages
10. Add animated entry transitions to auth pages using framer-motion
11. Update API client to work with cookie-based auth (remove manual Authorization headers)

**Dependencies**: Phase 1 (design system for auth page styling)
**Validates**: SC-007, SC-008

### Phase 6: AI Workspace Features

**Scope**: FR-022 to FR-025

1. Add `generate_subtasks` MCP tool and server operation
2. Add `daily_summary` MCP tool and server operation
3. Update Cohere agent system prompt to handle subtask generation, smart suggestions, and daily summaries
4. Update agent runner to support new tool types
5. Frontend integration: subtask generation via chat or dedicated UI
6. Frontend integration: daily summary display on dashboard
7. Natural language date parsing handled by Cohere agent (extracts dates from user input and passes ISO format to add_task tool)

**Dependencies**: Phase 2 (task model with priority/due_date), Phase 4 (chat UI)
**Validates**: SC-004, SC-005

### Phase 7: Premium Features

**Scope**: FR-032, FR-033

1. Install `cmdk` dependency
2. Create `CommandPalette` component with Radix Dialog + cmdk search
3. Implement keyboard shortcut (Ctrl+K / Cmd+K) listener
4. Index tasks, navigation routes, and system commands in command palette
5. Create `FocusMode` component for single-task distraction-free view
6. Add focus mode toggle to task cards and command palette

**Dependencies**: Phase 1 (design system), Phase 3 (task data)
**Validates**: SC-006

## Risk Analysis

| Risk | Impact | Mitigation |
|------|--------|------------|
| Cohere v2 API compatibility with tool calling for new MCP tools | High | Test tool call round-trip early in Phase 6; fallback to formatted text responses if tool calling fails |
| Framer-motion bundle size impact on page load | Medium | Use dynamic imports for framer-motion components; measure bundle before/after |
| HTTP-only cookie auth breaking existing API client patterns | High | Implement cookie auth as additive (support both token and cookie) during migration; cut over after validation |
| SQLite to PostgreSQL schema migration for new fields | Medium | Use SQLModel's create_all for development; document manual migration steps for production Neon DB |
| Glassmorphism backdrop-blur performance on low-end devices | Low | Use CSS `@supports` to gracefully degrade to solid backgrounds when backdrop-filter is unsupported |

## ADR Candidates

The following architectural decisions were made during this plan. Consider documenting if they need to be referenced later:

- **Theme System**: next-themes + Tailwind class strategy (see research.md R-001)
- **Animation Strategy**: CSS transitions + framer-motion hybrid (see research.md R-002)
- **Auth Token Storage**: HTTP-only cookies with refresh token rotation (see research.md R-007)
