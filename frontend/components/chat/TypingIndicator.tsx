"use client";

import { cn } from "@/lib/utils";

export function TypingIndicator() {
  return (
    <div className="flex items-center gap-1 px-3 py-2">
      <span className="text-xs text-muted-foreground mr-1">AI is thinking</span>
      <span className={cn("w-1.5 h-1.5 bg-primary/60 rounded-full animate-bounce")} style={{ animationDelay: "0ms" }} />
      <span className={cn("w-1.5 h-1.5 bg-primary/60 rounded-full animate-bounce")} style={{ animationDelay: "150ms" }} />
      <span className={cn("w-1.5 h-1.5 bg-primary/60 rounded-full animate-bounce")} style={{ animationDelay: "300ms" }} />
    </div>
  );
}
