# Tasks: Modern UI/UX & Product Experience

**Input**: Design documents from `/specs/004-modern-ui-ux/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/components.md

**Tests**: Manual visual testing per plan.md (no automated tests requested)

**Organization**: Tasks grouped by user story for independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1-US5)
- All paths relative to `frontend/` directory

---

## Phase 1: Setup (Design System Foundation)

**Purpose**: Install dependencies and configure design tokens for all subsequent work

- [ ] T001 Install shadcn/ui dependencies (clsx, tailwind-merge, class-variance-authority) in frontend/package.json
- [ ] T002 Install Lucide React icon library in frontend/package.json
- [ ] T003 Create cn() utility function in frontend/lib/utils.ts
- [ ] T004 Update CSS variables for design tokens in frontend/app/globals.css
- [ ] T005 [P] Create shadcn components.json configuration in frontend/components.json
- [ ] T006 [P] Create Button component in frontend/components/ui/button.tsx
- [ ] T007 [P] Create Card component in frontend/components/ui/card.tsx
- [ ] T008 [P] Create Input component in frontend/components/ui/input.tsx
- [ ] T009 [P] Create Label component in frontend/components/ui/label.tsx
- [ ] T010 [P] Create Checkbox component in frontend/components/ui/checkbox.tsx

**Checkpoint**: Design system ready - all shadcn primitives available

---

## Phase 2: Foundational (Shared Components)

**Purpose**: Create shared components used across multiple user stories

**⚠️ CRITICAL**: These components are dependencies for all user story phases

- [ ] T011 Create LoadingSpinner component in frontend/components/shared/LoadingSpinner.tsx
- [ ] T012 [P] Create ErrorMessage component in frontend/components/shared/ErrorMessage.tsx
- [ ] T013 Update root layout with design system fonts in frontend/app/layout.tsx
- [ ] T014 Update api-client.ts redirect path from /auth/login to /signin in frontend/lib/api-client.ts

**Checkpoint**: Foundation ready - user story implementation can begin

---

## Phase 3: User Story 1 - Landing Page (Priority: P1) 🎯 MVP

**Goal**: First-time visitor understands app purpose and can navigate to signup/signin

**Independent Test**: Open http://localhost:3000/ as new user - see hero, 3 benefits, 2 CTA buttons within 5 seconds

### Implementation for User Story 1

- [ ] T015 [P] [US1] Create Hero component with headline and description in frontend/components/landing/Hero.tsx
- [ ] T016 [P] [US1] Create Features component with 3 benefit cards in frontend/components/landing/Features.tsx
- [ ] T017 [P] [US1] Create CTAButtons component with Get Started and Sign In in frontend/components/landing/CTAButtons.tsx
- [ ] T018 [US1] Rewrite landing page composing Hero, Features, CTAButtons in frontend/app/page.tsx
- [ ] T019 [US1] Add responsive layout styles for mobile viewports in landing components
- [ ] T020 [US1] Add subtle hover animations to CTA buttons

**Checkpoint**: Landing page complete - visitors understand app and can navigate to auth

---

## Phase 4: User Story 2 - Sign Up Flow (Priority: P1)

**Goal**: New user creates account and lands in tasks workspace

**Independent Test**: Click "Get Started" from landing → complete signup form → verify redirect to /tasks

### Implementation for User Story 2

- [ ] T021 [P] [US2] Create AuthCard wrapper component in frontend/components/auth/AuthCard.tsx
- [ ] T022 [US2] Create SignUpForm with email/password validation in frontend/components/auth/SignUpForm.tsx
- [ ] T023 [US2] Create signup page route at /signup in frontend/app/signup/page.tsx
- [ ] T024 [US2] Add loading state during form submission in SignUpForm
- [ ] T025 [US2] Add human-readable error messages for validation failures
- [ ] T026 [US2] Add link to signin page for existing users

**Checkpoint**: Signup flow complete - new users can create accounts

---

## Phase 5: User Story 3 - Sign In Flow (Priority: P1)

**Goal**: Returning user logs in and accesses their tasks

**Independent Test**: Click "Sign In" from landing → enter credentials → verify redirect to /tasks

### Implementation for User Story 3

- [ ] T027 [US3] Create SignInForm with email/password fields in frontend/components/auth/SignInForm.tsx
- [ ] T028 [US3] Create signin page route at /signin in frontend/app/signin/page.tsx
- [ ] T029 [US3] Add loading state during form submission in SignInForm
- [ ] T030 [US3] Add error message for invalid credentials
- [ ] T031 [US3] Add link to signup page for new users
- [ ] T032 [US3] Remove old auth routes (frontend/app/auth/ folder)

**Checkpoint**: Signin flow complete - returning users can access their tasks

---

## Phase 6: User Story 4 - Task Dashboard (Priority: P1)

**Goal**: Authenticated user manages tasks with full CRUD operations

**Independent Test**: Login → create task → toggle complete → edit → delete → logout

### Implementation for User Story 4

- [ ] T033 [P] [US4] Create Header component with app name and logout in frontend/components/tasks/Header.tsx
- [ ] T034 [P] [US4] Create EmptyState component for zero tasks in frontend/components/tasks/EmptyState.tsx
- [ ] T035 [P] [US4] Create TaskCard component with checkbox, title, actions in frontend/components/tasks/TaskCard.tsx
- [ ] T036 [US4] Update TaskList to use new TaskCard components in frontend/components/tasks/TaskList.tsx
- [ ] T037 [US4] Update TaskForm with modern styling in frontend/components/tasks/TaskForm.tsx
- [ ] T038 [US4] Redesign tasks page layout with Header in frontend/app/tasks/page.tsx
- [ ] T039 [US4] Add visual feedback for task completion (strikethrough, opacity)
- [ ] T040 [US4] Add loading skeleton while fetching tasks
- [ ] T041 [US4] Implement logout functionality redirecting to landing page
- [ ] T042 [US4] Add route protection - redirect unauthenticated to /signin

**Checkpoint**: Task dashboard complete - full task management functionality

---

## Phase 7: User Story 5 - Visual Consistency (Priority: P2)

**Goal**: Cohesive design system across all pages

**Independent Test**: Navigate all pages - verify consistent typography, colors, spacing, hover states

### Implementation for User Story 5

- [ ] T043 [US5] Create 404 not-found page in frontend/app/not-found.tsx
- [ ] T044 [P] [US5] Add consistent focus rings to all interactive elements
- [ ] T045 [P] [US5] Add hover states to all buttons and links
- [ ] T046 [US5] Verify typography scale consistency across all pages
- [ ] T047 [US5] Verify color palette consistency across all pages
- [ ] T048 [US5] Add smooth page transitions

**Checkpoint**: Visual polish complete - consistent professional appearance

---

## Phase 8: Polish & Edge Cases

**Purpose**: Handle edge cases and final refinements

- [ ] T049 Handle long task titles with text truncation (ellipsis)
- [ ] T050 Disable buttons during form submission to prevent double-clicks
- [ ] T051 Handle session expiry gracefully (redirect to signin with message)
- [ ] T052 Add loading states for all API operations
- [ ] T053 Ensure all error messages are human-readable (no technical codes)
- [ ] T054 Mobile responsiveness pass on all pages
- [ ] T055 Run full user flow validation per quickstart.md checklist

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1 (Setup) ─────────────────────────────────────────┐
                                                         │
Phase 2 (Foundation) ────────────────────────────────────┤
                                                         │
     ┌───────────────────────────────────────────────────┘
     │
     ├─→ Phase 3 (US1: Landing)     ─┐
     ├─→ Phase 4 (US2: Sign Up)      ├─→ Can run in parallel after Phase 2
     ├─→ Phase 5 (US3: Sign In)      │
     └─→ Phase 6 (US4: Tasks)       ─┘
                                     │
                                     ├─→ Phase 7 (US5: Polish) after US1-4
                                     │
                                     └─→ Phase 8 (Edge Cases) after US5
```

### User Story Dependencies

| Story | Depends On | Can Parallel With |
|-------|------------|-------------------|
| US1 (Landing) | Phase 2 | US2, US3, US4 |
| US2 (Sign Up) | Phase 2, US1 (CTA link) | US3 |
| US3 (Sign In) | Phase 2, US1 (CTA link) | US2 |
| US4 (Tasks) | Phase 2, US2 or US3 (need auth) | None |
| US5 (Visual) | US1, US2, US3, US4 | None |

### Parallel Opportunities

**Phase 1 - Setup (parallel after T004):**
```
T005, T006, T007, T008, T009, T010 - All shadcn components
```

**Phase 2 - Foundation:**
```
T011, T012 - Shared components can be parallel
```

**Phase 3 - Landing (parallel):**
```
T015, T016, T017 - Hero, Features, CTAButtons are independent
```

**Phase 6 - Tasks (parallel):**
```
T033, T034, T035 - Header, EmptyState, TaskCard are independent
```

**Phase 7 - Visual Polish (parallel):**
```
T044, T045 - Focus rings and hover states are independent
```

---

## Parallel Execution Examples

### Landing Page Components (US1)
```bash
# Launch simultaneously:
Task: "Create Hero component in frontend/components/landing/Hero.tsx"
Task: "Create Features component in frontend/components/landing/Features.tsx"
Task: "Create CTAButtons component in frontend/components/landing/CTAButtons.tsx"
```

### Task Dashboard Components (US4)
```bash
# Launch simultaneously:
Task: "Create Header component in frontend/components/tasks/Header.tsx"
Task: "Create EmptyState component in frontend/components/tasks/EmptyState.tsx"
Task: "Create TaskCard component in frontend/components/tasks/TaskCard.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T010)
2. Complete Phase 2: Foundation (T011-T014)
3. Complete Phase 3: Landing Page (T015-T020)
4. **STOP and VALIDATE**: Can visitor understand app? See CTAs?
5. Demo landing page

### Core Auth Flow

1. After MVP, add Phase 4: Sign Up (T021-T026)
2. Add Phase 5: Sign In (T027-T032)
3. **VALIDATE**: Can users create account and log in?

### Full Product

1. Add Phase 6: Task Dashboard (T033-T042)
2. **VALIDATE**: Full CRUD on tasks works?
3. Add Phase 7: Visual Polish (T043-T048)
4. Add Phase 8: Edge Cases (T049-T055)
5. **FINAL VALIDATION**: Run quickstart.md checklist

### Recommended Execution Order

For single developer working sequentially:

```
T001 → T002 → T003 → T004 → (T005-T010 parallel) →
T011 → T012 → T013 → T014 →
(T015-T017 parallel) → T018 → T019 → T020 →
T021 → T022 → T023 → T024 → T025 → T026 →
T027 → T028 → T029 → T030 → T031 → T032 →
(T033-T035 parallel) → T036 → T037 → T038 → T039 → T040 → T041 → T042 →
T043 → (T044-T045 parallel) → T046 → T047 → T048 →
T049 → T050 → T051 → T052 → T053 → T054 → T055
```

---

## Summary

| Phase | Tasks | Parallel Tasks | Story |
|-------|-------|----------------|-------|
| 1. Setup | 10 | 6 | - |
| 2. Foundation | 4 | 2 | - |
| 3. Landing | 6 | 3 | US1 |
| 4. Sign Up | 6 | 1 | US2 |
| 5. Sign In | 6 | 0 | US3 |
| 6. Tasks | 10 | 3 | US4 |
| 7. Visual | 6 | 2 | US5 |
| 8. Polish | 7 | 0 | - |
| **Total** | **55** | **17** | **5 stories** |

---

## Notes

- All paths are relative to `frontend/` directory
- No backend changes required
- Existing auth logic in `lib/auth.ts` and `lib/api-client.ts` preserved
- shadcn/ui components can be installed via CLI or copied manually
- Visual testing replaces automated tests per plan.md
