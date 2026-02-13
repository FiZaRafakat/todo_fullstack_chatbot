"""Cohere API client wrapper.

This module provides a thin wrapper around the Cohere Python SDK
for chat completions with tool use support.
"""
import logging
from typing import Any, Optional

from app.config import settings

logger = logging.getLogger(__name__)


class CohereClientError(Exception):
    """Exception raised for Cohere API errors."""
    pass


class CohereConfigurationError(CohereClientError):
    """Exception raised when Cohere is not properly configured."""
    pass


class CohereClient:
    """Wrapper for Cohere API interactions.

    Provides methods for chat completions with tool use support.
    Handles error cases and provides consistent error messages.
    """

    def __init__(self):
        """Initialize the Cohere client.

        Raises:
            CohereConfigurationError: If COHERE_API_KEY is not set
        """
        if not settings.COHERE_API_KEY:
            raise CohereConfigurationError(
                "COHERE_API_KEY environment variable is not set. "
                "Get your API key from https://cohere.com and add it to .env"
            )

        try:
            import cohere
            # Use ClientV2 for v2 API (required for newer models like command-a-03-2025)
            self.client = cohere.ClientV2(api_key=settings.COHERE_API_KEY)
            self._cohere_module = cohere
        except ImportError:
            raise CohereConfigurationError(
                "Cohere SDK not installed. Run: pip install cohere"
            )

        self.model = settings.COHERE_MODEL
        self.max_tokens = settings.COHERE_MAX_TOKENS
        self.temperature = settings.COHERE_TEMPERATURE

        logger.info(f"CohereClient initialized with model={self.model}")

    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: Optional[list[dict[str, Any]]] = None,
        tool_results: Optional[list[dict[str, Any]]] = None,
    ) -> dict[str, Any]:
        """Send a chat completion request to Cohere v2 API.

        Args:
            messages: List of message objects with role and content
            tools: Optional list of tool definitions for function calling
            tool_results: Results from previous tool calls (for multi-turn)

        Returns:
            Dictionary containing:
                - message: The assistant's response content
                - tool_calls: List of tool calls if any
                - finish_reason: Why the response ended

        Raises:
            CohereClientError: If the API call fails
        """
        try:
            # Build v2 messages format
            v2_messages = []

            for msg in messages:
                role = msg.get("role", "").lower()
                content = msg.get("content", "")

                if not content:
                    continue

                if role == "system":
                    v2_messages.append({"role": "system", "content": content})
                elif role == "user":
                    v2_messages.append({"role": "user", "content": content})
                elif role in ("assistant", "chatbot"):
                    v2_messages.append({"role": "assistant", "content": content})
                elif role == "tool":
                    # Skip tool messages for now - handled separately
                    continue

            # Build request kwargs
            kwargs: dict[str, Any] = {
                "model": self.model,
                "messages": v2_messages,
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
            }

            if tools:
                # Convert tools from OpenAI format to Cohere v2 format
                cohere_tools = []
                for tool in tools:
                    if tool.get("type") == "function" and "function" in tool:
                        func = tool["function"]
                        cohere_tools.append({
                            "type": "function",
                            "function": {
                                "name": func.get("name"),
                                "description": func.get("description", ""),
                                "parameters": func.get("parameters", {}),
                            }
                        })
                    else:
                        cohere_tools.append({
                            "type": "function",
                            "function": {
                                "name": tool.get("name"),
                                "description": tool.get("description", ""),
                                "parameters": tool.get("inputSchema", tool.get("parameters", {})),
                            }
                        })
                kwargs["tools"] = cohere_tools

            logger.debug(f"Sending v2 chat request with {len(v2_messages)} messages")
            if tools:
                logger.debug(f"Tools: {[t.get('function', {}).get('name') for t in kwargs.get('tools', [])]}")

            response = self.client.chat(**kwargs)

            # Debug logging
            logger.info(f"Cohere response type: {type(response).__name__}")
            logger.info(f"Cohere finish_reason: {getattr(response, 'finish_reason', 'N/A')}")

            # Extract response data from v2 format
            result: dict[str, Any] = {
                "message": "",
                "tool_calls": [],
                "finish_reason": "COMPLETE",
            }

            # v2 API: response.message.content is a list of content blocks
            if hasattr(response, "message") and response.message:
                msg = response.message

                # Extract text content
                if hasattr(msg, "content") and msg.content:
                    text_parts = []
                    for block in msg.content:
                        if hasattr(block, "text") and block.text:
                            text_parts.append(block.text)
                    result["message"] = "\n".join(text_parts)

                # Extract tool calls
                if hasattr(msg, "tool_calls") and msg.tool_calls:
                    result["finish_reason"] = "TOOL_CALL"
                    for i, tc in enumerate(msg.tool_calls):
                        tool_call_data = {
                            "id": getattr(tc, "id", f"call_{i}"),
                            "name": getattr(tc, "function", tc).name if hasattr(getattr(tc, "function", tc), "name") else str(tc),
                            "arguments": {},
                        }
                        # Extract arguments
                        func = getattr(tc, "function", None)
                        if func and hasattr(func, "arguments"):
                            import json
                            try:
                                if isinstance(func.arguments, str):
                                    tool_call_data["arguments"] = json.loads(func.arguments)
                                else:
                                    tool_call_data["arguments"] = func.arguments or {}
                            except (json.JSONDecodeError, TypeError):
                                tool_call_data["arguments"] = {}
                        elif hasattr(tc, "parameters") and tc.parameters:
                            tool_call_data["arguments"] = tc.parameters

                        result["tool_calls"].append(tool_call_data)

            logger.debug(
                f"Response: finish_reason={result['finish_reason']}, "
                f"tool_calls={len(result['tool_calls'])}, text_length={len(result['message'])}"
            )

            return result

        except Exception as e:
            error_msg = str(e)
            logger.error(f"Cohere API error: {error_msg}")
            logger.error(f"Error type: {type(e).__name__}")

            if "unauthorized" in error_msg.lower() or "invalid api key" in error_msg.lower():
                raise CohereClientError(
                    "Invalid API key. Please check your COHERE_API_KEY."
                )
            elif "too many requests" in error_msg.lower() or "rate limit" in error_msg.lower():
                raise CohereClientError(
                    "Rate limit exceeded. Please wait a moment and try again."
                )
            elif "timeout" in error_msg.lower():
                raise CohereClientError(
                    "Request timed out. Please try again."
                )
            else:
                raise CohereClientError(f"Failed to get response from AI: {error_msg}")


# Singleton instance - lazy initialization
_client: Optional[CohereClient] = None


def get_cohere_client() -> CohereClient:
    """Get the singleton CohereClient instance.

    Returns:
        CohereClient: The shared client instance

    Raises:
        CohereConfigurationError: If not properly configured
    """
    global _client
    if _client is None:
        _client = CohereClient()
    return _client
