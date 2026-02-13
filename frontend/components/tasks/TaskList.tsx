"use client";

import { motion, AnimatePresence } from "framer-motion";
import type { Task } from "@/lib/types";
import { TaskCard } from "./TaskCard";
import { EmptyState } from "./EmptyState";

interface TaskListProps {
  tasks: Task[];
  loading: boolean;
  onToggle: (id: string, completed: boolean) => void;
  onEdit: (task: Task) => void;
  onDelete: (id: string) => void;
  onCreate: () => void;
  onReorder?: (taskIds: string[]) => void;
}

function TaskSkeleton({ index }: { index: number }) {
  return (
    <motion.div
      className="rounded-lg border border-border p-4"
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: index * 0.1 }}
    >
      <div className="flex items-start gap-3">
        <div className="h-4 w-4 rounded bg-muted mt-1 animate-shimmer bg-[length:200%_100%] bg-gradient-to-r from-muted via-muted-foreground/10 to-muted" />
        <div className="flex-1 space-y-2">
          <div className="h-4 rounded bg-muted w-3/4 animate-shimmer bg-[length:200%_100%] bg-gradient-to-r from-muted via-muted-foreground/10 to-muted" />
          <div className="h-3 rounded bg-muted w-1/2 animate-shimmer bg-[length:200%_100%] bg-gradient-to-r from-muted via-muted-foreground/10 to-muted" />
        </div>
      </div>
    </motion.div>
  );
}

export function TaskList({
  tasks,
  loading,
  onToggle,
  onEdit,
  onDelete,
  onCreate,
  onReorder,
}: TaskListProps) {
  if (loading) {
    return (
      <div className="space-y-3">
        <TaskSkeleton index={0} />
        <TaskSkeleton index={1} />
        <TaskSkeleton index={2} />
      </div>
    );
  }

  if (tasks.length === 0) {
    return <EmptyState onCreate={onCreate} />;
  }

  return (
    <div className="space-y-3">
      <AnimatePresence mode="popLayout">
        {tasks.map((task) => (
          <motion.div
            key={task.id}
            layout
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, x: -100 }}
            transition={{ duration: 0.25 }}
          >
            <TaskCard
              task={task}
              onToggle={onToggle}
              onEdit={onEdit}
              onDelete={onDelete}
            />
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  );
}
