# Component Data Model: Modern UI/UX

**Feature**: 004-modern-ui-ux
**Date**: 2026-02-08

---

## Component Hierarchy

```
App (layout.tsx)
├── LandingPage (/)
│   ├── Hero
│   ├── Features
│   │   └── FeatureCard (x3)
│   └── CTAButtons
│
├── SignInPage (/signin)
│   └── AuthCard
│       └── SignInForm
│           ├── Input (email)
│           ├── Input (password)
│           ├── Button (submit)
│           └── Link (to signup)
│
├── SignUpPage (/signup)
│   └── AuthCard
│       └── SignUpForm
│           ├── Input (email)
│           ├── Input (password)
│           ├── Button (submit)
│           └── Link (to signin)
│
├── TasksPage (/tasks) [Protected]
│   ├── Header
│   │   ├── Logo/AppName
│   │   └── Button (logout)
│   ├── TaskForm (create)
│   │   ├── Input (title)
│   │   ├── Textarea (description)
│   │   └── Button (submit)
│   ├── TaskList
│   │   └── TaskCard (xN)
│   │       ├── Checkbox
│   │       ├── Title
│   │       ├── Description (preview)
│   │       ├── Button (edit)
│   │       └── Button (delete)
│   └── EmptyState (when no tasks)
│
└── NotFoundPage (/*)
    └── ErrorMessage
```

---

## Shared UI Primitives (shadcn/ui)

| Component | Source | Usage |
|-----------|--------|-------|
| Button | `@/components/ui/button` | All clickable actions |
| Card | `@/components/ui/card` | Auth cards, task cards, feature cards |
| Input | `@/components/ui/input` | Form text inputs |
| Label | `@/components/ui/label` | Form labels |
| Checkbox | `@/components/ui/checkbox` | Task completion toggle |

---

## State Management

### Global State

| State | Location | Purpose |
|-------|----------|---------|
| Auth Token | localStorage | JWT for API calls |
| Current User | Derived from token | User identity |

### Page-Level State

| Page | State | Type |
|------|-------|------|
| SignIn/SignUp | form values, loading, error | Component state |
| Tasks | tasks[], loading, error | Component state |
| Tasks | editingTask | Component state |

### Component-Level State

| Component | State | Type |
|-----------|-------|------|
| TaskForm | title, description, loading | useState |
| TaskCard | isDeleting, isEditing | useState |

---

## Data Flow

### Authentication Flow

```
User Input → SignInForm → authClient.login() → API /api/login
                                              ↓
                                         JWT token
                                              ↓
                                    localStorage.setItem()
                                              ↓
                                    router.push('/tasks')
```

### Task Operations Flow

```
User Action → Component Handler → apiClient.tasks.*() → API /api/tasks
                                                      ↓
                                                 JSON Response
                                                      ↓
                                              Update local state
                                                      ↓
                                              Re-render UI
```

---

## Entity Relationships

### Task (existing, from backend)

```typescript
interface Task {
  id: string;           // Unique identifier
  user_id: string;      // Owner (from JWT)
  title: string;        // Required, max ~200 chars
  description: string | null;  // Optional
  completed: boolean;   // Toggle state
  created_at: string;   // ISO timestamp
  updated_at: string;   // ISO timestamp
}
```

### Feature (new, for landing page)

```typescript
interface Feature {
  icon: LucideIcon;     // Icon component
  title: string;        // Benefit title
  description: string;  // Benefit description
}
```

### FormState (pattern for auth forms)

```typescript
interface AuthFormState {
  email: string;
  password: string;
  loading: boolean;
  error: string | null;
}
```

---

## Component Dependencies

```
                    ┌─────────────────┐
                    │   shadcn/ui     │
                    │  (primitives)   │
                    └────────┬────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
    ┌────▼────┐        ┌─────▼─────┐       ┌─────▼─────┐
    │ landing │        │   auth    │       │   tasks   │
    │ comps   │        │  comps    │       │  comps    │
    └────┬────┘        └─────┬─────┘       └─────┬─────┘
         │                   │                   │
         └───────────────────┼───────────────────┘
                             │
                    ┌────────▼────────┐
                    │   lib/utils     │
                    │  lib/api-client │
                    │    lib/auth     │
                    └─────────────────┘
```

---

## Validation Rules

### Email Validation
- Required
- Must match email format (contains @ and domain)
- Human-readable error: "Please enter a valid email address"

### Password Validation
- Required
- Minimum 6 characters (simple for hackathon)
- Human-readable error: "Password must be at least 6 characters"

### Task Title Validation
- Required
- Non-empty after trimming
- Human-readable error: "Task title is required"

### Task Description Validation
- Optional
- No constraints
