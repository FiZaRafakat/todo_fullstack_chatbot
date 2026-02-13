"""Conversation SQLModel definition."""
from datetime import datetime
from typing import TYPE_CHECKING, Optional
from uuid import uuid4

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.message import Message


class Conversation(SQLModel, table=True):
    """Chat conversation session.

    Represents a chat session between a user and the AI agent.
    Each conversation contains an ordered list of messages and
    belongs to a single authenticated user.

    Attributes:
        id: Unique conversation identifier (UUID)
        user_id: Owner of the conversation (from auth context, immutable)
        title: Optional conversation title (auto-generated from first message)
        created_at: Timestamp when conversation started
        updated_at: Timestamp of last message
    """

    __tablename__ = "conversations"

    id: str = Field(
        default_factory=lambda: str(uuid4()),
        primary_key=True,
        description="Unique conversation identifier (UUID)"
    )
    user_id: str = Field(
        index=True,
        nullable=False,
        description="Owner of the conversation (from auth context)"
    )
    title: Optional[str] = Field(
        default=None,
        max_length=200,
        description="Optional conversation title"
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Timestamp when conversation started"
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Timestamp of last message"
    )

    # Relationship to messages
    messages: list["Message"] = Relationship(back_populates="conversation")

    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "user_id": "user_123",
                "title": "Task management",
                "created_at": "2026-02-09T10:30:00Z",
                "updated_at": "2026-02-09T10:35:00Z",
            }
        }
