"use client";

import Link from "next/link";
import { CheckCircle2, LogOut, MessageSquare, ListTodo } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ThemeToggle } from "@/components/theme/ThemeToggle";

interface HeaderProps {
  onLogout: () => void;
}

export function Header({ onLogout }: HeaderProps) {
  return (
    <header className="border-b border-border px-4 py-3 bg-card/80 backdrop-blur-sm sticky top-0 z-40">
      <div className="max-w-4xl mx-auto flex items-center justify-between">
        {/* Logo and App Name */}
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <div className="rounded-full p-1.5 bg-primary/10">
              <CheckCircle2 className="h-5 w-5 text-primary" />
            </div>
            <span className="font-semibold text-lg">TaskFlow</span>
          </div>

          {/* Navigation */}
          <nav className="flex items-center gap-1 ml-4">
            <Link href="/tasks">
              <Button variant="ghost" size="sm" className="text-muted-foreground hover:text-foreground">
                <ListTodo className="h-4 w-4 mr-1.5" />
                Tasks
              </Button>
            </Link>
            <Link href="/chat">
              <Button variant="ghost" size="sm" className="text-muted-foreground hover:text-foreground">
                <MessageSquare className="h-4 w-4 mr-1.5" />
                AI Chat
              </Button>
            </Link>
          </nav>
        </div>

        {/* Actions */}
        <div className="flex items-center gap-1">
          <ThemeToggle />
          <Button variant="ghost" size="sm" onClick={onLogout}>
            <LogOut className="h-4 w-4 mr-2" />
            Logout
          </Button>
        </div>
      </div>
    </header>
  );
}
