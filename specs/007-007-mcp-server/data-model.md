# Data Model: MCP Server

**Feature**: 007-mcp-server
**Date**: 2026-02-10

## Overview

The MCP Server operates on the existing Task model and introduces MCP-specific types for tool definitions and error handling. No new database tables are required.

---

## Existing Entity: Task

**Source**: `backend/app/models/task.py`

```python
class Task(SQLModel, table=True):
    """Task model representing a user's todo item."""

    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, nullable=False)
    title: str = Field(min_length=1, max_length=200, nullable=False)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
```

**Validation Rules**:
- `title`: 1-200 characters, required
- `description`: max 1000 characters, optional
- `user_id`: immutable after creation, from auth context
- `completed`: defaults to False

---

## New Types: MCP Server

### ToolResult

Represents the result of an MCP tool execution.

```python
from dataclasses import dataclass
from typing import Any, Optional

@dataclass
class MCPToolResult:
    """Result from an MCP tool execution."""

    success: bool
    data: Optional[dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None

    def to_mcp_content(self) -> str:
        """Convert to MCP TextContent response."""
        import json
        return json.dumps({
            "success": self.success,
            "data": self.data,
            "error": self.error,
            "metadata": self.metadata
        })
```

### MCPError Types

Custom error types for MCP-compliant error responses.

```python
from enum import IntEnum

class MCPErrorCode(IntEnum):
    """MCP/JSON-RPC 2.0 error codes."""

    # Standard JSON-RPC errors
    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603

    # Custom application errors
    AUTH_REQUIRED = -32001
    RESOURCE_NOT_FOUND = -32002
    FORBIDDEN = -32003
    VALIDATION_ERROR = -32004
```

### TaskResponse Schemas

Response schemas for tool outputs.

```python
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class TaskResponse(BaseModel):
    """Task data returned by MCP tools."""

    id: int
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TaskListResponse(BaseModel):
    """Response from list_tasks tool."""

    tasks: list[TaskResponse]
    total: int
    filter_applied: Optional[str] = None

class TaskDeleteResponse(BaseModel):
    """Response from delete_task tool."""

    deleted: bool
    task_id: int
    message: str
```

---

## Tool Input Schemas

### AddTaskInput

```python
class AddTaskInput(BaseModel):
    """Input schema for add_task tool."""

    title: str = Field(
        min_length=1,
        max_length=200,
        description="Task title (required)"
    )
    description: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Optional task description"
    )
```

### ListTasksInput

```python
from typing import Literal

class ListTasksInput(BaseModel):
    """Input schema for list_tasks tool."""

    status: Optional[Literal["all", "pending", "completed"]] = Field(
        default="all",
        description="Filter by task status"
    )
```

### TaskIdInput

```python
class TaskIdInput(BaseModel):
    """Input schema for tools requiring task_id."""

    task_id: int = Field(
        gt=0,
        description="ID of the task"
    )
```

### UpdateTaskInput

```python
class UpdateTaskInput(BaseModel):
    """Input schema for update_task tool."""

    task_id: int = Field(
        gt=0,
        description="ID of the task to update"
    )
    title: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=200,
        description="New task title"
    )
    description: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="New task description"
    )

    def has_updates(self) -> bool:
        """Check if any update fields are provided."""
        return self.title is not None or self.description is not None
```

---

## Entity Relationships

```
┌─────────────────────────────────────────────────────────────────┐
│                          User (Auth)                            │
│                          [user_id]                              │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              │ 1:N
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                            Task                                  │
│  id | user_id | title | description | completed | timestamps    │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Access Patterns

### Create Task

```python
async def create_task(
    db: AsyncSession,
    user_id: str,
    title: str,
    description: Optional[str] = None
) -> Task:
    """Create a new task for the authenticated user."""
    task = Task(
        user_id=user_id,
        title=title,
        description=description,
        completed=False,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task
```

### List Tasks (User-Filtered)

```python
async def list_tasks(
    db: AsyncSession,
    user_id: str,
    status: Optional[str] = None
) -> list[Task]:
    """List tasks for the authenticated user."""
    query = select(Task).where(Task.user_id == user_id)

    if status == "pending":
        query = query.where(Task.completed == False)
    elif status == "completed":
        query = query.where(Task.completed == True)

    result = await db.execute(query)
    return result.scalars().all()
```

### Get Task (With Ownership Check)

```python
async def get_task(
    db: AsyncSession,
    user_id: str,
    task_id: int
) -> Task:
    """Get a task by ID, verifying user ownership."""
    task = await db.get(Task, task_id)

    if not task:
        raise TaskNotFoundError(task_id)

    if task.user_id != user_id:
        raise OwnershipError()

    return task
```

### Update Task

```python
async def update_task(
    db: AsyncSession,
    user_id: str,
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    completed: Optional[bool] = None
) -> Task:
    """Update task fields, verifying ownership."""
    task = await get_task(db, user_id, task_id)

    if title is not None:
        task.title = title
    if description is not None:
        task.description = description
    if completed is not None:
        task.completed = completed

    task.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(task)
    return task
```

### Delete Task

```python
async def delete_task(
    db: AsyncSession,
    user_id: str,
    task_id: int
) -> int:
    """Delete a task, verifying ownership. Returns deleted task_id."""
    task = await get_task(db, user_id, task_id)
    await db.delete(task)
    await db.commit()
    return task_id
```

---

## State Transitions

```
                    ┌─────────────┐
                    │   Created   │
                    └──────┬──────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
          ▼                ▼                ▼
    ┌──────────┐    ┌──────────┐    ┌──────────┐
    │  Updated │    │ Completed│    │  Deleted │
    └──────────┘    └──────────┘    └──────────┘
          │                │
          │                ▼
          └───────→ [Final State]
```

**Valid Transitions**:
- Created → Updated (title/description change)
- Created → Completed (mark done)
- Created → Deleted (remove)
- Updated → Completed
- Updated → Deleted
- Completed → Deleted (cleanup)

---

## No New Tables Required

This MCP Server implementation operates entirely on the existing `tasks` table. All MCP-specific types are in-memory Python classes for tool I/O.
