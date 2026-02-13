'use client';

import { motion } from 'framer-motion';
import { EmptyStateProps } from '@/lib/types';
import { MessageSquare, ListTodo, CheckCircle, Trash2 } from 'lucide-react';

const SUGGESTED_PROMPTS = [
  { text: 'Show me all my tasks', icon: ListTodo },
  { text: 'Add a task to buy groceries', icon: MessageSquare },
  { text: 'Mark my first task as complete', icon: CheckCircle },
  { text: 'Delete completed tasks', icon: Trash2 },
];

export function EmptyState({ onSuggestedPrompt }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center h-full px-4 py-8">
      <div className="max-w-md text-center">
        <motion.div
          className="mx-auto w-16 h-16 bg-primary/10 rounded-full flex items-center justify-center mb-6"
          initial={{ opacity: 0, scale: 0.5 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
        >
          <MessageSquare className="w-8 h-8 text-primary" />
        </motion.div>

        <motion.h2
          className="text-2xl font-semibold text-foreground mb-2"
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.1 }}
        >
          Welcome to Task Assistant
        </motion.h2>
        <motion.p
          className="text-muted-foreground mb-8"
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.2 }}
        >
          I can help you manage your tasks using natural language. Try one of the suggestions below or type your own message.
        </motion.p>

        <div className="space-y-3">
          <motion.p
            className="text-sm font-medium text-muted-foreground uppercase tracking-wide"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.3, delay: 0.3 }}
          >
            Try saying...
          </motion.p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {SUGGESTED_PROMPTS.map((prompt, index) => {
              const Icon = prompt.icon;
              return (
                <motion.button
                  key={prompt.text}
                  onClick={() => onSuggestedPrompt?.(prompt.text)}
                  className="flex items-center gap-3 px-4 py-3 bg-card border border-border rounded-xl text-left hover:border-primary/50 hover:bg-primary/5 transition-colors duration-200 group"
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.3, delay: 0.35 + index * 0.1 }}
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                >
                  <Icon className="w-5 h-5 text-muted-foreground group-hover:text-primary flex-shrink-0" />
                  <span className="text-sm text-foreground">
                    {prompt.text}
                  </span>
                </motion.button>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
