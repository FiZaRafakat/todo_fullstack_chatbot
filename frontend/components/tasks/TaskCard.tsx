"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Pencil, Trash2, GripVertical } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { CountdownBadge } from "./CountdownBadge";
import { cn } from "@/lib/utils";
import type { Task } from "@/lib/types";

const priorityColors: Record<string, string> = {
  high: "border-l-red-500",
  medium: "border-l-yellow-500",
  low: "border-l-green-500",
};

const priorityLabels: Record<string, string> = {
  high: "High",
  medium: "Med",
  low: "Low",
};

interface TaskCardProps {
  task: Task;
  onToggle: (id: string, completed: boolean) => void;
  onEdit: (task: Task) => void;
  onDelete: (id: string) => void;
  dragHandleProps?: Record<string, any>;
}

export function TaskCard({ task, onToggle, onEdit, onDelete, dragHandleProps }: TaskCardProps) {
  const [isDeleting, setIsDeleting] = useState(false);
  const [justCompleted, setJustCompleted] = useState(false);

  const handleDelete = async () => {
    setIsDeleting(true);
    await onDelete(task.id);
    setIsDeleting(false);
  };

  const handleToggle = (checked: boolean) => {
    if (checked) {
      setJustCompleted(true);
      setTimeout(() => setJustCompleted(false), 600);
    }
    onToggle(task.id, checked);
  };

  return (
    <motion.div whileHover={{ scale: 1.01 }} transition={{ duration: 0.15 }}>
      <Card
        className={cn(
          "p-4 transition-all border-l-4 hover:shadow-md",
          priorityColors[task.priority] || "border-l-border",
          task.completed && "opacity-60",
          justCompleted && "ring-2 ring-green-500/30"
        )}
      >
        <div className="flex items-start gap-3">
          {/* Drag Handle */}
          {dragHandleProps && (
            <div
              {...dragHandleProps}
              className="cursor-grab active:cursor-grabbing mt-1 text-muted-foreground hover:text-foreground"
            >
              <GripVertical className="h-4 w-4" />
            </div>
          )}

          {/* Checkbox */}
          <motion.div
            animate={justCompleted ? { scale: [1, 1.3, 1] } : {}}
            transition={{ duration: 0.3 }}
          >
            <Checkbox
              checked={task.completed}
              onCheckedChange={(checked) => handleToggle(checked as boolean)}
              className="mt-1"
            />
          </motion.div>

          {/* Content */}
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <h3
                className={cn(
                  "font-medium truncate text-foreground",
                  task.completed && "line-through"
                )}
              >
                {task.title}
              </h3>
              {/* Priority badge */}
              <span
                className={cn(
                  "text-xs font-medium px-1.5 py-0.5 rounded",
                  task.priority === "high" && "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400",
                  task.priority === "medium" && "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400",
                  task.priority === "low" && "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400"
                )}
              >
                {priorityLabels[task.priority] || "Med"}
              </span>
              {/* Due date badge */}
              {task.due_date && <CountdownBadge dueDate={task.due_date} />}
            </div>
            {task.description && (
              <p
                className={cn(
                  "text-sm mt-1 line-clamp-2 text-muted-foreground",
                  task.completed && "line-through"
                )}
              >
                {task.description}
              </p>
            )}
          </div>

          {/* Actions */}
          <div className="flex items-center gap-1 shrink-0">
            <Button
              variant="ghost"
              size="icon"
              onClick={() => onEdit(task)}
              disabled={isDeleting}
              className="h-8 w-8"
            >
              <Pencil className="h-4 w-4" />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              onClick={handleDelete}
              disabled={isDeleting}
              className="h-8 w-8 text-destructive hover:text-destructive"
            >
              <Trash2 className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </Card>
    </motion.div>
  );
}
