# API Contract: Chat Endpoint

**Feature**: 005-chat-interface
**Date**: 2026-02-09
**Status**: Draft (Backend implementation pending)

## Overview

This document defines the API contract between the frontend chat interface and the backend chat endpoint. The frontend consumes this API; the backend must implement it.

---

## Base URL

```
{BACKEND_URL}/api
```

---

## Authentication

All endpoints require JWT authentication via Better Auth.

**Header**:
```
Authorization: Bearer <jwt_token>
```

**Errors**:
- `401 Unauthorized`: Missing or invalid token
- `403 Forbidden`: Token valid but user not authorized

---

## Endpoints

### POST /api/{user_id}/chat

Send a message and receive an AI assistant response.

#### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `user_id` | string | Yes | Authenticated user's ID (must match JWT) |

#### Request Body

```json
{
  "message": "string",
  "conversation_id": "string | null"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `message` | string | Yes | User's message content (1-10,000 chars) |
| `conversation_id` | string | No | Existing conversation ID to continue |

#### Response (200 OK)

```json
{
  "response": "string",
  "conversation_id": "string",
  "messages": [
    {
      "id": "string",
      "role": "user | assistant",
      "content": "string",
      "timestamp": "string (ISO 8601)"
    }
  ],
  "tool_calls": [
    {
      "name": "string",
      "status": "success | error",
      "result": "string | null"
    }
  ]
}
```

| Field | Type | Description |
|-------|------|-------------|
| `response` | string | Assistant's response text |
| `conversation_id` | string | Conversation ID (new or existing) |
| `messages` | Message[] | Full conversation history |
| `tool_calls` | ToolCall[] | MCP tools invoked (for observability) |

#### Error Responses

**400 Bad Request**
```json
{
  "error": "Invalid message format",
  "code": "INVALID_MESSAGE",
  "details": "Message cannot be empty"
}
```

**401 Unauthorized**
```json
{
  "error": "Authentication required",
  "code": "UNAUTHORIZED",
  "details": "Missing or invalid JWT token"
}
```

**403 Forbidden**
```json
{
  "error": "Access denied",
  "code": "FORBIDDEN",
  "details": "User ID mismatch with token"
}
```

**404 Not Found**
```json
{
  "error": "Conversation not found",
  "code": "CONVERSATION_NOT_FOUND",
  "details": "The specified conversation_id does not exist"
}
```

**500 Internal Server Error**
```json
{
  "error": "Agent processing failed",
  "code": "AGENT_ERROR",
  "details": "The AI agent encountered an error"
}
```

---

### GET /api/{user_id}/chat/{conversation_id}

Retrieve an existing conversation's message history.

#### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `user_id` | string | Yes | Authenticated user's ID |
| `conversation_id` | string | Yes | Conversation to retrieve |

#### Response (200 OK)

```json
{
  "conversation": {
    "id": "string",
    "user_id": "string",
    "messages": [
      {
        "id": "string",
        "role": "user | assistant",
        "content": "string",
        "timestamp": "string (ISO 8601)"
      }
    ],
    "created_at": "string (ISO 8601)",
    "updated_at": "string (ISO 8601)"
  }
}
```

#### Error Responses

**401 Unauthorized**: Missing or invalid token
**403 Forbidden**: Conversation belongs to different user
**404 Not Found**: Conversation does not exist

---

## Example Flows

### New Conversation

**Request**:
```http
POST /api/user_123/chat
Authorization: Bearer eyJ...
Content-Type: application/json

{
  "message": "Add a task to buy groceries"
}
```

**Response**:
```json
{
  "response": "I've added a new task 'Buy groceries' to your list. Is there anything else you'd like to add?",
  "conversation_id": "conv_abc123",
  "messages": [
    {
      "id": "msg_1",
      "role": "user",
      "content": "Add a task to buy groceries",
      "timestamp": "2026-02-09T10:30:00Z"
    },
    {
      "id": "msg_2",
      "role": "assistant",
      "content": "I've added a new task 'Buy groceries' to your list. Is there anything else you'd like to add?",
      "timestamp": "2026-02-09T10:30:01Z"
    }
  ],
  "tool_calls": [
    {
      "name": "create_task",
      "status": "success",
      "result": "Created task: Buy groceries"
    }
  ]
}
```

### Continue Conversation

**Request**:
```http
POST /api/user_123/chat
Authorization: Bearer eyJ...
Content-Type: application/json

{
  "message": "Show me all my tasks",
  "conversation_id": "conv_abc123"
}
```

**Response**:
```json
{
  "response": "Here are your current tasks:\n\n1. Buy groceries (pending)\n2. Call dentist (completed)\n\nWould you like to mark any as complete or add new ones?",
  "conversation_id": "conv_abc123",
  "messages": [
    // ... previous messages ...
    {
      "id": "msg_3",
      "role": "user",
      "content": "Show me all my tasks",
      "timestamp": "2026-02-09T10:31:00Z"
    },
    {
      "id": "msg_4",
      "role": "assistant",
      "content": "Here are your current tasks:\n\n1. Buy groceries (pending)\n2. Call dentist (completed)\n\nWould you like to mark any as complete or add new ones?",
      "timestamp": "2026-02-09T10:31:02Z"
    }
  ],
  "tool_calls": [
    {
      "name": "list_tasks",
      "status": "success",
      "result": "Retrieved 2 tasks"
    }
  ]
}
```

---

## Frontend Implementation Notes

1. **Token Attachment**: Use Better Auth's session to get JWT token
2. **Error Handling**: Display user-friendly error messages based on error codes
3. **Retry Logic**: On 5xx errors, offer retry; on 4xx, show error and clear
4. **Conversation ID**: Store in localStorage after first successful response
5. **Optimistic Updates**: Show user message immediately; update on response
