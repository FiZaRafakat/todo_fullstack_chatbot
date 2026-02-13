"""Agent runner - main orchestration loop for the AI agent.

This module implements the core agent logic that:
1. Loads conversation context from database
2. Calls Cohere API with tools
3. Executes tool calls and feeds results back
4. Returns the final response

Following Constitution Principles:
- I. Agent-First: Agent is the decision-maker
- II. Stateless: No server-held state between requests
- III. Tool-Driven: All mutations via MCP tools
"""
import json
import logging
import time
from datetime import datetime
from typing import Any, Optional
from uuid import uuid4

from sqlmodel import Session, select

from app.config import settings
from app.database import get_session
from app.models.conversation import Conversation
from app.models.message import Message
from app.services.cohere_client import (
    CohereClientError,
    CohereConfigurationError,
    get_cohere_client,
)
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.tools import MCP_TOOLS, MCPToolExecutor
from app.agent.types import AgentResponse, MessageRole, ToolCall, ToolResult

logger = logging.getLogger(__name__)


async def run_agent(
    user_id: str,
    message: str,
    conversation_id: Optional[str] = None,
    base_url: str = "http://localhost:8000",
    auth_token: str = "",
) -> AgentResponse:
    """Run the agent to process a user message.

    This is the main entry point for the agent. It orchestrates:
    1. Loading/creating conversation
    2. Fetching message history
    3. Calling Cohere with tools
    4. Executing tool calls in a loop
    5. Storing messages and returning response

    Args:
        user_id: Authenticated user's ID
        message: User's natural language input
        conversation_id: Optional conversation ID to resume
        base_url: Base URL for MCP tool calls
        auth_token: JWT token for tool authentication

    Returns:
        AgentResponse with message, tool_calls, and conversation_id
    """
    logger.info(f"Agent processing message for user={user_id}, conversation={conversation_id}")

    # Track all tool calls for the response
    all_tool_calls: list[ToolCall] = []

    try:
        # T017-T019: Get Cohere client (handles missing API key)
        try:
            cohere_client = get_cohere_client()
        except CohereConfigurationError as e:
            logger.error(f"Cohere configuration error: {e}")
            return AgentResponse(
                message=str(e),
                tool_calls=[],
                conversation_id=conversation_id or "",
                success=False,
                error="CONFIGURATION_ERROR",
            )

        # T027: Load or create conversation
        db = next(get_session())
        try:
            conversation, is_new = _get_or_create_conversation(
                db, user_id, conversation_id
            )
            conversation_id = conversation.id

            # T028: Load message history
            history = _load_message_history(db, conversation_id)

            # Build messages array for Cohere
            messages = _build_cohere_messages(history, message)

            # T029-T030: Call Cohere and process response
            # T051: Implement iteration loop with MAX_ITERATIONS
            # Use MCP Server executor directly (more efficient)
            from app.agent.tools import MCPServerToolExecutor
            tool_executor = MCPServerToolExecutor(user_id)

            # Call Cohere API to get tool calls
            try:
                response = cohere_client.chat(
                    messages=messages,
                    tools=MCP_TOOLS,
                )
            except CohereClientError as e:
                # T058: Handle Cohere API errors
                logger.error(f"Cohere API error: {e}")
                return AgentResponse(
                    message=str(e),
                    tool_calls=all_tool_calls,
                    conversation_id=conversation_id,
                    success=False,
                    error="COHERE_ERROR",
                )

            # Get tool calls from response
            tool_calls = response.get("tool_calls", [])
            final_message = response.get("message", "")

            # If there are tool calls, execute them and build response
            if tool_calls:
                tool_results_text = []

                for tc in tool_calls:
                    tool_call = ToolCall(
                        id=tc.get("id", str(uuid4())),
                        name=tc.get("name", ""),
                        arguments=tc.get("arguments", {}),
                    )
                    all_tool_calls.append(tool_call)

                    # Execute the tool
                    try:
                        result = await tool_executor.execute_tool(
                            tool_call.name,
                            tool_call.arguments,
                        )
                        result.tool_call_id = tool_call.id

                        if result.success:
                            # Build human-readable result
                            if tool_call.name == "add_task":
                                task_data = result.data
                                tool_results_text.append(
                                    f"Created task: '{task_data.get('title', 'unknown')}' (ID: {task_data.get('id', 'N/A')})"
                                )
                            elif tool_call.name == "list_tasks":
                                tasks = result.data.get("tasks", [])
                                if tasks:
                                    task_list = "\n".join([
                                        f"  - [{t.get('id')}] {t.get('title')} {'(completed)' if t.get('completed') else ''}"
                                        for t in tasks
                                    ])
                                    tool_results_text.append(f"Your tasks:\n{task_list}")
                                else:
                                    tool_results_text.append("You have no tasks yet.")
                            elif tool_call.name == "complete_task":
                                tool_results_text.append(f"Marked task as completed.")
                            elif tool_call.name == "delete_task":
                                tool_results_text.append(f"Deleted the task.")
                            elif tool_call.name == "update_task":
                                tool_results_text.append(f"Updated the task.")
                            else:
                                tool_results_text.append(f"Executed {tool_call.name} successfully.")
                        else:
                            tool_results_text.append(f"Error: {result.error}")

                    except Exception as e:
                        logger.error(f"Tool execution error: {e}")
                        tool_results_text.append(f"Error executing {tool_call.name}: {str(e)}")

                # Build final message from tool results
                if tool_results_text:
                    final_message = "\n".join(tool_results_text)
                elif not final_message:
                    final_message = "I've processed your request."

            # If no tool calls and no message, provide a default response
            if not final_message:
                final_message = "I'm not sure how to help with that. Try asking me to add, list, complete, or delete tasks."

            # T042-T043: Store messages in database
            _store_user_message(db, conversation_id, message)
            _store_assistant_message(
                db,
                conversation_id,
                final_message,
                all_tool_calls,
            )

            # Update conversation timestamp
            conversation.updated_at = datetime.utcnow()
            db.commit()

            # T044: Build and return AgentResponse
            logger.info(f"Agent completed with {len(all_tool_calls)} tool calls")
            return AgentResponse(
                message=final_message,
                tool_calls=all_tool_calls,
                conversation_id=conversation_id,
                success=True,
            )

        finally:
            db.close()

    except Exception as e:
        # T060: Catch-all error handling
        logger.exception(f"Agent error: {e}")
        return AgentResponse(
            message="Sorry, something went wrong. Please try again.",
            tool_calls=all_tool_calls,
            conversation_id=conversation_id or "",
            success=False,
            error=str(e),
        )


def _get_or_create_conversation(
    db: Session,
    user_id: str,
    conversation_id: Optional[str],
) -> tuple[Conversation, bool]:
    """Get existing conversation or create a new one.

    Args:
        db: Database session
        user_id: User ID
        conversation_id: Optional existing conversation ID

    Returns:
        Tuple of (Conversation, is_new)
    """
    if conversation_id:
        # Try to load existing conversation
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
        )
        conversation = db.exec(statement).first()
        if conversation:
            logger.debug(f"Loaded existing conversation {conversation_id}")
            return conversation, False

    # Create new conversation
    conversation = Conversation(
        id=str(uuid4()),
        user_id=user_id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    logger.info(f"Created new conversation {conversation.id}")
    return conversation, True


def _load_message_history(
    db: Session,
    conversation_id: str,
    limit: int = 20,
) -> list[Message]:
    """Load recent message history for a conversation.

    Args:
        db: Database session
        conversation_id: Conversation ID
        limit: Maximum messages to load (prevents token overflow)

    Returns:
        List of Message objects ordered by created_at
    """
    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    )
    messages = list(db.exec(statement).all())
    messages.reverse()  # Oldest first
    logger.debug(f"Loaded {len(messages)} messages from history")
    return messages


def _build_cohere_messages(
    history: list[Message],
    new_message: str,
) -> list[dict[str, Any]]:
    """Build messages array for Cohere API.

    Args:
        history: Message history from database
        new_message: New user message

    Returns:
        List of message dicts for Cohere
    """
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    # Add history
    for msg in history:
        if msg.role == MessageRole.USER:
            messages.append({"role": "user", "content": msg.content})
        elif msg.role == MessageRole.ASSISTANT:
            messages.append({"role": "assistant", "content": msg.content})
        elif msg.role == MessageRole.TOOL and msg.tool_call_id:
            messages.append({
                "role": "tool",
                "tool_call_id": msg.tool_call_id,
                "content": msg.content,
            })

    # Add new user message
    messages.append({"role": "user", "content": new_message})

    return messages


def _store_user_message(
    db: Session,
    conversation_id: str,
    content: str,
) -> Message:
    """Store a user message in the database."""
    msg = Message(
        conversation_id=conversation_id,
        role=MessageRole.USER,
        content=content,
        created_at=datetime.utcnow(),
    )
    db.add(msg)
    db.commit()
    return msg


def _store_assistant_message(
    db: Session,
    conversation_id: str,
    content: str,
    tool_calls: list[ToolCall],
) -> Message:
    """Store an assistant message in the database."""
    msg = Message(
        conversation_id=conversation_id,
        role=MessageRole.ASSISTANT,
        content=content,
        tool_calls=json.dumps([tc.model_dump() for tc in tool_calls]) if tool_calls else None,
        created_at=datetime.utcnow(),
    )
    db.add(msg)
    db.commit()
    return msg


def _store_tool_message(
    db: Session,
    conversation_id: str,
    tool_call: ToolCall,
    result: ToolResult,
) -> Message:
    """Store a tool result message in the database."""
    content = json.dumps(result.data if result.success else {"error": result.error})
    msg = Message(
        conversation_id=conversation_id,
        role=MessageRole.TOOL,
        content=content,
        tool_call_id=tool_call.id,
        created_at=datetime.utcnow(),
    )
    db.add(msg)
    db.commit()
    return msg
