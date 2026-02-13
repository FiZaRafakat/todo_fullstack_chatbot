"""Chat API request and response schemas.

These schemas define the API contract for the chat endpoint
as specified in contracts/chat.yaml.
"""
from typing import Any, Optional

from pydantic import BaseModel, Field


class ToolCallSchema(BaseModel):
    """Tool call in API response (for observability).

    Attributes:
        id: Unique identifier for this tool call
        name: Name of the MCP tool invoked
        arguments: Arguments passed to the tool
    """
    id: str = Field(..., description="Unique identifier for this tool call")
    name: str = Field(..., description="Name of the MCP tool invoked")
    arguments: dict[str, Any] = Field(
        default_factory=dict,
        description="Arguments passed to the tool"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "id": "call_001",
                "name": "add_task",
                "arguments": {"title": "Buy groceries"}
            }
        }


class ChatRequest(BaseModel):
    """Request body for POST /api/{user_id}/chat.

    Attributes:
        message: User's natural language input
        conversation_id: Optional ID to continue existing conversation
    """
    message: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="User's natural language input"
    )
    conversation_id: Optional[str] = Field(
        default=None,
        description="Optional conversation ID to continue existing conversation"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Add a task to buy groceries",
                "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }


class ChatResponse(BaseModel):
    """Response body from POST /api/{user_id}/chat.

    Attributes:
        message: Agent's response text
        tool_calls: Tools that were invoked (for observability)
        conversation_id: Conversation identifier for session continuity
    """
    message: str = Field(..., description="Agent's response text")
    tool_calls: list[ToolCallSchema] = Field(
        default_factory=list,
        description="Tools that were invoked (for observability)"
    )
    conversation_id: str = Field(
        ...,
        description="Conversation identifier for session continuity"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "message": "I've added 'Buy groceries' to your task list.",
                "tool_calls": [
                    {
                        "id": "call_001",
                        "name": "add_task",
                        "arguments": {"title": "Buy groceries"}
                    }
                ],
                "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }


class ChatErrorResponse(BaseModel):
    """Error response from chat endpoint.

    Attributes:
        error: Human-readable error message
        code: Machine-readable error code
    """
    error: str = Field(..., description="Human-readable error message")
    code: str = Field(
        default="AGENT_ERROR",
        description="Machine-readable error code"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Failed to process request. Please try again.",
                "code": "AGENT_ERROR"
            }
        }
