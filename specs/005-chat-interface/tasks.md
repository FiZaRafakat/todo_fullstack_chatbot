# Tasks: Chat Interface (Frontend)

**Input**: Design documents from `/specs/005-chat-interface/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: No automated tests specified in spec. Manual testing per acceptance scenarios.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `frontend/` at repository root
- Components: `frontend/components/chat/`
- Library: `frontend/lib/`
- Hooks: `frontend/hooks/`
- Pages: `frontend/app/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and chat-specific dependencies

- [x] T001 Create `frontend/components/chat/` directory structure
- [x] T002 Add chat-related TypeScript types to `frontend/lib/types.ts` (Message, Conversation, ChatResponse, etc. from data-model.md)
- [x] T003 [P] Create `frontend/hooks/` directory if not exists

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T004 Create chat API client `frontend/lib/chat-client.ts` with `sendMessage()` and `getConversation()` functions
- [x] T005 Create `useChat` hook in `frontend/hooks/useChat.ts` with state management for messages, loading, error
- [x] T006 [P] Create mock API mode in `frontend/lib/chat-client.ts` for development without backend

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel ✅

---

## Phase 3: User Story 1 - Send Message and Receive Response (Priority: P1) 🎯 MVP

**Goal**: Authenticated users can type messages and receive AI responses in chat bubbles

**Independent Test**: Log in, type "Show my tasks", verify user message displays as bubble, loading indicator appears, then assistant response displays

### Implementation for User Story 1

- [x] T007 [P] [US1] Create `ChatMessage` component in `frontend/components/chat/ChatMessage.tsx` with role-based styling (user right/blue, assistant left/gray)
- [x] T008 [P] [US1] Create `ChatInput` component in `frontend/components/chat/ChatInput.tsx` with text field and send button
- [x] T009 [US1] Create `ChatMessages` component in `frontend/components/chat/ChatMessages.tsx` with message list and auto-scroll to latest
- [x] T010 [US1] Create `LoadingIndicator` component in `frontend/components/chat/LoadingIndicator.tsx` with typing dots animation
- [x] T011 [US1] Create `ChatContainer` component in `frontend/components/chat/ChatContainer.tsx` integrating ChatMessages, ChatInput, LoadingIndicator
- [x] T012 [US1] Wire `ChatContainer` to `useChat` hook for state management and API calls
- [x] T013 [US1] Add optimistic message display (show user message immediately before API response)
- [x] T014 [US1] Add input validation to prevent empty message submission in `ChatInput.tsx`

**Checkpoint**: At this point, User Story 1 should be fully functional - users can send/receive messages with proper styling ✅

---

## Phase 4: User Story 2 - Authentication-Gated Access (Priority: P1) 🎯 MVP

**Goal**: Unauthenticated users are redirected to sign-in; authenticated users access chat

**Independent Test**: Visit `/chat` without logging in, verify redirect to `/signin`. Log in, verify access to chat page.

### Implementation for User Story 2

- [x] T015 [US2] Create chat page route in `frontend/app/chat/page.tsx` with Better Auth session check
- [x] T016 [US2] Implement authentication redirect logic in `frontend/app/chat/page.tsx` (redirect to `/signin` if no session)
- [x] T017 [US2] Add loading state while checking authentication status
- [x] T018 [US2] Handle session expiry during chat (redirect on 401 from API)

**Checkpoint**: At this point, User Story 2 is complete - chat is protected and only accessible to authenticated users ✅

---

## Phase 5: User Story 3 - Resume Existing Conversation (Priority: P2)

**Goal**: Returning users see previous conversation history when they return to chat

**Independent Test**: Have a conversation, refresh page or navigate away and back, verify previous messages load

### Implementation for User Story 3

- [x] T019 [US3] Add localStorage persistence for `conversation_id` in `frontend/hooks/useChat.ts`
- [x] T020 [US3] Implement conversation loading on mount in `useChat` hook (call `getConversation` if stored ID exists)
- [x] T021 [US3] Create `EmptyState` component in `frontend/components/chat/EmptyState.tsx` with welcome message and suggested prompts
- [x] T022 [US3] Conditionally render `EmptyState` when no messages exist in `ChatContainer.tsx`
- [x] T023 [US3] Handle conversation not found (clear stored ID, show empty state)

**Checkpoint**: At this point, User Story 3 is complete - conversations persist across page loads ✅

---

## Phase 6: User Story 4 - Handle Errors Gracefully (Priority: P2)

**Goal**: Users see clear error messages with retry option when things go wrong

**Independent Test**: Disconnect network or simulate backend error, send message, verify error displays with retry button

### Implementation for User Story 4

- [x] T024 [P] [US4] Create `ErrorDisplay` component in `frontend/components/chat/ErrorDisplay.tsx` with error message and retry button
- [x] T025 [US4] Add error state handling in `ChatContainer.tsx` to render `ErrorDisplay` when error exists
- [x] T026 [US4] Implement retry logic in `useChat` hook (preserve last message, retry on button click)
- [x] T027 [US4] Add error dismissal functionality (clear error and allow new input)
- [x] T028 [US4] Handle specific error codes from API (401 → redirect, 500 → show retry)

**Checkpoint**: At this point, User Story 4 is complete - errors are handled gracefully with retry option ✅

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final refinements affecting multiple user stories

- [x] T029 [P] Add responsive design styles to all chat components (mobile-friendly)
- [x] T030 [P] Add keyboard shortcuts (Enter to send, Shift+Enter for newline) in `ChatInput.tsx`
- [x] T031 Add message length validation and warning for >10,000 characters
- [x] T032 Add disabled state to input during loading in `ChatInput.tsx`
- [x] T033 Add timestamp display formatting for messages
- [x] T034 [P] Add navigation link to `/chat` in main layout or navigation component
- [x] T035 Final visual polish - ensure consistent spacing, colors, and typography

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - US1 and US2 are both P1 priority - can proceed in parallel after foundation
  - US3 and US4 are P2 priority - can proceed after US1/US2 or in parallel
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 3 (P2)**: Can start after Foundational (Phase 2) - Builds on US1 components but independently testable
- **User Story 4 (P2)**: Can start after Foundational (Phase 2) - Builds on US1 components but independently testable

### Within Each User Story

- Components marked [P] can be built in parallel
- Container components depend on child components
- Hook integration depends on component structure

### Parallel Opportunities

**Phase 1 (Setup)**:
- T001, T002, T003 can all run in parallel

**Phase 2 (Foundational)**:
- T004, T005 sequential (hook depends on client)
- T006 can run in parallel with T004

**Phase 3 (US1)**:
- T007, T008, T010 can run in parallel (independent components)
- T009 depends on T007
- T011 depends on T007, T008, T009, T010
- T012-T014 sequential after T011

**Phase 4-6 (US2-4)**:
- Can run in parallel with each other after Phase 2

**Phase 7 (Polish)**:
- T029, T030, T034 can run in parallel

---

## Parallel Execution Example: Phase 3 (User Story 1)

```bash
# Wave 1: Independent components (parallel)
T007: ChatMessage.tsx     # Can start immediately
T008: ChatInput.tsx       # Can start immediately
T010: LoadingIndicator.tsx # Can start immediately

# Wave 2: Dependent on Wave 1
T009: ChatMessages.tsx    # After T007

# Wave 3: Container assembly
T011: ChatContainer.tsx   # After T007, T008, T009, T010

# Wave 4: Integration (sequential)
T012: Wire to useChat     # After T011
T013: Optimistic updates  # After T012
T014: Input validation    # After T012
```

---

## Implementation Strategy

### MVP Scope (Recommended)

**Phase 1 + Phase 2 + Phase 3 + Phase 4 = MVP**

- Setup and Foundation: Infrastructure
- User Story 1: Core chat functionality (send/receive)
- User Story 2: Authentication protection

This delivers a functional, secure chat interface that users can interact with.

### Incremental Delivery

1. **Increment 1 (MVP)**: US1 + US2 - Working authenticated chat
2. **Increment 2**: US3 - Conversation persistence
3. **Increment 3**: US4 - Error handling polish
4. **Increment 4**: Phase 7 - Final polish

---

## Task Summary

| Phase | Tasks | Parallel | Story |
|-------|-------|----------|-------|
| Phase 1: Setup | 3 | 3 | - |
| Phase 2: Foundational | 3 | 1 | - |
| Phase 3: US1 | 8 | 3 | US1 |
| Phase 4: US2 | 4 | 0 | US2 |
| Phase 5: US3 | 5 | 0 | US3 |
| Phase 6: US4 | 5 | 1 | US4 |
| Phase 7: Polish | 7 | 4 | - |
| **Total** | **35** | **12** | - |

### Tasks by User Story

| User Story | Priority | Task Count | Independent Test |
|------------|----------|------------|------------------|
| US1: Send/Receive | P1 | 8 | Send message, see response |
| US2: Auth Gate | P1 | 4 | Access /chat without login |
| US3: Resume Conv | P2 | 5 | Refresh page, see history |
| US4: Error Handle | P2 | 5 | Simulate error, see retry |

---

## Verification Checklist

After all tasks complete, verify:

- [ ] Chat page accessible at `/chat`
- [ ] Unauthenticated users redirected to `/signin`
- [ ] Messages display with user (right/blue) and assistant (left/gray) styling
- [ ] Loading indicator shows during API call
- [ ] Conversation persists after page refresh
- [ ] Empty state shows for new users
- [ ] Error messages display with retry option
- [ ] Auto-scroll to latest message works
- [ ] Input disabled during loading
- [ ] Empty messages cannot be submitted
