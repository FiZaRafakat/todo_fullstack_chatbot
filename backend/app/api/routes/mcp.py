"""FastAPI routes for MCP Server.

This module provides the HTTP endpoints for MCP tool invocation.
It handles authentication via JWT and sets up the user context
before forwarding requests to the MCP server.

Endpoints:
    GET  /mcp/tools - List available MCP tools
    POST /mcp/call  - Execute an MCP tool
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.api.deps import get_current_user_id
from app.mcp.context import MCPToolContext
from app.mcp.server import mcp_server

logger = logging.getLogger(__name__)

router = APIRouter()


class ToolCallRequest(BaseModel):
    """Request body for MCP tool invocation."""

    name: str = Field(
        description="Name of the tool to execute",
        examples=["add_task", "list_tasks"],
    )
    arguments: dict = Field(
        default_factory=dict,
        description="Tool arguments",
        examples=[{"title": "Buy groceries"}],
    )


class ToolCallResponse(BaseModel):
    """Response from MCP tool execution."""

    success: bool = Field(description="Whether the tool execution succeeded")
    data: Optional[dict] = Field(default=None, description="Tool result data")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    metadata: Optional[dict] = Field(default=None, description="Execution metadata")


class ToolDefinition(BaseModel):
    """MCP tool definition."""

    name: str
    description: str
    inputSchema: dict


class ToolsListResponse(BaseModel):
    """Response listing available MCP tools."""

    tools: list[ToolDefinition]
    server_name: str
    server_version: str


@router.get(
    "/tools",
    response_model=ToolsListResponse,
    summary="List available MCP tools",
    description="Returns a list of all available MCP tools with their schemas.",
)
async def list_tools() -> ToolsListResponse:
    """List all available MCP tools.

    This endpoint does not require authentication as it only
    returns tool definitions, not user data.

    Returns:
        ToolsListResponse: List of available tools with schemas
    """
    tools = mcp_server.list_tools()
    return ToolsListResponse(
        tools=[ToolDefinition(**tool) for tool in tools],
        server_name=mcp_server.name,
        server_version=mcp_server.version,
    )


@router.post(
    "/call",
    response_model=ToolCallResponse,
    summary="Execute an MCP tool",
    description="Execute an MCP tool with the given arguments. Requires authentication.",
)
async def call_tool(
    request: ToolCallRequest,
    user_id: str = Depends(get_current_user_id),
) -> ToolCallResponse:
    """Execute an MCP tool.

    The user ID is extracted from the JWT token and injected into
    the MCP context. Tools never receive user_id as a parameter.

    Args:
        request: Tool name and arguments
        user_id: Authenticated user ID from JWT

    Returns:
        ToolCallResponse: Tool execution result

    Security:
        - user_id is NEVER from request body
        - user_id comes exclusively from verified JWT token
        - Each tool enforces user isolation
    """
    logger.info(f"MCP tool call from user={user_id}: {request.name}")

    # Set user context and execute tool
    async with MCPToolContext(user_id):
        result = await mcp_server.call_tool(request.name, request.arguments)

    return ToolCallResponse(
        success=result.success,
        data=result.data,
        error=result.error,
        metadata=result.metadata,
    )
