"use client";

import { useEffect, useState } from "react";
import { differenceInDays, differenceInHours, isPast, parseISO } from "date-fns";
import { Clock, AlertTriangle } from "lucide-react";
import { cn } from "@/lib/utils";

interface CountdownBadgeProps {
  dueDate: string;
  className?: string;
}

export function CountdownBadge({ dueDate, className }: CountdownBadgeProps) {
  const [label, setLabel] = useState("");
  const [urgency, setUrgency] = useState<"overdue" | "urgent" | "soon" | "normal">("normal");

  useEffect(() => {
    const update = () => {
      const due = parseISO(dueDate);
      const now = new Date();

      if (isPast(due)) {
        const daysOverdue = differenceInDays(now, due);
        setLabel(daysOverdue === 0 ? "Overdue" : `${daysOverdue}d overdue`);
        setUrgency("overdue");
        return;
      }

      const days = differenceInDays(due, now);
      const hours = differenceInHours(due, now);

      if (hours < 24) {
        setLabel(hours <= 1 ? "< 1h left" : `${hours}h left`);
        setUrgency("urgent");
      } else if (days <= 3) {
        setLabel(`${days}d left`);
        setUrgency("soon");
      } else {
        setLabel(`${days}d left`);
        setUrgency("normal");
      }
    };

    update();
    const interval = setInterval(update, 60000);
    return () => clearInterval(interval);
  }, [dueDate]);

  if (!label) return null;

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 text-xs font-medium px-2 py-0.5 rounded-full",
        urgency === "overdue" && "bg-destructive/10 text-destructive animate-pulse",
        urgency === "urgent" && "bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-400",
        urgency === "soon" && "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400",
        urgency === "normal" && "bg-muted text-muted-foreground",
        className
      )}
    >
      {urgency === "overdue" ? (
        <AlertTriangle className="h-3 w-3" />
      ) : (
        <Clock className="h-3 w-3" />
      )}
      {label}
    </span>
  );
}
