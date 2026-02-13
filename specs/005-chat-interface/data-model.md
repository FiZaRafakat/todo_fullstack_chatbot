# Data Model: Chat Interface (Frontend)

**Feature**: 005-chat-interface
**Date**: 2026-02-09
**Status**: Complete

## Overview

Frontend TypeScript types for the chat interface. These types define the shape of data flowing between components and the API client.

---

## Core Entities

### Message

Represents a single chat message in the conversation.

```typescript
/**
 * Message role indicating sender
 */
export type MessageRole = 'user' | 'assistant';

/**
 * Single chat message
 */
export interface Message {
  /** Unique message identifier */
  id: string;

  /** Sender role */
  role: MessageRole;

  /** Message text content */
  content: string;

  /** ISO 8601 timestamp */
  timestamp: string;
}
```

**Validation Rules**:
- `id`: Non-empty string (UUID format from backend)
- `role`: Must be 'user' or 'assistant'
- `content`: Non-empty string; max 10,000 characters for user messages
- `timestamp`: Valid ISO 8601 datetime string

---

### Conversation

Represents a chat session containing multiple messages.

```typescript
/**
 * Chat conversation session
 */
export interface Conversation {
  /** Unique conversation identifier */
  id: string;

  /** User who owns this conversation */
  user_id: string;

  /** Ordered list of messages (oldest first) */
  messages: Message[];

  /** ISO 8601 creation timestamp */
  created_at: string;

  /** ISO 8601 last update timestamp */
  updated_at: string;
}
```

**Validation Rules**:
- `id`: Non-empty string (UUID format)
- `user_id`: Non-empty string (matches authenticated user)
- `messages`: Array of Message objects (may be empty for new conversations)
- `created_at`, `updated_at`: Valid ISO 8601 datetime strings

---

## API Types

### Request Types

```typescript
/**
 * Request payload for sending a chat message
 */
export interface SendMessageRequest {
  /** User's message content */
  message: string;

  /** Optional conversation ID for continuity */
  conversation_id?: string;
}
```

**Validation Rules**:
- `message`: Non-empty string; 1-10,000 characters
- `conversation_id`: Optional; if provided, must be valid UUID

---

### Response Types

```typescript
/**
 * Response from sending a chat message
 */
export interface ChatResponse {
  /** Assistant's response text */
  response: string;

  /** Conversation ID (new or existing) */
  conversation_id: string;

  /** Updated message list including new messages */
  messages: Message[];

  /** Tool calls made by the agent (for debugging/observability) */
  tool_calls?: ToolCall[];
}

/**
 * Tool call information for observability
 */
export interface ToolCall {
  /** Tool name that was invoked */
  name: string;

  /** Tool execution status */
  status: 'success' | 'error';

  /** Brief result summary */
  result?: string;
}
```

```typescript
/**
 * Response for fetching conversation history
 */
export interface ConversationResponse {
  /** The conversation data */
  conversation: Conversation;
}
```

```typescript
/**
 * Error response from chat API
 */
export interface ChatErrorResponse {
  /** Error message */
  error: string;

  /** Error code for programmatic handling */
  code: string;

  /** Additional context */
  details?: string;
}
```

---

## Component Props Types

```typescript
/**
 * Props for ChatContainer component
 */
export interface ChatContainerProps {
  /** Authenticated user's ID */
  userId: string;
}

/**
 * Props for ChatMessage component
 */
export interface ChatMessageProps {
  /** The message to display */
  message: Message;
}

/**
 * Props for ChatMessages component
 */
export interface ChatMessagesProps {
  /** List of messages to display */
  messages: Message[];

  /** Whether currently loading a response */
  isLoading: boolean;
}

/**
 * Props for ChatInput component
 */
export interface ChatInputProps {
  /** Callback when user submits a message */
  onSend: (content: string) => void;

  /** Whether input should be disabled */
  disabled: boolean;

  /** Placeholder text */
  placeholder?: string;
}

/**
 * Props for EmptyState component
 */
export interface EmptyStateProps {
  /** Callback for suggested prompts */
  onSuggestedPrompt?: (prompt: string) => void;
}

/**
 * Props for ErrorDisplay component
 */
export interface ErrorDisplayProps {
  /** Error message to show */
  error: string;

  /** Callback for retry button */
  onRetry: () => void;

  /** Callback for dismiss button */
  onDismiss: () => void;
}
```

---

## Hook Types

```typescript
/**
 * Return type for useChat hook
 */
export interface UseChatReturn {
  /** Current conversation messages */
  messages: Message[];

  /** Whether waiting for API response */
  isLoading: boolean;

  /** Current error message, if any */
  error: string | null;

  /** Send a new message */
  sendMessage: (content: string) => Promise<void>;

  /** Retry the last failed message */
  retry: () => Promise<void>;

  /** Clear the current error */
  clearError: () => void;

  /** Current conversation ID */
  conversationId: string | null;
}
```

---

## Type Guards

```typescript
/**
 * Type guard for Message
 */
export function isMessage(obj: unknown): obj is Message {
  return (
    typeof obj === 'object' &&
    obj !== null &&
    'id' in obj &&
    'role' in obj &&
    'content' in obj &&
    'timestamp' in obj &&
    (obj.role === 'user' || obj.role === 'assistant')
  );
}

/**
 * Type guard for ChatResponse
 */
export function isChatResponse(obj: unknown): obj is ChatResponse {
  return (
    typeof obj === 'object' &&
    obj !== null &&
    'response' in obj &&
    'conversation_id' in obj &&
    'messages' in obj &&
    Array.isArray((obj as ChatResponse).messages)
  );
}

/**
 * Type guard for ChatErrorResponse
 */
export function isChatErrorResponse(obj: unknown): obj is ChatErrorResponse {
  return (
    typeof obj === 'object' &&
    obj !== null &&
    'error' in obj &&
    'code' in obj
  );
}
```

---

## Constants

```typescript
/**
 * Maximum message length for user input
 */
export const MAX_MESSAGE_LENGTH = 10_000;

/**
 * LocalStorage key for conversation ID
 */
export const CONVERSATION_STORAGE_KEY = 'chat_conversation_id';

/**
 * Default placeholder for chat input
 */
export const DEFAULT_INPUT_PLACEHOLDER = 'Type a message to manage your todos...';
```
