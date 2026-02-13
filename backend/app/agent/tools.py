"""MCP Tool definitions and executor for the AI agent.

This module defines the tools available to the Cohere agent and
provides executors for tool invocation. Two executors are available:

1. MCPServerToolExecutor - Uses the MCP server directly (preferred)
2. MCPToolExecutor - Uses HTTP calls to REST endpoints (legacy)

Following Constitution Principle III (Tool-Driven Behavior):
All task mutations occur through these tools, never directly.
"""
import json
import logging
from typing import Any, Optional

import httpx

from app.agent.types import ToolResult

logger = logging.getLogger(__name__)


# =============================================================================
# MCP Server Tool Executor (Uses MCP Server directly - PREFERRED)
# =============================================================================

class MCPServerToolExecutor:
    """Executes MCP tools using the MCP server directly.

    This executor bypasses HTTP and calls the MCP server module directly,
    which is more efficient and maintains proper context management.

    Following Constitution Principle III: Tools execute via proper
    channels (MCP server), never manipulating data directly.

    Attributes:
        user_id: The authenticated user's ID for context
    """

    def __init__(self, user_id: str):
        """Initialize the tool executor.

        Args:
            user_id: Authenticated user ID from JWT
        """
        self.user_id = user_id
        logger.debug(f"MCPServerToolExecutor initialized for user={user_id}")

    async def execute_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any]
    ) -> ToolResult:
        """Execute a tool by name with given arguments.

        This method sets up the user context and calls the MCP server
        directly without HTTP overhead.

        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments

        Returns:
            ToolResult with success status and data or error
        """
        from app.mcp.context import MCPToolContext
        from app.mcp.server import mcp_server

        logger.info(f"Executing tool via MCP server: {tool_name} with args: {arguments}")

        # Convert list_tasks 'completed' param to 'status' for MCP server
        if tool_name == "list_tasks" and "completed" in arguments:
            completed = arguments.pop("completed")
            if completed is True:
                arguments["status"] = "completed"
            elif completed is False:
                arguments["status"] = "pending"
            else:
                arguments["status"] = "all"

        try:
            # Set user context and execute tool
            async with MCPToolContext(self.user_id):
                result = await mcp_server.call_tool(tool_name, arguments)

            if result.success:
                logger.info(f"Tool {tool_name} executed successfully via MCP server")
                return ToolResult(
                    tool_call_id="",  # Will be set by caller
                    success=True,
                    data=result.data,
                )
            else:
                logger.warning(f"Tool {tool_name} failed: {result.error}")
                return ToolResult(
                    tool_call_id="",
                    success=False,
                    error=result.error,
                )

        except Exception as e:
            logger.error(f"Tool {tool_name} error: {str(e)}")
            return ToolResult(
                tool_call_id="",
                success=False,
                error=f"Failed to execute {tool_name}: {str(e)}",
            )


# =============================================================================
# MCP Tool Definitions (for Cohere API)
# =============================================================================

MCP_TOOLS = [
    # T020: add_task tool
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Add a new task to the user's todo list. Use this when the user wants to create, add, or remember a new task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title or name of the task (required, 1-200 characters)"
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional detailed description of the task (max 1000 characters)"
                    }
                },
                "required": ["title"]
            }
        }
    },
    # T021: list_tasks tool
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "List the user's tasks. Use this when the user wants to see, view, or show their tasks. Can filter by completion status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "completed": {
                        "type": "boolean",
                        "description": "Filter by completion status. true=completed only, false=pending only, omit for all tasks"
                    }
                },
                "required": []
            }
        }
    },
    # T022: get_task tool
    {
        "type": "function",
        "function": {
            "name": "get_task",
            "description": "Get details of a specific task by its ID. Use this to retrieve full information about a single task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": "The ID of the task to retrieve"
                    }
                },
                "required": ["task_id"]
            }
        }
    },
    # T023: complete_task tool
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Mark a task as completed. Use this when the user says they finished, completed, or are done with a task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": "The ID of the task to mark as complete"
                    }
                },
                "required": ["task_id"]
            }
        }
    },
    # T024: delete_task tool
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Delete a task permanently. Use this when the user wants to remove or delete a task. IMPORTANT: Always list tasks first to confirm which task to delete if the reference is ambiguous.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": "The ID of the task to delete"
                    }
                },
                "required": ["task_id"]
            }
        }
    },
    # T025: update_task tool
    {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Update a task's title or description. Use this when the user wants to modify, edit, or change an existing task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": "The ID of the task to update"
                    },
                    "title": {
                        "type": "string",
                        "description": "New task title (optional, 1-200 characters)"
                    },
                    "description": {
                        "type": "string",
                        "description": "New task description (optional, max 1000 characters)"
                    }
                },
                "required": ["task_id"]
            }
        }
    },
]

# Export for backward compatibility with existing __init__.py
ALL_TOOLS = MCP_TOOLS


# =============================================================================
# MCP Tool Executor (T032-T038)
# =============================================================================

class MCPToolExecutor:
    """Executes MCP tools by calling the existing REST API endpoints.

    This class provides the bridge between Cohere's tool calls and
    the actual task CRUD operations. It uses HTTP calls to the
    existing endpoints to ensure consistent behavior and validation.

    Following Constitution Principle III: Tools execute via proper
    channels, never manipulating data directly.

    Attributes:
        base_url: Base URL for API calls (e.g., "http://localhost:8000")
        auth_token: JWT token for authentication
    """

    def __init__(self, base_url: str, auth_token: str):
        """Initialize the tool executor.

        Args:
            base_url: Base URL for API calls
            auth_token: JWT token for authentication
        """
        self.base_url = base_url.rstrip("/")
        self.headers = {
            "Authorization": f"Bearer {auth_token}",
            "Content-Type": "application/json",
        }
        logger.debug(f"MCPToolExecutor initialized with base_url={self.base_url}")

    async def add_task(
        self,
        title: str,
        description: Optional[str] = None
    ) -> dict[str, Any]:
        """Add a new task.

        Args:
            title: Task title
            description: Optional task description

        Returns:
            Created task data
        """
        async with httpx.AsyncClient() as client:
            payload = {"title": title}
            if description:
                payload["description"] = description

            response = await client.post(
                f"{self.base_url}/api/tasks",
                json=payload,
                headers=self.headers,
            )
            response.raise_for_status()
            return response.json()

    async def list_tasks(
        self,
        completed: Optional[bool] = None
    ) -> dict[str, Any]:
        """List user's tasks.

        Args:
            completed: Optional filter by completion status

        Returns:
            List of tasks and total count
        """
        async with httpx.AsyncClient() as client:
            params = {}
            if completed is not None:
                params["completed"] = str(completed).lower()

            response = await client.get(
                f"{self.base_url}/api/tasks",
                params=params,
                headers=self.headers,
            )
            response.raise_for_status()
            return response.json()

    async def get_task(self, task_id: int) -> dict[str, Any]:
        """Get a specific task by ID.

        Args:
            task_id: Task ID

        Returns:
            Task data
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/tasks/{task_id}",
                headers=self.headers,
            )
            response.raise_for_status()
            return response.json()

    async def complete_task(self, task_id: int) -> dict[str, Any]:
        """Mark a task as completed.

        Args:
            task_id: Task ID

        Returns:
            Updated task data
        """
        async with httpx.AsyncClient() as client:
            response = await client.patch(
                f"{self.base_url}/api/tasks/{task_id}",
                json={"completed": True},
                headers=self.headers,
            )
            response.raise_for_status()
            return response.json()

    async def delete_task(self, task_id: int) -> dict[str, Any]:
        """Delete a task.

        Args:
            task_id: Task ID

        Returns:
            Success confirmation
        """
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{self.base_url}/api/tasks/{task_id}",
                headers=self.headers,
            )
            response.raise_for_status()
            return {"deleted": True, "task_id": task_id}

    async def update_task(
        self,
        task_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None
    ) -> dict[str, Any]:
        """Update a task.

        Args:
            task_id: Task ID
            title: New title (optional)
            description: New description (optional)

        Returns:
            Updated task data
        """
        async with httpx.AsyncClient() as client:
            payload = {}
            if title is not None:
                payload["title"] = title
            if description is not None:
                payload["description"] = description

            response = await client.patch(
                f"{self.base_url}/api/tasks/{task_id}",
                json=payload,
                headers=self.headers,
            )
            response.raise_for_status()
            return response.json()

    async def execute_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any]
    ) -> ToolResult:
        """Execute a tool by name with given arguments.

        This is the main dispatch method that routes tool calls
        to the appropriate method.

        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments

        Returns:
            ToolResult with success status and data or error
        """
        logger.info(f"Executing tool: {tool_name} with args: {arguments}")

        try:
            if tool_name == "add_task":
                data = await self.add_task(
                    title=arguments.get("title", ""),
                    description=arguments.get("description"),
                )
            elif tool_name == "list_tasks":
                data = await self.list_tasks(
                    completed=arguments.get("completed"),
                )
            elif tool_name == "get_task":
                data = await self.get_task(
                    task_id=arguments.get("task_id"),
                )
            elif tool_name == "complete_task":
                data = await self.complete_task(
                    task_id=arguments.get("task_id"),
                )
            elif tool_name == "delete_task":
                data = await self.delete_task(
                    task_id=arguments.get("task_id"),
                )
            elif tool_name == "update_task":
                data = await self.update_task(
                    task_id=arguments.get("task_id"),
                    title=arguments.get("title"),
                    description=arguments.get("description"),
                )
            else:
                return ToolResult(
                    tool_call_id="",  # Will be set by caller
                    success=False,
                    error=f"Unknown tool: {tool_name}",
                )

            logger.info(f"Tool {tool_name} executed successfully")
            return ToolResult(
                tool_call_id="",  # Will be set by caller
                success=True,
                data=data,
            )

        except httpx.HTTPStatusError as e:
            status_code = e.response.status_code
            error_msg = self._translate_http_error(status_code, tool_name)
            logger.error(f"Tool {tool_name} failed: {error_msg}")
            return ToolResult(
                tool_call_id="",
                success=False,
                error=error_msg,
            )
        except Exception as e:
            logger.error(f"Tool {tool_name} error: {str(e)}")
            return ToolResult(
                tool_call_id="",
                success=False,
                error=f"Failed to execute {tool_name}: {str(e)}",
            )

    def _translate_http_error(self, status_code: int, tool_name: str) -> str:
        """Translate HTTP errors to user-friendly messages."""
        if status_code == 404:
            return "Task not found. Try listing your tasks first to see available IDs."
        elif status_code == 400:
            return "Invalid request. Please check the task details and try again."
        elif status_code == 401:
            return "Authentication error. Please sign in again."
        elif status_code == 403:
            return "You don't have permission to access this task."
        elif status_code >= 500:
            return "Server error. Please try again later."
        else:
            return f"Operation failed (error {status_code}). Please try again."
