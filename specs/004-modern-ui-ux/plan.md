# Implementation Plan: Modern UI/UX & Product Experience

**Branch**: `004-modern-ui-ux` | **Date**: 2026-02-08 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/004-modern-ui-ux/spec.md`

---

## Summary

Transform the existing functional Todo application frontend into a modern, polished SaaS-quality product experience. This involves:

1. Installing and configuring shadcn/ui component library
2. Creating a compelling landing page with hero, benefits, and CTAs
3. Redesigning auth pages (/signin, /signup) with clean card layouts
4. Redesigning the tasks dashboard with modern card-based UI
5. Implementing consistent design tokens, loading states, and error handling

**Technical Approach**: Overlay modern UI components on existing functional code. The backend API remains unchanged; only frontend presentation layer is modified.

---

## Technical Context

**Language/Version**: TypeScript 5.7 / React 19 / Next.js 16 (App Router)
**Primary Dependencies**:
- shadcn/ui (component library based on Radix primitives)
- Tailwind CSS 4.1 (utility-first styling)
- Lucide React (icon library)
- class-variance-authority, clsx, tailwind-merge (shadcn utilities)

**Storage**: N/A (frontend only; backend uses SQLite via existing API)
**Testing**: Manual visual testing + user flow verification
**Target Platform**: Modern browsers (Chrome, Firefox, Safari, Edge)
**Project Type**: Web application (frontend modification only)
**Performance Goals**:
- Page load < 3 seconds
- Interaction feedback < 100ms
- Smooth 60fps animations

**Constraints**:
- No backend API changes
- Must preserve existing auth flow (JWT in localStorage)
- Desktop-first, mobile-responsive
- Light theme only (no dark mode)

**Scale/Scope**: 4 pages (landing, signin, signup, tasks), ~15 components

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

The project constitution is using placeholder template values. Based on general best practices:

| Gate | Status | Notes |
|------|--------|-------|
| Library-First | PASS | Using established libraries (shadcn/ui, Tailwind) |
| Test-First | N/A | UI changes - visual verification via user testing |
| Simplicity | PASS | Minimal changes to existing structure; overlay approach |
| No New Abstractions | PASS | Using standard React/Next.js patterns |

**Violations**: None requiring justification.

---

## Project Structure

### Documentation (this feature)

```text
specs/004-modern-ui-ux/
├── spec.md              # Feature specification
├── plan.md              # This file
├── research.md          # Phase 0 - shadcn/ui setup research
├── data-model.md        # Phase 1 - Component hierarchy
├── quickstart.md        # Phase 1 - Developer setup guide
├── contracts/           # Phase 1 - Component props/interfaces
│   └── components.md    # UI component contracts
├── checklists/          # Quality validation
│   └── requirements.md  # Spec quality checklist
└── tasks.md             # Phase 2 output (from /sp.tasks)
```

### Source Code (repository root)

```text
frontend/
├── app/
│   ├── layout.tsx           # Root layout (update with design tokens)
│   ├── page.tsx             # Landing page (REWRITE)
│   ├── signin/
│   │   └── page.tsx         # NEW: Sign in page
│   ├── signup/
│   │   └── page.tsx         # NEW: Sign up page
│   ├── tasks/
│   │   └── page.tsx         # Task dashboard (REDESIGN)
│   ├── not-found.tsx        # NEW: 404 page
│   └── globals.css          # Global styles (update)
├── components/
│   ├── ui/                  # NEW: shadcn/ui components
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   ├── input.tsx
│   │   ├── label.tsx
│   │   ├── checkbox.tsx
│   │   └── ...
│   ├── landing/             # NEW: Landing page components
│   │   ├── Hero.tsx
│   │   ├── Features.tsx
│   │   └── CTAButtons.tsx
│   ├── auth/                # NEW: Auth components
│   │   ├── AuthCard.tsx
│   │   ├── SignInForm.tsx
│   │   └── SignUpForm.tsx
│   ├── tasks/               # REORGANIZE: Task components
│   │   ├── TaskCard.tsx     # NEW: Modern task card
│   │   ├── TaskList.tsx     # UPDATE: Use new cards
│   │   ├── TaskForm.tsx     # UPDATE: Modal/inline form
│   │   ├── EmptyState.tsx   # NEW: Empty tasks state
│   │   └── Header.tsx       # NEW: Dashboard header
│   ├── shared/              # NEW: Shared components
│   │   ├── LoadingSpinner.tsx
│   │   └── ErrorMessage.tsx
│   ├── ErrorState.tsx       # KEEP: Update styling
│   └── LoadingState.tsx     # KEEP: Update styling
├── lib/
│   ├── utils.ts             # NEW: shadcn utility (cn function)
│   ├── auth.ts              # KEEP: Existing auth logic
│   ├── api-client.ts        # KEEP: Existing API client
│   └── types.ts             # KEEP: Existing types
├── components.json          # NEW: shadcn configuration
├── tailwind.config.ts       # UPDATE: shadcn theme config
└── package.json             # UPDATE: Add shadcn dependencies
```

**Structure Decision**: Web application with frontend-only modifications. Existing backend/ folder unchanged. New components organized by feature domain (landing, auth, tasks, shared).

---

## Execution Phases

### Phase 1: Design Foundation (Setup)

**Goal**: Establish the design system and install dependencies

**Tasks**:
1. Install shadcn/ui and configure with Next.js 16
2. Add required dependencies (lucide-react, clsx, tailwind-merge, class-variance-authority)
3. Configure Tailwind with shadcn theme (colors, radius, fonts)
4. Create `lib/utils.ts` with `cn()` helper function
5. Install base shadcn components: button, card, input, label, checkbox
6. Update `globals.css` with CSS variables for design tokens
7. Define color palette (neutral grays, primary accent)

**Output**: Working shadcn/ui installation with design tokens configured

---

### Phase 2: Landing Page

**Goal**: Create compelling first impression (FR-001 to FR-004)

**Tasks**:
1. Create `components/landing/Hero.tsx` - headline, description, visual
2. Create `components/landing/Features.tsx` - 3 benefit cards with icons
3. Create `components/landing/CTAButtons.tsx` - "Get Started" and "Sign In"
4. Rewrite `app/page.tsx` to compose landing components
5. Ensure responsive layout (desktop-first, mobile-friendly)
6. Add subtle animations/transitions

**Components**:
- Hero: Large headline, subtext, optional illustration
- Features: 3-column grid with icon, title, description per feature
- CTAButtons: Primary (Get Started → /signup), Secondary (Sign In → /signin)

**Output**: Professional landing page at `/`

---

### Phase 3: Authentication Pages

**Goal**: Clean, trustworthy auth experience (FR-005 to FR-010)

**Tasks**:
1. Create `components/auth/AuthCard.tsx` - centered card wrapper
2. Create `components/auth/SignInForm.tsx` - email/password with validation
3. Create `components/auth/SignUpForm.tsx` - email/password with validation
4. Create `app/signin/page.tsx` - sign in route (move from /auth/login)
5. Create `app/signup/page.tsx` - sign up route (move from /auth/signup)
6. Add loading states during form submission
7. Add human-readable error messages
8. Add links between signin/signup pages
9. Ensure redirect to /tasks on success

**Components**:
- AuthCard: Centered container with card styling, logo, title
- SignInForm: Email input, password input, submit button, signup link
- SignUpForm: Email input, password input, submit button, signin link

**Output**: Professional auth pages at `/signin` and `/signup`

---

### Phase 4: Task Dashboard

**Goal**: Focused, pleasant task management (FR-011 to FR-019)

**Tasks**:
1. Create `components/tasks/Header.tsx` - app name, logout button
2. Create `components/tasks/TaskCard.tsx` - modern card with checkbox, title, actions
3. Create `components/tasks/EmptyState.tsx` - friendly empty message
4. Update `components/tasks/TaskForm.tsx` - clean modal or inline form
5. Update `components/tasks/TaskList.tsx` - use new TaskCard components
6. Update `app/tasks/page.tsx` - compose new layout
7. Add loading skeletons while fetching tasks
8. Add visual feedback for task completion (strikethrough, dimming)
9. Add edit/delete confirmations or undo capability

**Components**:
- Header: Logo/app name left, logout button right
- TaskCard: Checkbox, title, description preview, edit/delete buttons
- EmptyState: Illustration/icon, "No tasks yet" message, create CTA
- TaskForm: Title input, description textarea (optional), submit

**Output**: Professional task dashboard at `/tasks`

---

### Phase 5: UX Polish

**Goal**: Consistent, delightful experience (FR-020 to FR-023)

**Tasks**:
1. Create `app/not-found.tsx` - friendly 404 page
2. Update `components/shared/LoadingSpinner.tsx` - consistent spinner
3. Update `components/shared/ErrorMessage.tsx` - human-readable errors
4. Add focus rings and hover states to all interactive elements
5. Add smooth transitions between pages/states
6. Verify typography and color consistency across all pages
7. Test and fix edge cases (long titles, rapid clicks, session expiry)
8. Mobile responsiveness pass on all pages

**Output**: Polished, consistent UX across entire application

---

## Component Contracts Summary

### Landing Components

| Component | Props | Description |
|-----------|-------|-------------|
| Hero | headline: string, description: string | Main hero section |
| Features | features: Feature[] | 3-column benefit grid |
| CTAButtons | - | Get Started + Sign In buttons |

### Auth Components

| Component | Props | Description |
|-----------|-------|-------------|
| AuthCard | title: string, children: ReactNode | Centered card wrapper |
| SignInForm | onSuccess: () => void | Email/password signin form |
| SignUpForm | onSuccess: () => void | Email/password signup form |

### Task Components

| Component | Props | Description |
|-----------|-------|-------------|
| Header | onLogout: () => void | Dashboard header with logout |
| TaskCard | task: Task, onToggle, onEdit, onDelete | Single task card |
| TaskList | tasks: Task[], loading, onToggle, onEdit, onDelete | List of task cards |
| TaskForm | onSubmit: (task) => void, initialTask?: Task | Create/edit form |
| EmptyState | onCreate: () => void | Empty tasks message |

---

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| shadcn/ui incompatible with Next.js 16 | Research latest installation docs; fallback to manual Radix setup |
| Existing auth flow breaks with route changes | Update auth redirect URLs; test all auth paths |
| Visual regressions | Manual testing checklist; screenshot comparison |
| Performance degradation | Lazy load non-critical components; optimize images |

---

## Success Verification

After implementation, verify against spec success criteria:

- [ ] SC-001: Landing page clearly communicates app purpose (5-second test)
- [ ] SC-002: Signup to first task < 2 minutes
- [ ] SC-003: Signin to tasks < 30 seconds
- [ ] SC-004: Task creation intuitive (first-attempt success)
- [ ] SC-005: Visual consistency across all pages
- [ ] SC-006: Interaction feedback < 100ms
- [ ] SC-007: Page load < 3 seconds
- [ ] SC-008: No technical jargon in error messages
