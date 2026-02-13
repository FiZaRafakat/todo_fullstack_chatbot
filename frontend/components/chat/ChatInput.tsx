'use client';

import { useState, useCallback, KeyboardEvent, ChangeEvent } from 'react';
import { ChatInputProps, DEFAULT_INPUT_PLACEHOLDER, MAX_MESSAGE_LENGTH } from '@/lib/types';
import { cn } from '@/lib/utils';
import { Send } from 'lucide-react';
import { Button } from '@/components/ui/button';

export function ChatInput({
  onSend,
  disabled,
  placeholder = DEFAULT_INPUT_PLACEHOLDER,
}: ChatInputProps) {
  const [value, setValue] = useState('');

  const isNearLimit = value.length > MAX_MESSAGE_LENGTH * 0.9;
  const isOverLimit = value.length > MAX_MESSAGE_LENGTH;
  const canSend = value.trim().length > 0 && !disabled && !isOverLimit;

  const handleSubmit = useCallback(() => {
    if (canSend) {
      onSend(value.trim());
      setValue('');
    }
  }, [canSend, onSend, value]);

  const handleKeyDown = useCallback(
    (e: KeyboardEvent<HTMLTextAreaElement>) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        handleSubmit();
      }
    },
    [handleSubmit]
  );

  const handleChange = useCallback((e: ChangeEvent<HTMLTextAreaElement>) => {
    setValue(e.target.value);
  }, []);

  return (
    <div className="border-t border-border bg-card/80 backdrop-blur-sm p-4">
      <div className="flex items-end gap-3 max-w-3xl mx-auto">
        <div className="flex-1 relative">
          <textarea
            value={value}
            onChange={handleChange}
            onKeyDown={handleKeyDown}
            placeholder={placeholder}
            disabled={disabled}
            rows={1}
            className={cn(
              'w-full resize-none rounded-xl border border-input bg-background px-4 py-3 pr-12',
              'text-sm placeholder:text-muted-foreground text-foreground',
              'focus:border-primary focus:outline-none focus:ring-2 focus:ring-ring/20',
              'disabled:bg-muted disabled:text-muted-foreground disabled:cursor-not-allowed',
              'transition-colors duration-200',
              'min-h-[48px] max-h-[200px]',
              isOverLimit && 'border-destructive focus:border-destructive focus:ring-destructive/20'
            )}
            style={{
              height: 'auto',
              minHeight: '48px',
            }}
            onInput={(e) => {
              const target = e.target as HTMLTextAreaElement;
              target.style.height = 'auto';
              target.style.height = `${Math.min(target.scrollHeight, 200)}px`;
            }}
          />
          {isNearLimit && (
            <span
              className={cn(
                'absolute right-3 bottom-2 text-xs',
                isOverLimit ? 'text-destructive' : 'text-yellow-500'
              )}
            >
              {value.length}/{MAX_MESSAGE_LENGTH}
            </span>
          )}
        </div>
        <Button
          onClick={handleSubmit}
          disabled={!canSend}
          size="icon"
          className="h-12 w-12 rounded-xl gradient-accent text-white border-0"
        >
          <Send className="h-5 w-5" />
        </Button>
      </div>
    </div>
  );
}
