"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

type FilterTab = "all" | "active" | "completed";

interface FilterTabsProps {
  activeTab: FilterTab;
  onTabChange: (tab: FilterTab) => void;
  counts: {
    all: number;
    active: number;
    completed: number;
  };
}

const tabs: { key: FilterTab; label: string }[] = [
  { key: "all", label: "All" },
  { key: "active", label: "Active" },
  { key: "completed", label: "Done" },
];

export function FilterTabs({ activeTab, onTabChange, counts }: FilterTabsProps) {
  return (
    <div className="flex items-center gap-1 p-1 rounded-lg bg-muted/50">
      {tabs.map((tab) => (
        <button
          key={tab.key}
          onClick={() => onTabChange(tab.key)}
          className={cn(
            "relative px-3 py-1.5 text-sm font-medium rounded-md transition-colors",
            activeTab === tab.key
              ? "text-foreground"
              : "text-muted-foreground hover:text-foreground"
          )}
        >
          {activeTab === tab.key && (
            <motion.div
              layoutId="activeTab"
              className="absolute inset-0 bg-background shadow-sm rounded-md"
              transition={{ type: "spring", bounce: 0.2, duration: 0.4 }}
            />
          )}
          <span className="relative z-10">
            {tab.label}
            <span
              className={cn(
                "ml-1.5 text-xs",
                activeTab === tab.key ? "text-foreground/60" : "text-muted-foreground/60"
              )}
            >
              {counts[tab.key]}
            </span>
          </span>
        </button>
      ))}
    </div>
  );
}
