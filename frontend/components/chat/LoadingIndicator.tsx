'use client';

import { cn } from '@/lib/utils';
import { Bot } from 'lucide-react';

export function LoadingIndicator() {
  return (
    <div className="flex w-full mb-4 justify-start gap-3">
      <div className="flex-shrink-0 h-8 w-8 rounded-full bg-muted flex items-center justify-center">
        <Bot className="h-4 w-4 text-muted-foreground" />
      </div>
      <div className="bg-muted text-foreground rounded-2xl rounded-bl-sm px-4 py-3 shadow-sm">
        <div className="flex items-center gap-1">
          <TypingDot delay={0} />
          <TypingDot delay={150} />
          <TypingDot delay={300} />
        </div>
      </div>
    </div>
  );
}

interface TypingDotProps {
  delay: number;
}

function TypingDot({ delay }: TypingDotProps) {
  return (
    <span
      className={cn(
        'w-2 h-2 bg-muted-foreground/50 rounded-full',
        'animate-bounce'
      )}
      style={{
        animationDelay: `${delay}ms`,
        animationDuration: '600ms',
      }}
    />
  );
}
