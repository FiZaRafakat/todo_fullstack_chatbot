"""MCP Server instance with task management tools.

This module defines the MCP server and all task management tools.
Tools are registered using decorators and extract user context
from contextvars, never from parameters.

Following Constitution Principle III (Tool-Driven Behavior):
All task mutations occur through these tools, never directly.
"""

import json
import logging
from datetime import datetime
from typing import Optional, Literal

from app.mcp.context import get_current_user_id
from app.mcp.errors import (
    MCPError,
    ValidationError,
    NoUpdateProvidedError,
)
from app.mcp.operations import (
    create_task,
    list_tasks_for_user,
    get_task_with_ownership,
    mark_task_complete,
    remove_task,
    modify_task,
)
from app.database import get_db

logger = logging.getLogger(__name__)


class MCPToolResult:
    """Result from an MCP tool execution."""

    def __init__(
        self,
        success: bool,
        data: Optional[dict] = None,
        error: Optional[str] = None,
        metadata: Optional[dict] = None,
    ):
        self.success = success
        self.data = data
        self.error = error
        self.metadata = metadata or {}

    def to_json(self) -> str:
        """Convert to JSON string for MCP response."""
        return json.dumps({
            "success": self.success,
            "data": self.data,
            "error": self.error,
            "metadata": self.metadata,
        }, default=str)


class MCPServer:
    """MCP Server with task management tools.

    This server provides 5 tools for task management:
    - add_task: Create a new task
    - list_tasks: List user's tasks with optional filtering
    - complete_task: Mark a task as completed
    - delete_task: Remove a task
    - update_task: Modify task title/description

    All tools extract user_id from context, never from parameters.
    """

    def __init__(self, name: str = "task-mcp-server"):
        self.name = name
        self.version = "1.0.0"
        self._tools: dict[str, dict] = {}
        self._register_tools()

    def _register_tools(self):
        """Register all task management tools."""
        self._tools = {
            "add_task": {
                "name": "add_task",
                "description": "Add a new task to the user's todo list. Use this when the user wants to create, add, or remember a new task.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "Task title (required, 1-200 characters)",
                            "minLength": 1,
                            "maxLength": 200,
                        },
                        "description": {
                            "type": "string",
                            "description": "Optional detailed description (max 1000 characters)",
                            "maxLength": 1000,
                        },
                    },
                    "required": ["title"],
                },
            },
            "list_tasks": {
                "name": "list_tasks",
                "description": "List the user's tasks. Can optionally filter by completion status.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "status": {
                            "type": "string",
                            "enum": ["all", "pending", "completed"],
                            "description": "Filter by task status. Default is 'all'.",
                            "default": "all",
                        },
                    },
                    "required": [],
                },
            },
            "complete_task": {
                "name": "complete_task",
                "description": "Mark a task as completed. Use when user says they finished or completed a task.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "integer",
                            "description": "The ID of the task to mark as complete",
                            "minimum": 1,
                        },
                    },
                    "required": ["task_id"],
                },
            },
            "delete_task": {
                "name": "delete_task",
                "description": "Delete a task permanently. IMPORTANT: If task reference is ambiguous, list tasks first.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "integer",
                            "description": "The ID of the task to delete",
                            "minimum": 1,
                        },
                    },
                    "required": ["task_id"],
                },
            },
            "update_task": {
                "name": "update_task",
                "description": "Update task details. Use to modify title or description.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "integer",
                            "description": "The ID of the task to update",
                            "minimum": 1,
                        },
                        "title": {
                            "type": "string",
                            "description": "New task title (optional, 1-200 characters)",
                            "minLength": 1,
                            "maxLength": 200,
                        },
                        "description": {
                            "type": "string",
                            "description": "New task description (optional, max 1000 characters)",
                            "maxLength": 1000,
                        },
                    },
                    "required": ["task_id"],
                },
            },
        }

    def list_tools(self) -> list[dict]:
        """Return list of all available tools with schemas."""
        return list(self._tools.values())

    async def call_tool(self, name: str, arguments: dict) -> MCPToolResult:
        """Execute a tool by name with given arguments.

        Args:
            name: Tool name to execute
            arguments: Tool arguments

        Returns:
            MCPToolResult with success status and data or error
        """
        logger.info(f"MCP tool call: {name} with args: {arguments}")

        try:
            if name == "add_task":
                return await self._add_task(arguments)
            elif name == "list_tasks":
                return await self._list_tasks(arguments)
            elif name == "complete_task":
                return await self._complete_task(arguments)
            elif name == "delete_task":
                return await self._delete_task(arguments)
            elif name == "update_task":
                return await self._update_task(arguments)
            else:
                return MCPToolResult(
                    success=False,
                    error=f"Unknown tool: {name}",
                    metadata={"code": -32601},
                )
        except MCPError as e:
            logger.warning(f"MCP tool {name} error: {e.message}")
            return MCPToolResult(
                success=False,
                error=e.message,
                metadata={"code": e.code, "data": e.data},
            )
        except Exception as e:
            logger.error(f"MCP tool {name} unexpected error: {str(e)}")
            return MCPToolResult(
                success=False,
                error=f"Internal error: {str(e)}",
                metadata={"code": -32603},
            )

    async def _add_task(self, arguments: dict) -> MCPToolResult:
        """Add a new task for the authenticated user."""
        user_id = get_current_user_id()

        title = arguments.get("title", "").strip()
        description = arguments.get("description")

        # Validate title
        if not title:
            raise ValidationError("title", "Title is required and cannot be empty")
        if len(title) > 200:
            raise ValidationError("title", "Title must be 200 characters or less")

        # Validate description
        if description is not None:
            description = description.strip() if description else None
            if description and len(description) > 1000:
                raise ValidationError("description", "Description must be 1000 characters or less")

        # Create task in database
        with next(get_db()) as db:
            task = create_task(db, user_id, title, description)
            task_data = {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat(),
            }

        logger.info(f"Task created: id={task.id} for user={user_id}")
        return MCPToolResult(
            success=True,
            data=task_data,
            metadata={"operation": "add_task", "timestamp": datetime.utcnow().isoformat()},
        )

    async def _list_tasks(self, arguments: dict) -> MCPToolResult:
        """List tasks for the authenticated user."""
        user_id = get_current_user_id()

        status = arguments.get("status", "all")
        if status not in ["all", "pending", "completed"]:
            status = "all"

        # Get tasks from database
        with next(get_db()) as db:
            tasks = list_tasks_for_user(db, user_id, status)
            tasks_data = [
                {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat(),
                }
                for task in tasks
            ]

        logger.info(f"Listed {len(tasks_data)} tasks for user={user_id} with filter={status}")
        return MCPToolResult(
            success=True,
            data={
                "tasks": tasks_data,
                "total": len(tasks_data),
                "filter_applied": status,
            },
            metadata={"operation": "list_tasks", "timestamp": datetime.utcnow().isoformat()},
        )

    async def _complete_task(self, arguments: dict) -> MCPToolResult:
        """Mark a task as completed."""
        user_id = get_current_user_id()

        task_id = arguments.get("task_id")
        if not task_id or not isinstance(task_id, int) or task_id < 1:
            raise ValidationError("task_id", "Valid task_id (positive integer) is required")

        # Complete task in database
        with next(get_db()) as db:
            task = mark_task_complete(db, user_id, task_id)
            task_data = {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat(),
            }

        logger.info(f"Task completed: id={task_id} for user={user_id}")
        return MCPToolResult(
            success=True,
            data=task_data,
            metadata={"operation": "complete_task", "timestamp": datetime.utcnow().isoformat()},
        )

    async def _delete_task(self, arguments: dict) -> MCPToolResult:
        """Delete a task permanently."""
        user_id = get_current_user_id()

        task_id = arguments.get("task_id")
        if not task_id or not isinstance(task_id, int) or task_id < 1:
            raise ValidationError("task_id", "Valid task_id (positive integer) is required")

        # Delete task from database
        with next(get_db()) as db:
            remove_task(db, user_id, task_id)

        logger.info(f"Task deleted: id={task_id} for user={user_id}")
        return MCPToolResult(
            success=True,
            data={
                "deleted": True,
                "task_id": task_id,
                "message": f"Task {task_id} has been deleted",
            },
            metadata={"operation": "delete_task", "timestamp": datetime.utcnow().isoformat()},
        )

    async def _update_task(self, arguments: dict) -> MCPToolResult:
        """Update task title and/or description."""
        user_id = get_current_user_id()

        task_id = arguments.get("task_id")
        if not task_id or not isinstance(task_id, int) or task_id < 1:
            raise ValidationError("task_id", "Valid task_id (positive integer) is required")

        title = arguments.get("title")
        description = arguments.get("description")

        # Check at least one update field provided
        if title is None and description is None:
            raise NoUpdateProvidedError()

        # Validate title if provided
        if title is not None:
            title = title.strip()
            if not title:
                raise ValidationError("title", "Title cannot be empty")
            if len(title) > 200:
                raise ValidationError("title", "Title must be 200 characters or less")

        # Validate description if provided
        if description is not None:
            description = description.strip() if description else None
            if description and len(description) > 1000:
                raise ValidationError("description", "Description must be 1000 characters or less")

        # Update task in database
        with next(get_db()) as db:
            task = modify_task(db, user_id, task_id, title, description)
            task_data = {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat(),
            }

        logger.info(f"Task updated: id={task_id} for user={user_id}")
        return MCPToolResult(
            success=True,
            data=task_data,
            metadata={"operation": "update_task", "timestamp": datetime.utcnow().isoformat()},
        )


# Singleton MCP server instance
mcp_server = MCPServer()
