"use client";

import { Sparkles, ListTodo, Plus, Trash2, BarChart3 } from "lucide-react";
import { cn } from "@/lib/utils";

interface SuggestionChipsProps {
  onSelect: (text: string) => void;
  className?: string;
}

const suggestions = [
  { text: "Summarize my tasks", icon: BarChart3 },
  { text: "What should I focus on today?", icon: Sparkles },
  { text: "Add a task to prepare for meeting", icon: Plus },
  { text: "Show my overdue tasks", icon: ListTodo },
  { text: "Clean up completed tasks", icon: Trash2 },
];

export function SuggestionChips({ onSelect, className }: SuggestionChipsProps) {
  return (
    <div className={cn("flex flex-wrap gap-2", className)}>
      {suggestions.map((suggestion) => {
        const Icon = suggestion.icon;
        return (
          <button
            key={suggestion.text}
            onClick={() => onSelect(suggestion.text)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-full border border-border bg-card text-muted-foreground hover:text-foreground hover:border-primary/50 hover:bg-primary/5 transition-all"
          >
            <Icon className="h-3 w-3" />
            {suggestion.text}
          </button>
        );
      })}
    </div>
  );
}
