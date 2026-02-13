"""
AI Agent Module - Behavior & Reasoning Layer

This module contains the AI agent that interprets natural language commands
and orchestrates MCP tool invocations for todo management.

The agent is the decision-maker (Constitution Principle I) and remains
stateless (Constitution Principle II), delegating all data operations
to MCP tools (Constitution Principle III).
"""

from app.agent.runner import run_agent
from app.agent.tools import MCP_TOOLS, MCPToolExecutor, ALL_TOOLS
from app.agent.types import (
    AgentResponse,
    MessageRole,
    TaskIntent,
    ToolCall,
    ToolResult,
)
from app.agent.prompts import SYSTEM_PROMPT

__all__ = [
    "run_agent",
    "MCP_TOOLS",
    "MCPToolExecutor",
    "ALL_TOOLS",
    "AgentResponse",
    "MessageRole",
    "TaskIntent",
    "ToolCall",
    "ToolResult",
    "SYSTEM_PROMPT",
]
