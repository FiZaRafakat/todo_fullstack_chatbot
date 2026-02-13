"""MCP error types with JSON-RPC 2.0 compliant codes.

This module defines error types for MCP tool responses following
the JSON-RPC 2.0 specification and MCP protocol requirements.

Error codes follow JSON-RPC 2.0 conventions:
- -32700 to -32600: Standard JSON-RPC errors
- -32001 to -32099: Custom application errors
"""

from enum import IntEnum
from typing import Any, Optional


class MCPErrorCode(IntEnum):
    """MCP/JSON-RPC 2.0 error codes.

    Standard JSON-RPC errors (-32700 to -32600):
        PARSE_ERROR: Invalid JSON received
        INVALID_REQUEST: Invalid request structure
        METHOD_NOT_FOUND: Method does not exist
        INVALID_PARAMS: Invalid method parameters
        INTERNAL_ERROR: Internal server error

    Custom application errors (-32001 to -32099):
        AUTH_REQUIRED: Authentication context missing
        RESOURCE_NOT_FOUND: Requested resource doesn't exist
        FORBIDDEN: User doesn't own the resource
        VALIDATION_ERROR: Input validation failed
    """

    # Standard JSON-RPC errors
    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603

    # Custom application errors
    AUTH_REQUIRED = -32001
    RESOURCE_NOT_FOUND = -32002
    FORBIDDEN = -32003
    VALIDATION_ERROR = -32004


class MCPError(Exception):
    """Base MCP error class.

    Attributes:
        code: JSON-RPC error code
        message: Human-readable error message
        data: Optional additional error data
    """

    def __init__(
        self,
        code: int,
        message: str,
        data: Optional[dict[str, Any]] = None,
    ):
        self.code = code
        self.message = message
        self.data = data
        super().__init__(message)

    def to_dict(self) -> dict[str, Any]:
        """Convert error to MCP-compliant dictionary."""
        result = {
            "code": self.code,
            "message": self.message,
        }
        if self.data:
            result["data"] = self.data
        return result


class AuthenticationRequiredError(MCPError):
    """Raised when no authentication context is available.

    This error indicates that the tool was called without a valid
    user context. User ID must be set via MCPToolContext before
    tool execution.
    """

    def __init__(self):
        super().__init__(
            code=MCPErrorCode.AUTH_REQUIRED,
            message="Authentication required",
            data={"hint": "Ensure user is authenticated before calling MCP tools"},
        )


class TaskNotFoundError(MCPError):
    """Raised when a task does not exist.

    Attributes:
        task_id: The ID of the task that was not found
    """

    def __init__(self, task_id: int):
        super().__init__(
            code=MCPErrorCode.RESOURCE_NOT_FOUND,
            message=f"Task not found: {task_id}",
            data={"task_id": task_id},
        )
        self.task_id = task_id


class OwnershipError(MCPError):
    """Raised when user attempts to access a task they don't own.

    For security, this error intentionally does not reveal whether
    the task exists or belongs to another user. The message is
    generic to prevent information leakage.
    """

    def __init__(self):
        super().__init__(
            code=MCPErrorCode.FORBIDDEN,
            message="You don't have permission to access this task",
        )


class ValidationError(MCPError):
    """Raised when input validation fails.

    Attributes:
        field: The field that failed validation
        reason: Why validation failed
    """

    def __init__(self, field: str, reason: str):
        super().__init__(
            code=MCPErrorCode.VALIDATION_ERROR,
            message=f"Validation error: {reason}",
            data={"field": field, "reason": reason},
        )
        self.field = field
        self.reason = reason


class NoUpdateProvidedError(MCPError):
    """Raised when update_task is called without any fields to update."""

    def __init__(self):
        super().__init__(
            code=MCPErrorCode.INVALID_PARAMS,
            message="No update parameters provided. Specify at least one of: title, description",
            data={"hint": "Provide title and/or description to update"},
        )
