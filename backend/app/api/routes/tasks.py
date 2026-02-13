"""Task CRUD API endpoints."""
import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlmodel import Session

from app.api.deps import get_current_user_id, get_db
from app.models.task import Task
from app.schemas.task import (
    TaskCreate,
    TaskListResponse,
    TaskResponse,
    TaskUpdate,
    ReorderRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
)
def create_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
) -> Task:
    result = db.execute(
        select(Task.display_order)
        .where(Task.user_id == user_id)
        .order_by(Task.display_order.desc())
        .limit(1)
    )
    max_order = result.scalar_one_or_none() or 0

    task = Task(
        user_id=user_id,
        title=task_data.title,
        description=task_data.description,
        completed=False,
        priority=task_data.priority or "medium",
        due_date=task_data.due_date,
        category_id=task_data.category_id,
        display_order=max_order + 1,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


@router.get(
    "/tasks",
    response_model=TaskListResponse,
    summary="List all tasks",
)
def list_tasks(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
    completed: Optional[bool] = Query(default=None),
    priority: Optional[str] = Query(default=None),
    category_id: Optional[int] = Query(default=None),
    sort_by: Optional[str] = Query(default="display_order"),
    order: Optional[str] = Query(default="asc"),
) -> TaskListResponse:
    query = select(Task).where(Task.user_id == user_id)

    if completed is not None:
        query = query.where(Task.completed == completed)

    if priority is not None:
        if priority not in ("low", "medium", "high"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid priority. Must be low, medium, or high",
            )
        query = query.where(Task.priority == priority)

    if category_id is not None:
        query = query.where(Task.category_id == category_id)

    valid_sort_fields = ["created_at", "updated_at", "title", "display_order", "due_date", "priority"]
    if sort_by not in valid_sort_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid sort_by field. Must be one of: {', '.join(valid_sort_fields)}",
        )

    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid order. Must be 'asc' or 'desc'",
        )

    sort_column = getattr(Task, sort_by)
    if order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    result = db.execute(query)
    tasks = result.scalars().all()

    return TaskListResponse(tasks=tasks, total=len(tasks))


# NOTE: /tasks/reorder MUST be before /tasks/{task_id} to avoid path conflicts
@router.patch(
    "/tasks/reorder",
    response_model=TaskListResponse,
    summary="Reorder tasks",
)
def reorder_tasks(
    data: ReorderRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
) -> TaskListResponse:
    for idx, task_id in enumerate(data.task_ids):
        result = db.execute(select(Task).where(Task.id == task_id))
        task = result.scalar_one_or_none()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task with id {task_id} not found",
            )

        if task.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to reorder this task",
            )

        task.display_order = idx
        task.updated_at = datetime.utcnow()
        db.add(task)

    db.commit()

    result = db.execute(
        select(Task)
        .where(Task.user_id == user_id)
        .order_by(Task.display_order.asc())
    )
    tasks = result.scalars().all()

    return TaskListResponse(tasks=tasks, total=len(tasks))


@router.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    summary="Get a specific task",
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
) -> Task:
    result = db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )

    if task.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this task",
        )

    return task


@router.patch(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    summary="Update a task",
)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
) -> Task:
    result = db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )

    if task.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update this task",
        )

    update_data = task_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    task.updated_at = datetime.utcnow()

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


@router.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
) -> None:
    result = db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )

    if task.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this task",
        )

    db.delete(task)
    db.commit()
