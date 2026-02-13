"""MCP Server module for task management tools.

This module provides MCP (Model Context Protocol) tools for the AI agent
to manage user tasks. All tools extract user identity from JWT context,
never from parameters.

Exports:
    - mcp_server: The MCP server instance with registered tools
    - MCPToolContext: Context manager for authenticated tool execution
    - get_current_user_id: Get authenticated user ID from context
    - MCPErrorCode: Error codes for MCP responses
"""

from app.mcp.context import MCPToolContext, get_current_user_id
from app.mcp.errors import (
    MCPErrorCode,
    AuthenticationRequiredError,
    TaskNotFoundError,
    OwnershipError,
    ValidationError,
)
from app.mcp.server import mcp_server

__all__ = [
    "mcp_server",
    "MCPToolContext",
    "get_current_user_id",
    "MCPErrorCode",
    "AuthenticationRequiredError",
    "TaskNotFoundError",
    "OwnershipError",
    "ValidationError",
]
