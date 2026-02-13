"""Pydantic schemas for Category API requests and responses."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class CategoryCreate(BaseModel):
    """Schema for creating a new category."""

    name: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Category name",
    )
    color: Optional[str] = Field(
        default="#3b82f6",
        max_length=7,
        description="Category color hex code",
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Name cannot be empty or whitespace")
        return v.strip()


class CategoryResponse(BaseModel):
    """Schema for category response."""

    id: int
    user_id: str
    name: str
    color: str
    is_default: bool
    created_at: datetime

    class Config:
        from_attributes = True


class CategoryListResponse(BaseModel):
    """Schema for category list response."""

    categories: list[CategoryResponse]
    total: int
