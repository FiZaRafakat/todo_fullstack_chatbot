---
name: fastapi-expert-endpoint
description: Creates or updates FastAPI endpoints with proper structure, user isolation, JWT protection and SQLModel usage. Used only by the fastapi-expert agent.
---

# FastAPI Expert Endpoint

## Instructions
Create or modify FastAPI endpoints following these strict rules:

1. **Location & structure**
   - Put routes in `/backend/routes/` folder (preferably in separate router files)
   - Use APIRouter with appropriate prefix
   - Include router in `main.py` if new router is created

2. **Authentication & security (mandatory)**
   - Protect every endpoint with JWT verification
   - Use dependency: `current_user = Depends(get_current_user)`
   - Always filter by `user_id` from JWT (never trust path or body)
   - Return 401 if no token, 403 if user mismatch

3. **Request & response models**
   - Use Pydantic models for request body (CreateTask, UpdateTask, etc.)
   - Use SQLModel or Pydantic for response (usually the Task model)
   - Specify `response_model` in route decorator

4. **HTTP methods & naming**
   - GET    → list / retrieve
   - POST   → create
   - GET    → /{id} for single item
   - PUT    → full update
   - PATCH  → partial update
   - DELETE → delete

5. **Database operations**
   - Use SQLModel session (from dependency)
   - Always include `WHERE user_id = current_user.id`
   - Use `.first()` or `.all()` appropriately
   - Raise HTTPException(404, "Task not found") when appropriate

6. **Error handling**
   - Use HTTPException for all errors (400, 401, 403, 404, 409, etc.)
   - Return meaningful detail messages

## Best Practices
- Keep functions async when using async database session
- Add clear docstrings (operation summary)
- Use status_code=... for non-200 responses
- Prefer dependency injection for db and user
- Never return sensitive data (passwords, full user objects)
- Use tags=["tasks"] or similar for Swagger grouping
- Add query parameters for filtering/sorting/pagination when needed

## Example Structure

```python
# backend/routes/tasks.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List

from ..dependencies import get_current_user, get_session
from ..models import Task, TaskCreate, TaskRead, TaskUpdate
from ..schemas.user import UserRead

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_in: TaskCreate,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Create a new task for the current user."""
    db_task = Task.from_orm(task_in)
    db_task.user_id = current_user.id
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task

@router.patch("/{task_id}/complete", response_model=TaskRead)
async def toggle_task_complete(
    task_id: int,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Toggle the completion status of a task."""
    statement = select(Task).where(Task.id == task_id, Task.user_id == current_user.id)
    result = session.exec(statement)
    task = result.first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found or not owned by user")
    
    task.completed = not task.completed
    session.add(task)
    session.commit()
    session.refresh(task)
    return task