'use client';

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { MessageSquare, ListTodo, LogOut } from 'lucide-react';
import { ChatContainerProps } from '@/lib/types';
import { useChat } from '@/hooks/useChat';
import { signOut, authClient } from '@/lib/auth';
import { Button } from '@/components/ui/button';
import { ThemeToggle } from '@/components/theme/ThemeToggle';
import { ChatMessages } from './ChatMessages';
import { ChatInput } from './ChatInput';
import { EmptyState } from './EmptyState';
import { ErrorDisplay } from './ErrorDisplay';

export function ChatContainer({ userId }: ChatContainerProps) {
  const router = useRouter();
  const token = authClient.getToken() || undefined;

  const {
    messages,
    isLoading,
    error,
    sendMessage,
    retry,
    clearError,
  } = useChat(userId, token);

  const hasMessages = messages.length > 0;

  const handleLogout = async () => {
    await signOut();
    router.push('/signin');
  };

  return (
    <div className="flex flex-col h-full bg-background">
      {/* Header */}
      <div className="border-b border-border px-4 py-3 bg-card/80 backdrop-blur-sm">
        <div className="max-w-3xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <div className="p-1.5 bg-primary/10 rounded-full">
                <MessageSquare className="h-5 w-5 text-primary" />
              </div>
              <span className="font-semibold text-lg text-foreground">Task Assistant</span>
            </div>
            <nav className="hidden sm:flex items-center gap-2 ml-4">
              <Link href="/tasks">
                <Button variant="ghost" size="sm" className="text-muted-foreground hover:text-foreground">
                  <ListTodo className="h-4 w-4 mr-1.5" />
                  Tasks
                </Button>
              </Link>
            </nav>
          </div>
          <div className="flex items-center gap-1">
            <ThemeToggle />
            <Button variant="ghost" size="sm" onClick={handleLogout}>
              <LogOut className="h-4 w-4 mr-1.5" />
              <span className="hidden sm:inline">Logout</span>
            </Button>
          </div>
        </div>
      </div>

      {/* Messages area */}
      <div className="flex-1 overflow-hidden">
        {hasMessages || isLoading ? (
          <ChatMessages messages={messages} isLoading={isLoading} />
        ) : (
          <EmptyState onSuggestedPrompt={sendMessage} />
        )}
      </div>

      {/* Error display */}
      {error && (
        <ErrorDisplay
          error={error}
          onRetry={retry}
          onDismiss={clearError}
        />
      )}

      {/* Input area */}
      <ChatInput
        onSend={sendMessage}
        disabled={isLoading}
      />
    </div>
  );
}
