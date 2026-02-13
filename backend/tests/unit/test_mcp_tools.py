"""Unit tests for MCP Server tools.

Tests cover:
- Tool listing and schema validation
- Auth context management
- Individual tool execution
- Error handling for each tool
- User isolation enforcement
"""

import pytest
from unittest.mock import MagicMock, patch, AsyncMock
from datetime import datetime

from app.mcp.server import MCPServer, MCPToolResult
from app.mcp.context import MCPToolContext, get_current_user_id
from app.mcp.errors import (
    AuthenticationRequiredError,
    TaskNotFoundError,
    OwnershipError,
    ValidationError,
    NoUpdateProvidedError,
)


class TestMCPServerToolList:
    """Tests for MCP server tool listing."""

    def test_list_tools_returns_all_tools(self):
        """Server should list all 5 task management tools."""
        server = MCPServer()
        tools = server.list_tools()

        assert len(tools) == 5
        tool_names = {t["name"] for t in tools}
        assert tool_names == {"add_task", "list_tasks", "complete_task", "delete_task", "update_task"}

    def test_add_task_schema(self):
        """add_task tool should have correct schema."""
        server = MCPServer()
        tools = server.list_tools()
        add_task = next(t for t in tools if t["name"] == "add_task")

        assert "title" in add_task["inputSchema"]["properties"]
        assert "description" in add_task["inputSchema"]["properties"]
        assert "title" in add_task["inputSchema"]["required"]

    def test_list_tasks_schema(self):
        """list_tasks tool should have correct schema."""
        server = MCPServer()
        tools = server.list_tools()
        list_tasks = next(t for t in tools if t["name"] == "list_tasks")

        assert "status" in list_tasks["inputSchema"]["properties"]
        assert list_tasks["inputSchema"]["required"] == []


class TestMCPToolContext:
    """Tests for auth context management."""

    def test_context_sets_user_id(self):
        """Context should set user_id during execution."""
        with MCPToolContext("user_123"):
            user_id = get_current_user_id()
            assert user_id == "user_123"

    def test_context_clears_after_exit(self):
        """Context should clear user_id after exit."""
        with MCPToolContext("user_123"):
            pass

        with pytest.raises(AuthenticationRequiredError):
            get_current_user_id()

    def test_no_context_raises_auth_error(self):
        """Getting user without context should raise AuthenticationRequiredError."""
        with pytest.raises(AuthenticationRequiredError):
            get_current_user_id()

    @pytest.mark.asyncio
    async def test_async_context_works(self):
        """Async context manager should work correctly."""
        async with MCPToolContext("async_user"):
            user_id = get_current_user_id()
            assert user_id == "async_user"


class TestAddTaskTool:
    """Tests for add_task tool."""

    @pytest.mark.asyncio
    async def test_add_task_requires_auth(self):
        """add_task should fail without auth context."""
        server = MCPServer()
        result = await server.call_tool("add_task", {"title": "Test"})

        assert not result.success
        assert "Authentication required" in result.error

    @pytest.mark.asyncio
    async def test_add_task_requires_title(self):
        """add_task should fail without title."""
        server = MCPServer()

        with MCPToolContext("user_123"):
            result = await server.call_tool("add_task", {})

        assert not result.success
        assert "title" in result.error.lower()

    @pytest.mark.asyncio
    async def test_add_task_validates_title_length(self):
        """add_task should reject title over 200 chars."""
        server = MCPServer()

        with MCPToolContext("user_123"):
            result = await server.call_tool("add_task", {"title": "x" * 201})

        assert not result.success
        assert "200" in result.error


class TestListTasksTool:
    """Tests for list_tasks tool."""

    @pytest.mark.asyncio
    async def test_list_tasks_requires_auth(self):
        """list_tasks should fail without auth context."""
        server = MCPServer()
        result = await server.call_tool("list_tasks", {})

        assert not result.success
        assert "Authentication required" in result.error

    @pytest.mark.asyncio
    async def test_list_tasks_accepts_status_filter(self):
        """list_tasks should accept status filter."""
        server = MCPServer()
        tools = server.list_tools()
        list_tasks = next(t for t in tools if t["name"] == "list_tasks")

        status_prop = list_tasks["inputSchema"]["properties"]["status"]
        assert status_prop["enum"] == ["all", "pending", "completed"]


class TestCompleteTaskTool:
    """Tests for complete_task tool."""

    @pytest.mark.asyncio
    async def test_complete_task_requires_auth(self):
        """complete_task should fail without auth context."""
        server = MCPServer()
        result = await server.call_tool("complete_task", {"task_id": 1})

        assert not result.success
        assert "Authentication required" in result.error

    @pytest.mark.asyncio
    async def test_complete_task_requires_task_id(self):
        """complete_task should fail without task_id."""
        server = MCPServer()

        with MCPToolContext("user_123"):
            result = await server.call_tool("complete_task", {})

        assert not result.success
        assert "task_id" in result.error.lower()

    @pytest.mark.asyncio
    async def test_complete_task_validates_task_id(self):
        """complete_task should reject invalid task_id."""
        server = MCPServer()

        with MCPToolContext("user_123"):
            result = await server.call_tool("complete_task", {"task_id": -1})

        assert not result.success
        assert "task_id" in result.error.lower()


class TestDeleteTaskTool:
    """Tests for delete_task tool."""

    @pytest.mark.asyncio
    async def test_delete_task_requires_auth(self):
        """delete_task should fail without auth context."""
        server = MCPServer()
        result = await server.call_tool("delete_task", {"task_id": 1})

        assert not result.success
        assert "Authentication required" in result.error

    @pytest.mark.asyncio
    async def test_delete_task_requires_task_id(self):
        """delete_task should fail without task_id."""
        server = MCPServer()

        with MCPToolContext("user_123"):
            result = await server.call_tool("delete_task", {})

        assert not result.success
        assert "task_id" in result.error.lower()


class TestUpdateTaskTool:
    """Tests for update_task tool."""

    @pytest.mark.asyncio
    async def test_update_task_requires_auth(self):
        """update_task should fail without auth context."""
        server = MCPServer()
        result = await server.call_tool("update_task", {"task_id": 1, "title": "New"})

        assert not result.success
        assert "Authentication required" in result.error

    @pytest.mark.asyncio
    async def test_update_task_requires_task_id(self):
        """update_task should fail without task_id."""
        server = MCPServer()

        with MCPToolContext("user_123"):
            result = await server.call_tool("update_task", {"title": "New"})

        assert not result.success
        assert "task_id" in result.error.lower()

    @pytest.mark.asyncio
    async def test_update_task_requires_at_least_one_field(self):
        """update_task should fail without title or description."""
        server = MCPServer()

        with MCPToolContext("user_123"):
            result = await server.call_tool("update_task", {"task_id": 1})

        assert not result.success
        assert "no update" in result.error.lower() or "parameter" in result.error.lower()

    @pytest.mark.asyncio
    async def test_update_task_validates_title_length(self):
        """update_task should reject title over 200 chars."""
        server = MCPServer()

        with MCPToolContext("user_123"):
            result = await server.call_tool("update_task", {"task_id": 1, "title": "x" * 201})

        assert not result.success
        assert "200" in result.error


class TestUnknownTool:
    """Tests for unknown tool handling."""

    @pytest.mark.asyncio
    async def test_unknown_tool_returns_error(self):
        """Unknown tool should return error."""
        server = MCPServer()

        with MCPToolContext("user_123"):
            result = await server.call_tool("nonexistent_tool", {})

        assert not result.success
        assert "Unknown tool" in result.error


class TestMCPToolResult:
    """Tests for MCPToolResult class."""

    def test_to_json_success(self):
        """Success result should serialize correctly."""
        result = MCPToolResult(
            success=True,
            data={"id": 1, "title": "Test"},
            metadata={"operation": "add_task"},
        )

        json_str = result.to_json()
        assert '"success": true' in json_str
        assert '"id": 1' in json_str

    def test_to_json_error(self):
        """Error result should serialize correctly."""
        result = MCPToolResult(
            success=False,
            error="Task not found",
            metadata={"code": -32002},
        )

        json_str = result.to_json()
        assert '"success": false' in json_str
        assert "Task not found" in json_str
