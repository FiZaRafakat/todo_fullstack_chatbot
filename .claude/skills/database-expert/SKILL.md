---
name: database-expert-model
description: Creates or updates SQLModel database models, fields, relationships, indexes and query patterns with proper timestamps, user isolation and Neon Postgres compatibility. Used only by the database-expert agent.
---

# Database Expert Model

## Instructions
Create or modify database models and related operations following these strict rules:

1. **Model structure**
   - Use SQLModel for all models (inherits from SQLModel)
   - Include automatic timestamps:
     - created_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"server_default": func.now()})
     - updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"server_default": func.now(), "onupdate": func.now()})
   - Add user_id foreign key for owned entities:
     - user_id: str = Field(foreign_key="users.id", index=True)

2. **Field rules**
   - Use appropriate types: str, int, bool, datetime, Optional[...]
   - Add constraints: nullable=False where required, max_length for strings
   - Use sa_column_kwargs for server-side defaults (e.g. server_default=func.uuid4() for IDs if needed)
   - Prefer indexes on frequent filter columns (user_id, completed, due_date)

3. **Relationships**
   - Use relationship() for backrefs if needed (e.g. tasks back to user)
   - Cascade deletes carefully — usually set ondelete="CASCADE" for owned items

4. **Query patterns**
   - Always filter by current_user.id
   - Use select(Model).where(Model.user_id == current_user.id)
   - Prefer .exec(session) for execution
   - Handle .first() with 404 if not found

5. **Migrations & changes**
   - Suggest Alembic migration steps for schema changes
   - List added/modified/deleted fields
   - Recommend manual steps if Alembic not set up

## Best Practices
- Keep models clean — separate concerns (no business logic here)
- Use docstrings for each model and field
- Add indexes proactively for performance (e.g. Index("ix_tasks_user_completed", "user_id", "completed"))
- Use Enum for fixed choices (e.g. PriorityEnum)
- Ensure nullable fields have good defaults
- Test for common queries (list by user, filter by status)

## Example Structure

**Basic Task Model**

```python
# backend/models/task.py
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import func

class TaskBase(SQLModel):
    title: str = Field(max_length=200, nullable=False)
    description: Optional[str] = Field(max_length=1000, default=None)
    completed: bool = Field(default=False)
    due_date: Optional[datetime] = Field(default=None)

class Task(TaskBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", index=True)
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"server_default": func.now()}
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"server_default": func.now(), "onupdate": func.now()}
    )

    # Optional relationship
    user: Optional["User"] = Relationship(back_populates="tasks")

# In user model
class User(SQLModel, table=True):
    # ...
    tasks: List["Task"] = Relationship(back_populates="user")