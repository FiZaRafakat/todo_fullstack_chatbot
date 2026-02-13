"""Chat API endpoint for natural language todo management.

This module provides the chat endpoint that connects the frontend
to the Cohere AI agent. It handles authentication, request validation,
and response formatting.
"""
import logging

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.api.deps import get_current_user_id
from app.schemas.chat import ChatRequest, ChatResponse, ChatErrorResponse, ToolCallSchema
from app.agent import run_agent

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/{user_id}/chat",
    response_model=ChatResponse,
    responses={
        400: {"model": ChatErrorResponse, "description": "Invalid request"},
        401: {"model": ChatErrorResponse, "description": "Unauthorized"},
        500: {"model": ChatErrorResponse, "description": "Agent error"},
    },
    summary="Send a chat message",
    description="""
Send a natural language message to the AI agent. The agent interprets
the message, invokes appropriate MCP tools, and returns a response.

The agent can help with:
- Adding tasks: "Add a task to buy groceries"
- Listing tasks: "Show me my tasks"
- Completing tasks: "Mark the groceries task as done"
- Deleting tasks: "Delete task 5"
""",
)
async def send_chat_message(
    user_id: str,
    request_body: ChatRequest,
    request: Request,
    current_user_id: str = Depends(get_current_user_id),
) -> ChatResponse:
    """Process a chat message and return the agent's response.

    Args:
        user_id: User ID from URL path
        request_body: Chat request with message and optional conversation_id
        request: FastAPI request object (for base URL)
        current_user_id: Authenticated user ID from JWT

    Returns:
        ChatResponse with agent's message and tool call metadata

    Raises:
        HTTPException: If user_id doesn't match authenticated user
        HTTPException: If agent processing fails
    """
    # T046: Verify user authorization
    if user_id != current_user_id:
        logger.warning(f"User {current_user_id} attempted to access chat for {user_id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own chat",
        )

    logger.info(f"Chat request from user {user_id}: {request_body.message[:50]}...")

    # Get base URL for MCP tool calls
    base_url = str(request.base_url).rstrip("/")

    # Get auth token from request headers
    auth_header = request.headers.get("Authorization", "")
    auth_token = auth_header.replace("Bearer ", "") if auth_header else ""

    try:
        # Run the agent
        result = await run_agent(
            user_id=user_id,
            message=request_body.message,
            conversation_id=request_body.conversation_id,
            base_url=base_url,
            auth_token=auth_token,
        )

        # Check for agent errors
        if not result.success:
            error_code = result.error or "AGENT_ERROR"

            # Map error codes to HTTP status codes
            if error_code == "CONFIGURATION_ERROR":
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=result.message,
                )
            elif error_code == "COHERE_ERROR":
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=result.message,
                )
            else:
                # Return error in response format (for retriable errors)
                logger.warning(f"Agent error: {error_code} - {result.message}")

        # Convert tool calls to response schema
        tool_calls = [
            ToolCallSchema(
                id=tc.id,
                name=tc.name,
                arguments=tc.arguments,
            )
            for tc in result.tool_calls
        ]

        return ChatResponse(
            message=result.message,
            tool_calls=tool_calls,
            conversation_id=result.conversation_id,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Unexpected error in chat endpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred. Please try again.",
        )
