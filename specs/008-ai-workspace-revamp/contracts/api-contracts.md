# API Contracts: Creative AI Workspace UI Revamp

**Feature**: 008-ai-workspace-revamp
**Date**: 2026-02-11

## Modified Endpoints

### POST /api/tasks (Updated)

**Changes**: Accept new fields `priority`, `due_date`, `category_id`.

**Request**:
```json
{
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "priority": "high",
  "due_date": "2026-02-15T14:00:00Z",
  "category_id": 1
}
```

**Response** (201):
```json
{
  "id": 1,
  "user_id": "user@example.com",
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "completed": false,
  "priority": "high",
  "due_date": "2026-02-15T14:00:00Z",
  "category_id": 1,
  "display_order": 0,
  "created_at": "2026-02-11T10:00:00Z",
  "updated_at": "2026-02-11T10:00:00Z"
}
```

---

### GET /api/tasks (Updated)

**Changes**: New query params `priority`, `category_id`. Default sort by `display_order ASC`.

**Query Parameters**:
| Param | Type | Description |
|-------|------|-------------|
| completed | boolean | Filter by completion status |
| priority | string | Filter by priority: "low", "medium", "high" |
| category_id | integer | Filter by category ID |
| sort_by | string | Sort field: "display_order" (default), "created_at", "updated_at", "title", "due_date", "priority" |
| order | string | Sort direction: "asc" (default), "desc" |

**Response** (200):
```json
{
  "tasks": [
    {
      "id": 1,
      "user_id": "user@example.com",
      "title": "Buy groceries",
      "description": "Milk, eggs, bread",
      "completed": false,
      "priority": "high",
      "due_date": "2026-02-15T14:00:00Z",
      "category_id": 1,
      "display_order": 0,
      "created_at": "2026-02-11T10:00:00Z",
      "updated_at": "2026-02-11T10:00:00Z"
    }
  ],
  "total": 1
}
```

---

### PATCH /api/tasks/{task_id} (Updated)

**Changes**: Accept `priority`, `due_date`, `category_id` in update payload.

**Request** (all fields optional):
```json
{
  "title": "Updated title",
  "description": "Updated description",
  "completed": true,
  "priority": "low",
  "due_date": "2026-02-20T10:00:00Z",
  "category_id": 2
}
```

---

## New Endpoints

### PATCH /api/tasks/reorder

Bulk update display order for user's tasks.

**Auth**: Bearer JWT (user_id extracted from token)

**Request**:
```json
{
  "task_ids": [3, 1, 5, 2, 4]
}
```

The array represents the desired order. Task ID at index 0 gets `display_order=0`, index 1 gets `display_order=1`, etc.

**Response** (200):
```json
{
  "message": "Tasks reordered successfully",
  "count": 5
}
```

**Errors**:
- 400: `task_ids` is empty or contains invalid IDs
- 401: Unauthorized
- 403: Task IDs include tasks not owned by user

---

### POST /api/categories

Create a new category.

**Auth**: Bearer JWT

**Request**:
```json
{
  "name": "Health",
  "color": "#ef4444"
}
```

**Response** (201):
```json
{
  "id": 3,
  "user_id": "user@example.com",
  "name": "Health",
  "color": "#ef4444",
  "is_default": false,
  "created_at": "2026-02-11T10:00:00Z"
}
```

**Errors**:
- 400: Category name already exists for user
- 400: Invalid color format
- 401: Unauthorized

---

### GET /api/categories

List user's categories (including defaults).

**Auth**: Bearer JWT

**Response** (200):
```json
{
  "categories": [
    { "id": 1, "name": "Work", "color": "#3b82f6", "is_default": true },
    { "id": 2, "name": "Personal", "color": "#10b981", "is_default": true },
    { "id": 3, "name": "Health", "color": "#ef4444", "is_default": false }
  ],
  "total": 3
}
```

---

### DELETE /api/categories/{category_id}

Delete a user-created category. Default categories cannot be deleted.

**Auth**: Bearer JWT

**Response** (204): No content

**Errors**:
- 400: Cannot delete default category
- 401: Unauthorized
- 403: Category not owned by user
- 404: Category not found

**Side effect**: Tasks with this category_id get `category_id` set to null.

---

### GET /api/{user_id}/conversations

List user's conversations for sidebar.

**Auth**: Bearer JWT (must match user_id)

**Response** (200):
```json
{
  "conversations": [
    {
      "id": "uuid-1",
      "title": "Task management",
      "message_count": 12,
      "last_message_preview": "Here are your tasks for today...",
      "updated_at": "2026-02-11T10:00:00Z",
      "created_at": "2026-02-10T08:00:00Z"
    }
  ],
  "total": 1
}
```

---

### GET /api/{user_id}/chat/{conversation_id}

Load full conversation with messages.

**Auth**: Bearer JWT (must match user_id)

**Response** (200):
```json
{
  "conversation": {
    "id": "uuid-1",
    "user_id": "user@example.com",
    "title": "Task management",
    "created_at": "2026-02-10T08:00:00Z",
    "updated_at": "2026-02-11T10:00:00Z",
    "messages": [
      {
        "id": 1,
        "role": "user",
        "content": "Show me my tasks",
        "created_at": "2026-02-10T08:00:00Z"
      },
      {
        "id": 2,
        "role": "assistant",
        "content": "Here are your tasks...",
        "created_at": "2026-02-10T08:00:01Z"
      }
    ]
  }
}
```

**Errors**:
- 401: Unauthorized
- 403: Conversation not owned by user
- 404: Conversation not found

---

### POST /api/auth/refresh

Refresh access token using refresh token.

**Auth**: Refresh token in HTTP-only cookie

**Request**: No body (refresh token sent via cookie)

**Response** (200):
```json
{
  "token": "new-jwt-access-token",
  "user": { "email": "user@example.com", "id": "1" }
}
```

**Side effects**: Sets new HTTP-only cookies (access_token + rotated refresh_token).

**Errors**:
- 401: Refresh token missing, expired, or invalid

---

### POST /api/auth/forgot-password

Request password reset email.

**Auth**: None (public endpoint)

**Request**:
```json
{
  "email": "user@example.com"
}
```

**Response** (200):
```json
{
  "message": "If an account with that email exists, a reset link has been sent."
}
```

**Notes**: Always returns 200 to prevent email enumeration. Sends email with reset link containing a time-limited token (1 hour).

---

### POST /api/auth/reset-password

Reset password using token from email.

**Auth**: None (public endpoint)

**Request**:
```json
{
  "token": "reset-token-from-email",
  "password": "new-password-123"
}
```

**Response** (200):
```json
{
  "message": "Password reset successfully"
}
```

**Errors**:
- 400: Token expired or invalid
- 400: Password doesn't meet requirements (min 6 chars)

---

### POST /api/auth/verify-email

Verify email address using token from email.

**Auth**: None (public endpoint)

**Request**:
```json
{
  "token": "verify-token-from-email"
}
```

**Response** (200):
```json
{
  "message": "Email verified successfully"
}
```

**Errors**:
- 400: Token expired or invalid

---

## MCP Tool Schema Updates

### add_task (Updated)

New parameters:
```json
{
  "title": { "type": "string", "required": true },
  "description": { "type": "string", "required": false },
  "priority": { "type": "string", "enum": ["low", "medium", "high"], "required": false },
  "due_date": { "type": "string", "format": "ISO 8601 datetime", "required": false },
  "category_id": { "type": "integer", "required": false }
}
```

### update_task (Updated)

New parameters:
```json
{
  "task_id": { "type": "integer", "required": true },
  "title": { "type": "string", "required": false },
  "description": { "type": "string", "required": false },
  "priority": { "type": "string", "enum": ["low", "medium", "high"], "required": false },
  "due_date": { "type": "string", "format": "ISO 8601 datetime", "required": false },
  "category_id": { "type": "integer", "required": false }
}
```

### list_tasks (Updated)

New parameters:
```json
{
  "completed": { "type": "boolean", "required": false },
  "priority": { "type": "string", "enum": ["low", "medium", "high"], "required": false },
  "category_id": { "type": "integer", "required": false }
}
```

### New Tool: generate_subtasks

```json
{
  "name": "generate_subtasks",
  "description": "Break a goal into actionable subtasks with priorities and due dates",
  "parameters": {
    "goal": { "type": "string", "required": true, "description": "The broad goal to break down" },
    "context": { "type": "string", "required": false, "description": "Additional context about the goal" }
  }
}
```

### New Tool: daily_summary

```json
{
  "name": "daily_summary",
  "description": "Generate a summary of today's tasks, overdue items, and focus areas",
  "parameters": {}
}
```
