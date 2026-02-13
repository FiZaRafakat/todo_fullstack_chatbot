"use client";

import { motion } from "framer-motion";
import { X, Target } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Checkbox } from "@/components/ui/checkbox";
import { CountdownBadge } from "./CountdownBadge";
import { cn } from "@/lib/utils";
import type { Task } from "@/lib/types";

interface FocusModeProps {
  task: Task;
  onToggle: (id: string, completed: boolean) => void;
  onClose: () => void;
}

export function FocusMode({ task, onToggle, onClose }: FocusModeProps) {
  return (
    <motion.div
      className="fixed inset-0 bg-background/95 backdrop-blur-sm z-50 flex items-center justify-center p-4"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.2 }}
    >
      <motion.div
        className="max-w-md w-full"
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        exit={{ opacity: 0, scale: 0.9 }}
        transition={{ duration: 0.25, ease: [0.22, 1, 0.36, 1] }}
      >
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center gap-2 text-primary">
            <Target className="h-5 w-5" />
            <span className="text-sm font-medium">Focus Mode</span>
          </div>
          <Button variant="ghost" size="icon" onClick={onClose} className="h-8 w-8">
            <X className="h-4 w-4" />
          </Button>
        </div>

        {/* Task Card */}
        <Card className="p-8 text-center space-y-6">
          <div className="flex justify-center">
            <Checkbox
              checked={task.completed}
              onCheckedChange={(checked) => onToggle(task.id, checked as boolean)}
              className="h-8 w-8"
            />
          </div>

          <div>
            <h2
              className={cn(
                "text-2xl font-semibold text-foreground",
                task.completed && "line-through opacity-60"
              )}
            >
              {task.title}
            </h2>
            {task.description && (
              <p className="text-muted-foreground mt-3 text-base">
                {task.description}
              </p>
            )}
          </div>

          {/* Meta info */}
          <div className="flex items-center justify-center gap-3">
            {task.due_date && <CountdownBadge dueDate={task.due_date} />}
            <span
              className={cn(
                "text-xs font-medium px-2 py-1 rounded",
                task.priority === "high" && "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400",
                task.priority === "medium" && "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400",
                task.priority === "low" && "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400"
              )}
            >
              {task.priority} priority
            </span>
          </div>

          {task.completed && (
            <p className="text-green-600 dark:text-green-400 font-medium">
              Well done! Task completed.
            </p>
          )}
        </Card>

        <p className="text-center text-xs text-muted-foreground mt-6">
          Press <kbd className="bg-muted px-1.5 py-0.5 rounded text-xs">Esc</kbd> to exit focus mode
        </p>
      </motion.div>
    </motion.div>
  );
}
