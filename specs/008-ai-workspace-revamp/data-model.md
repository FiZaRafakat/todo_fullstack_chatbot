# Data Model: Creative AI Workspace UI Revamp

**Feature**: 008-ai-workspace-revamp
**Date**: 2026-02-11

## Entity Changes

### Task (Modified)

Existing fields retained. New fields added for priority, due date, category, and display order.

| Field | Type | Constraints | Default | New? |
|-------|------|-------------|---------|------|
| id | integer | primary key, auto-increment | auto | No |
| user_id | string | indexed, not null | - | No |
| title | string | 1-200 chars, not null | - | No |
| description | string | max 1000 chars, nullable | null | No |
| completed | boolean | indexed | false | No |
| priority | string | enum: "low", "medium", "high" | "medium" | **Yes** |
| due_date | datetime | nullable | null | **Yes** |
| category_id | integer | foreign key -> categories.id, nullable | null | **Yes** |
| display_order | integer | not null | 0 | **Yes** |
| created_at | datetime | not null | utcnow | No |
| updated_at | datetime | not null | utcnow | No |

**Indexes**:
- `user_id` (existing)
- `completed` (existing)
- `user_id, priority` (new composite)
- `user_id, due_date` (new composite)
- `user_id, display_order` (new composite)

**Validation**:
- `priority` must be one of: "low", "medium", "high"
- `due_date` must be a valid datetime or null
- `display_order` must be >= 0

---

### Category (New)

User-scoped task grouping labels.

| Field | Type | Constraints | Default |
|-------|------|-------------|---------|
| id | integer | primary key, auto-increment | auto |
| user_id | string | indexed, not null | - |
| name | string | 1-50 chars, not null | - |
| color | string | hex color string, 7 chars | "#6366f1" |
| is_default | boolean | not null | false |
| created_at | datetime | not null | utcnow |

**Indexes**:
- `user_id` (for listing user's categories)
- `user_id, name` (unique constraint -- no duplicate category names per user)

**Seed data**: On first user interaction, create default categories:
- "Work" (color: "#3b82f6", is_default: true)
- "Personal" (color: "#10b981", is_default: true)

**Relationships**:
- Category has many Tasks (one-to-many via `category_id`)
- Category belongs to User (via `user_id`)

---

### User (Modified)

Add fields for email verification and password reset.

| Field | Type | Constraints | Default | New? |
|-------|------|-------------|---------|------|
| id | integer | primary key, auto-increment | auto | No |
| email | string | unique, indexed, not null | - | No |
| password_hash | string | not null | - | No |
| email_verified | boolean | not null | false | **Yes** |
| email_verify_token | string | nullable, indexed | null | **Yes** |
| email_verify_expires | datetime | nullable | null | **Yes** |
| password_reset_token | string | nullable, indexed | null | **Yes** |
| password_reset_expires | datetime | nullable | null | **Yes** |
| refresh_token_hash | string | nullable | null | **Yes** |
| created_at | datetime | not null | utcnow | No |
| updated_at | datetime | not null | utcnow | No |

---

### Conversation (Unchanged)

Existing model is sufficient for conversation history sidebar.

| Field | Type | Constraints | Default |
|-------|------|-------------|---------|
| id | string(UUID) | primary key | uuid4 |
| user_id | string | indexed, not null | - |
| title | string | nullable | null |
| created_at | datetime | not null | utcnow |
| updated_at | datetime | not null | utcnow |

---

### Message (Unchanged)

Existing model is sufficient.

| Field | Type | Constraints | Default |
|-------|------|-------------|---------|
| id | integer | primary key, auto-increment | auto |
| conversation_id | string(UUID) | foreign key -> conversations.id | - |
| role | string | not null | - |
| content | string | not null | - |
| tool_calls | string(JSON) | nullable | null |
| tool_call_id | string | nullable | null |
| created_at | datetime | not null | utcnow |

---

## State Transitions

### Task Priority
```
States: low, medium, high
Transitions: Any -> Any (user-driven, no restrictions)
```

### Task Completion
```
States: pending (completed=false), done (completed=true)
Transitions: pending -> done, done -> pending (toggle)
```

### Email Verification
```
States: unverified (email_verified=false), verified (email_verified=true)
Transitions: unverified -> verified (one-way via verify link)
```

## Migration Notes

- Adding `priority`, `due_date`, `category_id`, `display_order` to tasks table requires a migration.
- Existing tasks get default values: `priority="medium"`, `due_date=null`, `category_id=null`, `display_order=0`.
- For display_order, existing tasks should be ordered by `created_at` and assigned sequential order values.
- Creating `categories` table is additive (no migration conflict).
- Adding User fields is additive with nullable defaults (no migration conflict for existing users).
