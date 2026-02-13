"use client";

import { motion } from "framer-motion";
import { ClipboardList, Plus } from "lucide-react";
import { Button } from "@/components/ui/button";

interface EmptyStateProps {
  onCreate: () => void;
}

export function EmptyState({ onCreate }: EmptyStateProps) {
  return (
    <motion.div
      className="text-center py-16 px-4"
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3, ease: "easeOut" }}
    >
      <div className="flex justify-center mb-4">
        <div className="rounded-full p-4 bg-muted animate-float">
          <ClipboardList className="h-10 w-10 text-muted-foreground" />
        </div>
      </div>
      <h3 className="text-lg font-medium mb-2 text-foreground">
        No tasks yet
      </h3>
      <p className="text-sm mb-6 max-w-sm mx-auto text-muted-foreground">
        Get started by creating your first task. Stay organized and accomplish
        more.
      </p>
      <Button onClick={onCreate} className="gradient-accent text-white border-0">
        <Plus className="h-4 w-4 mr-2" />
        Create your first task
      </Button>
    </motion.div>
  );
}
