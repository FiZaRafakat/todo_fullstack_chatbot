'use client';

import { useState, useCallback, useEffect } from 'react';
import { Message, UseChatReturn, CONVERSATION_STORAGE_KEY } from '@/lib/types';
import { sendMessage as apiSendMessage } from '@/lib/chat-client';

/**
 * Custom hook for managing chat state and API interactions
 */
export function useChat(userId: string, token?: string): UseChatReturn {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [lastMessage, setLastMessage] = useState<string | null>(null);

  // Restore conversation ID on mount (messages are kept in local state per session)
  useEffect(() => {
    const storedId = localStorage.getItem(CONVERSATION_STORAGE_KEY);
    if (storedId) {
      setConversationId(storedId);
    }
  }, [userId, token]);

  /**
   * Send a new message to the chat
   */
  const sendMessage = useCallback(async (content: string) => {
    if (!content.trim()) return;

    setIsLoading(true);
    setError(null);
    setLastMessage(content);

    // Optimistic update - show user message immediately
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

      // Append assistant message to existing messages
      const assistantMessage: Message = {
        id: `msg_${Date.now()}_assistant`,
        role: 'assistant',
        content: response.message,
        timestamp: new Date().toISOString(),
      };
      setMessages(prev => {
        // Replace temp user message with a permanent one and add assistant reply
        const updated = prev.map(m =>
          m.id === tempMessage.id
            ? { ...m, id: `msg_${Date.now()}_user` }
            : m
        );
        return [...updated, assistantMessage];
      });
      setConversationId(response.conversation_id);
      localStorage.setItem(CONVERSATION_STORAGE_KEY, response.conversation_id);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to send message';
      setError(errorMessage);

      // Remove optimistic message on error
      setMessages(prev => prev.filter(m => m.id !== tempMessage.id));

      // Check for auth errors
      const errorWithStatus = err as Error & { status?: number };
      if (errorWithStatus.status === 401) {
        setError('Session expired. Please sign in again.');
      }
    } finally {
      setIsLoading(false);
    }
  }, [userId, conversationId, token]);

  /**
   * Retry the last failed message
   */
  const retry = useCallback(async () => {
    if (lastMessage) {
      await sendMessage(lastMessage);
    }
  }, [lastMessage, sendMessage]);

  /**
   * Clear the current error
   */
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
