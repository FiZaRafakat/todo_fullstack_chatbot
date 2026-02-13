# Component Contracts: Modern UI/UX

**Feature**: 004-modern-ui-ux
**Date**: 2026-02-08

---

## Landing Page Components

### Hero

```typescript
interface HeroProps {
  // No props - content is static
}

// Usage
<Hero />

// Output
// - Large headline: "Organize your tasks, simplify your life"
// - Subtext: Brief value proposition
// - Optional: Background illustration or gradient
```

### Features

```typescript
interface Feature {
  icon: React.ComponentType<{ className?: string }>;
  title: string;
  description: string;
}

interface FeaturesProps {
  // No props - features are predefined
}

// Predefined features:
// 1. Simple - "Clean, focused interface"
// 2. Fast - "Instant sync, no delays"
// 3. Secure - "Your data, protected"

// Usage
<Features />

// Output
// - 3-column responsive grid
// - Each: icon + title + description
```

### CTAButtons

```typescript
interface CTAButtonsProps {
  // No props - links are static
}

// Usage
<CTAButtons />

// Output
// - Primary button: "Get Started" → /signup
// - Secondary button: "Sign In" → /signin
```

---

## Authentication Components

### AuthCard

```typescript
interface AuthCardProps {
  title: string;           // "Sign In" or "Create Account"
  children: React.ReactNode;
}

// Usage
<AuthCard title="Sign In">
  <SignInForm onSuccess={handleSuccess} />
</AuthCard>

// Output
// - Centered on page
// - Card with subtle shadow
// - Title at top
// - Children (form) in body
```

### SignInForm

```typescript
interface SignInFormProps {
  onSuccess: () => void;   // Called after successful login
}

// Usage
<SignInForm onSuccess={() => router.push('/tasks')} />

// Behavior
// - Email input with validation
// - Password input
// - Submit button with loading state
// - Error display area
// - Link to signup page
// - Calls authClient.login() on submit
```

### SignUpForm

```typescript
interface SignUpFormProps {
  onSuccess: () => void;   // Called after successful registration
}

// Usage
<SignUpForm onSuccess={() => router.push('/tasks')} />

// Behavior
// - Email input with validation
// - Password input with min length
// - Submit button with loading state
// - Error display area
// - Link to signin page
// - Calls authClient.register() on submit
```

---

## Task Dashboard Components

### Header

```typescript
interface HeaderProps {
  onLogout: () => void;    // Called when logout clicked
}

// Usage
<Header onLogout={handleLogout} />

// Output
// - App name/logo on left
// - Logout button on right
// - Subtle bottom border or shadow
```

### TaskCard

```typescript
interface TaskCardProps {
  task: Task;
  onToggle: (id: string, completed: boolean) => void;
  onEdit: (task: Task) => void;
  onDelete: (id: string) => void;
}

// Usage
<TaskCard
  task={task}
  onToggle={handleToggle}
  onEdit={handleEdit}
  onDelete={handleDelete}
/>

// Output
// - Card with subtle shadow
// - Left: Checkbox for completion
// - Center: Title (strikethrough if completed) + description preview
// - Right: Edit and Delete icon buttons
// - Visual dimming when completed
```

### TaskList

```typescript
interface TaskListProps {
  tasks: Task[];
  loading: boolean;
  onToggle: (id: string, completed: boolean) => void;
  onEdit: (task: Task) => void;
  onDelete: (id: string) => void;
}

// Usage
<TaskList
  tasks={tasks}
  loading={loading}
  onToggle={handleToggle}
  onEdit={handleEdit}
  onDelete={handleDelete}
/>

// Output
// - If loading: Skeleton cards
// - If empty: EmptyState component
// - If tasks: List of TaskCard components
// - Vertical stack with gap
```

### TaskForm

```typescript
interface TaskFormProps {
  onSubmit: (task: TaskCreate) => void;
  initialTask?: Task;      // For edit mode
  onCancel?: () => void;   // For edit mode
}

// Usage (create)
<TaskForm onSubmit={handleCreate} />

// Usage (edit)
<TaskForm
  initialTask={editingTask}
  onSubmit={handleUpdate}
  onCancel={() => setEditingTask(null)}
/>

// Output
// - Title input (required)
// - Description textarea (optional)
// - Submit button with loading state
// - Cancel button (edit mode only)
```

### EmptyState

```typescript
interface EmptyStateProps {
  onCreate: () => void;    // Called when "Create Task" clicked
}

// Usage
<EmptyState onCreate={handleStartCreate} />

// Output
// - Centered content
// - Icon or illustration
// - "No tasks yet" message
// - "Create your first task" button
```

---

## Shared Components

### LoadingSpinner

```typescript
interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';  // Default: 'md'
  className?: string;
}

// Usage
<LoadingSpinner size="sm" />

// Output
// - Animated spinner (Loader2 from lucide)
// - Size variants for different contexts
```

### ErrorMessage

```typescript
interface ErrorMessageProps {
  message: string;
  onDismiss?: () => void;  // Optional dismiss handler
}

// Usage
<ErrorMessage message="Invalid email or password" />

// Output
// - Red/destructive colored text
// - Human-readable message (no codes)
// - Optional dismiss button
```

---

## Button Variants (from shadcn)

```typescript
type ButtonVariant =
  | 'default'      // Primary action (blue)
  | 'secondary'    // Secondary action (gray)
  | 'outline'      // Bordered, transparent
  | 'ghost'        // No background, subtle hover
  | 'destructive'  // Delete/dangerous (red)
  | 'link';        // Text link style

type ButtonSize = 'sm' | 'default' | 'lg' | 'icon';

// Usage
<Button variant="default" size="lg">Get Started</Button>
<Button variant="ghost" size="icon"><Trash2 /></Button>
```

---

## CSS Class Utilities

```typescript
// cn() utility for conditional classes
import { cn } from '@/lib/utils';

// Usage
<div className={cn(
  "base-classes",
  condition && "conditional-classes",
  variant === 'active' && "active-classes"
)} />
```

---

## Event Handler Signatures

```typescript
// Auth handlers
type AuthSuccessHandler = () => void;

// Task handlers
type TaskToggleHandler = (id: string, completed: boolean) => void;
type TaskEditHandler = (task: Task) => void;
type TaskDeleteHandler = (id: string) => void;
type TaskSubmitHandler = (task: TaskCreate | TaskUpdate) => void;

// Navigation handlers
type LogoutHandler = () => void;
type CreateHandler = () => void;
type CancelHandler = () => void;
```
