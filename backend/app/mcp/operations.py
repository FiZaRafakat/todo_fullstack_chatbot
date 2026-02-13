"""Database operations for MCP tools.

This module provides database CRUD operations for task management.
All operations include user ownership verification for security.

Following Constitution Principle III (Tool-Driven Behavior):
These operations are the execution layer for MCP tools.
"""

from datetime import datetime
from typing import Optional, Literal

from sqlalchemy import select
from sqlmodel import Session

from app.models.task import Task
from app.mcp.errors import TaskNotFoundError, OwnershipError


def get_task_with_ownership(
    db: Session,
    user_id: str,
    task_id: int,
) -> Task:
    """Get a task by ID, verifying user ownership.

    Args:
        db: Database session
        user_id: Authenticated user's ID
        task_id: Task ID to retrieve

    Returns:
        Task: The task if found and owned by user

    Raises:
        TaskNotFoundError: If task doesn't exist
        OwnershipError: If task belongs to another user
    """
    result = db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise TaskNotFoundError(task_id)

    if task.user_id != user_id:
        # Don't reveal task exists - security measure
        raise OwnershipError()

    return task


def create_task(
    db: Session,
    user_id: str,
    title: str,
    description: Optional[str] = None,
) -> Task:
    """Create a new task for the authenticated user.

    Args:
        db: Database session
        user_id: Authenticated user's ID (from context, never from params)
        title: Task title
        description: Optional task description

    Returns:
        Task: The created task with all fields populated
    """
    task = Task(
        user_id=user_id,
        title=title,
        description=description,
        completed=False,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


def list_tasks_for_user(
    db: Session,
    user_id: str,
    status: Literal["all", "pending", "completed"] = "all",
) -> list[Task]:
    """List tasks for the authenticated user with optional status filter.

    Args:
        db: Database session
        user_id: Authenticated user's ID
        status: Filter by status (all, pending, completed)

    Returns:
        list[Task]: List of tasks matching criteria

    Security:
        - Always filters by user_id (user isolation)
        - Users can only see their own tasks
    """
    query = select(Task).where(Task.user_id == user_id)

    if status == "pending":
        query = query.where(Task.completed == False)
    elif status == "completed":
        query = query.where(Task.completed == True)

    # Order by created_at descending (newest first)
    query = query.order_by(Task.created_at.desc())

    result = db.execute(query)
    return list(result.scalars().all())


def mark_task_complete(
    db: Session,
    user_id: str,
    task_id: int,
) -> Task:
    """Mark a task as completed.

    Args:
        db: Database session
        user_id: Authenticated user's ID
        task_id: Task ID to complete

    Returns:
        Task: The updated task

    Raises:
        TaskNotFoundError: If task doesn't exist
        OwnershipError: If task belongs to another user
    """
    task = get_task_with_ownership(db, user_id, task_id)

    task.completed = True
    task.updated_at = datetime.utcnow()

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


def remove_task(
    db: Session,
    user_id: str,
    task_id: int,
) -> int:
    """Delete a task permanently.

    Args:
        db: Database session
        user_id: Authenticated user's ID
        task_id: Task ID to delete

    Returns:
        int: The deleted task's ID

    Raises:
        TaskNotFoundError: If task doesn't exist
        OwnershipError: If task belongs to another user
    """
    task = get_task_with_ownership(db, user_id, task_id)

    db.delete(task)
    db.commit()

    return task_id


def modify_task(
    db: Session,
    user_id: str,
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
) -> Task:
    """Update task title and/or description.

    Args:
        db: Database session
        user_id: Authenticated user's ID
        task_id: Task ID to update
        title: New title (optional)
        description: New description (optional)

    Returns:
        Task: The updated task

    Raises:
        TaskNotFoundError: If task doesn't exist
        OwnershipError: If task belongs to another user

    Note:
        Caller should validate that at least one field is provided.
    """
    task = get_task_with_ownership(db, user_id, task_id)

    if title is not None:
        task.title = title
    if description is not None:
        task.description = description

    task.updated_at = datetime.utcnow()

    db.add(task)
    db.commit()
    db.refresh(task)

    return task
