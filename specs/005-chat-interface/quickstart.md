# Quickstart: Chat Interface Development

**Feature**: 005-chat-interface
**Date**: 2026-02-09

## Prerequisites

- Node.js 18+ installed
- Frontend dependencies installed (`cd frontend && npm install`)
- Backend running at `http://localhost:8000` (or mock server)
- Better Auth configured and working

---

## 1. Install Additional Dependencies

```bash
cd frontend

# OpenAI ChatKit (if available) or use existing Tailwind
npm install @openai/chatkit

# If @openai/chatkit unavailable, no additional deps needed
# (use custom components with existing Tailwind CSS)
```

---

## 2. Add Chat Types to lib/types.ts

Add the types from `data-model.md` to your existing types file:

```typescript
// Add to frontend/lib/types.ts

export type MessageRole = 'user' | 'assistant';

export interface Message {
  id: string;
  role: MessageRole;
  content: string;
  timestamp: string;
}

export interface ChatResponse {
  response: string;
  conversation_id: string;
  messages: Message[];
  tool_calls?: ToolCall[];
}

// ... etc (see data-model.md for complete types)
```

---

## 3. Create Chat API Client

Create `frontend/lib/chat-client.ts`:

```typescript
import { ChatResponse, ConversationResponse } from './types';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function sendMessage(
  userId: string,
  message: string,
  conversationId?: string,
  token?: string
): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE}/api/${userId}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
    },
    body: JSON.stringify({
      message,
      conversation_id: conversationId,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.error || 'Failed to send message');
  }

  return response.json();
}

export async function getConversation(
  userId: string,
  conversationId: string,
  token?: string
): Promise<ConversationResponse> {
  const response = await fetch(
    `${API_BASE}/api/${userId}/chat/${conversationId}`,
    {
      headers: {
        'Authorization': `Bearer ${token}`,
      },
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.error || 'Failed to fetch conversation');
  }

  return response.json();
}
```

---

## 4. Create useChat Hook

Create `frontend/hooks/useChat.ts`:

```typescript
'use client';

import { useState, useCallback, useEffect } from 'react';
import { Message, UseChatReturn } from '@/lib/types';
import { sendMessage as apiSendMessage, getConversation } from '@/lib/chat-client';

const CONVERSATION_KEY = 'chat_conversation_id';

export function useChat(userId: string, token?: string): UseChatReturn {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [lastMessage, setLastMessage] = useState<string | null>(null);

  // Load conversation on mount
  useEffect(() => {
    const storedId = localStorage.getItem(CONVERSATION_KEY);
    if (storedId && token) {
      setConversationId(storedId);
      loadConversation(storedId);
    }
  }, [token]);

  const loadConversation = async (convId: string) => {
    try {
      const response = await getConversation(userId, convId, token);
      setMessages(response.conversation.messages);
    } catch (err) {
      // Conversation may not exist anymore
      localStorage.removeItem(CONVERSATION_KEY);
      setConversationId(null);
    }
  };

  const sendMessage = useCallback(async (content: string) => {
    setIsLoading(true);
    setError(null);
    setLastMessage(content);

    // Optimistic update
    const tempMessage: Message = {
      id: `temp_${Date.now()}`,
      role: 'user',
      content,
      timestamp: new Date().toISOString(),
    };
    setMessages(prev => [...prev, tempMessage]);

    try {
      const response = await apiSendMessage(
        userId,
        content,
        conversationId || undefined,
        token
      );

      // Update with real messages from server
      setMessages(response.messages);
      setConversationId(response.conversation_id);
      localStorage.setItem(CONVERSATION_KEY, response.conversation_id);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to send message');
      // Remove optimistic message on error
      setMessages(prev => prev.filter(m => m.id !== tempMessage.id));
    } finally {
      setIsLoading(false);
    }
  }, [userId, conversationId, token]);

  const retry = useCallback(async () => {
    if (lastMessage) {
      await sendMessage(lastMessage);
    }
  }, [lastMessage, sendMessage]);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    messages,
    isLoading,
    error,
    sendMessage,
    retry,
    clearError,
    conversationId,
  };
}
```

---

## 5. Create Chat Page

Create `frontend/app/chat/page.tsx`:

```typescript
'use client';

import { useSession } from '@/lib/auth-client';
import { redirect } from 'next/navigation';
import { ChatContainer } from '@/components/chat/ChatContainer';
import { LoadingState } from '@/components/LoadingState';

export default function ChatPage() {
  const { data: session, status } = useSession();

  if (status === 'loading') {
    return <LoadingState />;
  }

  if (!session) {
    redirect('/signin');
  }

  return <ChatContainer userId={session.user.id} />;
}
```

---

## 6. Create Chat Components

See `components/chat/` directory structure in plan.md. Example ChatMessage:

```typescript
// frontend/components/chat/ChatMessage.tsx
import { Message } from '@/lib/types';
import { cn } from '@/lib/utils';

interface ChatMessageProps {
  message: Message;
}

export function ChatMessage({ message }: ChatMessageProps) {
  const isUser = message.role === 'user';

  return (
    <div className={cn(
      'flex w-full mb-4',
      isUser ? 'justify-end' : 'justify-start'
    )}>
      <div className={cn(
        'max-w-[80%] px-4 py-2 rounded-2xl',
        isUser
          ? 'bg-blue-600 text-white rounded-br-sm'
          : 'bg-gray-100 text-gray-900 rounded-bl-sm'
      )}>
        <p className="whitespace-pre-wrap">{message.content}</p>
        <span className={cn(
          'text-xs mt-1 block',
          isUser ? 'text-blue-200' : 'text-gray-500'
        )}>
          {new Date(message.timestamp).toLocaleTimeString()}
        </span>
      </div>
    </div>
  );
}
```

---

## 7. Run Development Server

```bash
cd frontend
npm run dev
```

Visit `http://localhost:3000/chat` to test.

---

## 8. Mock Backend (Optional)

If backend not ready, create a mock handler for development:

```typescript
// In chat-client.ts, add mock mode
const MOCK_MODE = process.env.NEXT_PUBLIC_MOCK_API === 'true';

export async function sendMessage(...): Promise<ChatResponse> {
  if (MOCK_MODE) {
    return mockSendMessage(message, conversationId);
  }
  // ... real implementation
}

function mockSendMessage(message: string, conversationId?: string): ChatResponse {
  const now = new Date().toISOString();
  return {
    response: `Mock response to: "${message}"`,
    conversation_id: conversationId || `mock_conv_${Date.now()}`,
    messages: [
      { id: '1', role: 'user', content: message, timestamp: now },
      { id: '2', role: 'assistant', content: `Mock response to: "${message}"`, timestamp: now },
    ],
  };
}
```

---

## Verification Checklist

- [ ] `/chat` route loads without errors
- [ ] Unauthenticated users redirected to `/signin`
- [ ] Messages display with correct styling
- [ ] Loading indicator shows during API call
- [ ] Error messages display on failure
- [ ] Conversation persists after page refresh
