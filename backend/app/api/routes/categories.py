"""Category CRUD API endpoints."""
import logging
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlmodel import Session

from app.api.deps import get_current_user_id, get_db
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryListResponse, CategoryResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/categories",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new category",
)
def create_category(
    data: CategoryCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
) -> Category:
    category = Category(
        user_id=user_id,
        name=data.name,
        color=data.color or "#3b82f6",
        is_default=False,
        created_at=datetime.utcnow(),
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.get(
    "/categories",
    response_model=CategoryListResponse,
    summary="List all categories",
)
def list_categories(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
) -> CategoryListResponse:
    result = db.execute(
        select(Category).where(Category.user_id == user_id).order_by(Category.name)
    )
    categories = result.scalars().all()
    return CategoryListResponse(categories=categories, total=len(categories))


@router.delete(
    "/categories/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a category",
)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
) -> None:
    result = db.execute(select(Category).where(Category.id == category_id))
    category = result.scalar_one_or_none()

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with id {category_id} not found",
        )

    if category.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this category",
        )

    db.delete(category)
    db.commit()
