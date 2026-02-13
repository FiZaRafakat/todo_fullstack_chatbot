# Research: Chat Interface (Frontend)

**Feature**: 005-chat-interface
**Date**: 2026-02-09
**Status**: Complete

## Research Questions

### 1. OpenAI ChatKit Integration

**Question**: How to implement OpenAI ChatKit for the chat interface?

**Decision**: Use ChatKit-style custom React components with Tailwind CSS

**Rationale**:
- Constitution mandates "OpenAI ChatKit" for frontend
- ChatKit provides a design pattern/component style rather than requiring a specific npm package
- Custom implementation allows full control over styling and behavior
- Tailwind CSS integration matches existing frontend stack

**Alternatives Considered**:
- Vercel AI SDK `useChat` hook - rejected (different paradigm; streaming-focused)
- Stream Chat React - rejected (third-party dependency; not ChatKit)
- Raw implementation - adopted with ChatKit styling patterns

**Implementation Approach**:
```typescript
// ChatKit-style components to build:
- ChatContainer: Full-height flex container
- ChatMessages: Scrollable message list
- ChatMessage: Role-styled message bubble
- ChatInput: Text input with send button
- LoadingIndicator: Typing animation
- EmptyState: Welcome/guidance view
```

---

### 2. State Management Pattern

**Question**: How to manage chat state (messages, loading, errors)?

**Decision**: Custom `useChat` hook with React useState

**Rationale**:
- Simple feature scope (single conversation)
- No need for global state management
- Keeps state close to usage
- Easy to test and debug

**Alternatives Considered**:
- Redux/Zustand - rejected (overkill for single component tree)
- React Context - rejected (no cross-component sharing needed)
- Server state (React Query) - rejected (chat is request/response, not cached)

**Hook Interface**:
```typescript
interface UseChatReturn {
  messages: Message[];
  isLoading: boolean;
  error: string | null;
  sendMessage: (content: string) => Promise<void>;
  retry: () => Promise<void>;
  clearError: () => void;
}
```

---

### 3. API Client Design

**Question**: How to communicate with backend chat endpoint?

**Decision**: Native fetch with JWT Authorization header

**Rationale**:
- Minimal bundle size (no axios)
- Full control over request/response handling
- Consistent with existing fetch patterns in codebase
- Better Auth provides token access

**Alternatives Considered**:
- Axios - rejected (unnecessary dependency)
- React Query - rejected (chat is fire-and-forget, not cache-worthy)
- WebSocket - rejected (out of scope per spec; not streaming)

**Client Interface**:
```typescript
// chat-client.ts
export async function sendMessage(
  userId: string,
  content: string,
  conversationId?: string
): Promise<ChatResponse>;

export async function getConversation(
  userId: string,
  conversationId: string
): Promise<ConversationResponse>;
```

---

### 4. Authentication Integration

**Question**: How to protect the chat route and attach JWT?

**Decision**: Reuse existing Better Auth patterns from /tasks page

**Rationale**:
- Consistency with existing auth implementation
- Better Auth already configured in frontend
- Session/token handling already solved
- Reduces implementation risk

**Pattern**:
```typescript
// In app/chat/page.tsx
'use client';

import { useSession } from '@/lib/auth-client';
import { redirect } from 'next/navigation';

export default function ChatPage() {
  const { data: session, status } = useSession();

  if (status === 'loading') return <LoadingState />;
  if (!session) redirect('/signin');

  return <ChatContainer userId={session.user.id} />;
}
```

---

### 5. Conversation Persistence

**Question**: How to resume conversations across page loads?

**Decision**: Store conversation_id in localStorage

**Rationale**:
- Simple key-value storage
- Survives page refresh and browser close
- No backend changes needed
- Single conversation per user (per spec)

**Alternatives Considered**:
- Session storage - rejected (clears on tab close)
- URL parameter - rejected (exposes conversation_id)
- Cookie - rejected (unnecessary; not SSR-dependent)

**Implementation**:
```typescript
const CONVERSATION_KEY = 'chat_conversation_id';

function getStoredConversationId(): string | null {
  return localStorage.getItem(CONVERSATION_KEY);
}

function setStoredConversationId(id: string): void {
  localStorage.setItem(CONVERSATION_KEY, id);
}
```

---

### 6. Message Styling

**Question**: How to visually distinguish user vs assistant messages?

**Decision**: Role-based styling with Tailwind CSS

**Rationale**:
- Clear visual hierarchy
- Matches ChatGPT/ChatKit conventions
- Accessible color contrast
- Consistent with existing UI

**Styling Pattern**:
```typescript
// User message: right-aligned, primary color
// Assistant message: left-aligned, secondary color

const messageStyles = {
  user: 'ml-auto bg-blue-600 text-white rounded-2xl rounded-br-sm',
  assistant: 'mr-auto bg-gray-100 text-gray-900 rounded-2xl rounded-bl-sm',
};
```

---

## Summary of Decisions

| Topic | Decision | Confidence |
|-------|----------|------------|
| ChatKit Implementation | Custom components + Tailwind | High |
| State Management | Custom useChat hook | High |
| API Client | Native fetch | High |
| Authentication | Reuse Better Auth patterns | High |
| Conversation Storage | localStorage | High |
| Message Styling | Role-based Tailwind classes | High |

---

## Outstanding Dependencies

1. **Backend Chat Endpoint**: Must implement `POST /api/{user_id}/chat` with:
   - Accept: `{ message: string, conversation_id?: string }`
   - Return: `{ response: string, conversation_id: string, messages: Message[] }`

2. **Better Auth Session**: Must expose `session.user.id` for API calls

3. **OpenAI ChatKit Package**: If official package becomes available, can swap custom components
