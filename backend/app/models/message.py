"""Message SQLModel definition."""
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.conversation import Conversation


class Message(SQLModel, table=True):
    """Individual message in a conversation.

    Represents a single message in a conversation. Messages can be from
    the user, assistant, tool results, or system prompts.

    Attributes:
        id: Auto-generated primary key
        conversation_id: Foreign key to parent conversation
        role: Message sender role (user, assistant, tool, system)
        content: Message text content
        tool_calls: JSON string of tool calls if role=assistant with tools
        tool_call_id: Reference to tool call if role=tool (for results)
        created_at: Timestamp when message was created
    """

    __tablename__ = "messages"

    id: Optional[int] = Field(
        default=None,
        primary_key=True,
        description="Auto-generated primary key"
    )
    conversation_id: str = Field(
        foreign_key="conversations.id",
        index=True,
        nullable=False,
        description="Foreign key to parent conversation"
    )
    role: str = Field(
        nullable=False,
        description="Message sender role (user, assistant, tool, system)"
    )
    content: str = Field(
        nullable=False,
        description="Message text content"
    )
    tool_calls: Optional[str] = Field(
        default=None,
        description="JSON array of tool calls (if role=assistant with tools)"
    )
    tool_call_id: Optional[str] = Field(
        default=None,
        description="Reference to tool call (if role=tool for results)"
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Timestamp when message was created"
    )

    # Relationship to conversation
    conversation: Optional["Conversation"] = Relationship(back_populates="messages")

    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "id": 1,
                "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
                "role": "user",
                "content": "Add a task to buy groceries",
                "tool_calls": None,
                "tool_call_id": None,
                "created_at": "2026-02-09T10:30:00Z",
            }
        }
