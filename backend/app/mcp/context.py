"""Auth context management for MCP tools using contextvars.

This module provides request-scoped user context for MCP tool execution.
The user ID is injected by the FastAPI route BEFORE any tool execution,
ensuring tools never need to accept user_id as a parameter.

Usage:
    # In FastAPI route
    with MCPToolContext(user_id_from_jwt):
        result = await mcp_server.call_tool("add_task", {"title": "Test"})

    # In MCP tool implementation
    user_id = get_current_user_id()  # Gets user from context, raises if missing
"""

from contextvars import ContextVar
from typing import Optional

from app.mcp.errors import AuthenticationRequiredError

# Context variable to store the current user ID
# This is isolated per-request due to contextvars design
_current_user_id: ContextVar[Optional[str]] = ContextVar(
    "current_user_id",
    default=None,
)


def get_current_user_id() -> str:
    """Get the authenticated user ID from context.

    This function should be called within MCP tool implementations
    to get the authenticated user's ID without accepting it as a
    parameter.

    Returns:
        str: The authenticated user's ID

    Raises:
        AuthenticationRequiredError: If no user context is set

    Security Note:
        User ID is NEVER accepted as a tool parameter. It must be
        set via MCPToolContext by the authenticated FastAPI route.
    """
    user_id = _current_user_id.get()
    if user_id is None:
        raise AuthenticationRequiredError()
    return user_id


def get_current_user_id_or_none() -> Optional[str]:
    """Get the authenticated user ID or None if not set.

    This is useful for checking if context is available without
    raising an exception.

    Returns:
        Optional[str]: The user ID or None
    """
    return _current_user_id.get()


class MCPToolContext:
    """Context manager for authenticated MCP tool execution.

    This context manager sets the user ID for the duration of
    tool execution and automatically cleans up afterwards.

    Example:
        with MCPToolContext("user_123"):
            # Inside here, get_current_user_id() returns "user_123"
            result = await tool.execute()
        # Outside, get_current_user_id() raises AuthenticationRequiredError

    Attributes:
        user_id: The authenticated user's ID
    """

    def __init__(self, user_id: str):
        """Initialize context with user ID.

        Args:
            user_id: The authenticated user's ID from JWT
        """
        self.user_id = user_id
        self._token: Optional[object] = None

    def __enter__(self) -> "MCPToolContext":
        """Enter context, setting the user ID."""
        self._token = _current_user_id.set(self.user_id)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Exit context, resetting the user ID."""
        if self._token is not None:
            _current_user_id.reset(self._token)
        return None  # Don't suppress exceptions

    async def __aenter__(self) -> "MCPToolContext":
        """Async enter context, setting the user ID."""
        self._token = _current_user_id.set(self.user_id)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async exit context, resetting the user ID."""
        if self._token is not None:
            _current_user_id.reset(self._token)
        return None  # Don't suppress exceptions
