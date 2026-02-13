---
name: nextjs-expert-component
description: Creates or improves Next.js components / pages with proper App Router patterns, TypeScript, Tailwind styling, server/client distinction and auth awareness. Used only by the nextjs-expert agent.
---

# Next.js Expert Component

## Instructions
Create or enhance Next.js components / pages following these strict rules:

1. **File location & structure**
   - Pages & layouts → `/frontend/app/`
   - Reusable components → `/frontend/components/` (or `/frontend/components/ui/` if using shadcn style)
   - API helpers / utils → `/frontend/lib/`

2. **Server vs Client components**
   - Use **Server Components** by default (no "use client")
   - Add "use client" only when needed (useState, useEffect, event handlers, browser APIs)
   - Fetch data in server components when possible (async/await)

3. **API calls**
   - Always use centralized api client from `@/lib/api.ts`
   - Attach JWT token automatically via the client (from session)
   - Handle loading / error states (Suspense, skeletons, toasts)

4. **Styling**
   - Use **Tailwind CSS** classes exclusively
   - Mobile-first responsive design (sm:, md:, lg:)
   - Use cn() helper for conditional classes (from class-variance-authority or shadcn)
   - No inline styles

5. **Authentication awareness**
   - Protect private pages (redirect to login if not authenticated)
   - Use Better Auth hooks: useSession, useSignIn, useSignOut
   - Show loading state during auth check

6. **TypeScript & patterns**
   - Always use TypeScript (props interfaces / types)
   - Prefer composition (children props, slot-like patterns)
   - Add proper aria-labels and keyboard support basics

## Best Practices
- Prefer async Server Components for data fetching
- Use loading.tsx or Suspense for streaming
- Add optimistic updates for mutations when possible
- Use lucide-react or similar icon library
- Keep components small and reusable
- Export default component + any variants/types

## Example Structure

```tsx
// frontend/components/TaskCard.tsx
import { cn } from "@/lib/utils"
import { CheckCircle2, Circle } from "lucide-react"
import { Task } from "@/types/task"

interface TaskCardProps {
  task: Task
  onToggleComplete?: (id: number) => Promise<void>
  className?: string
}

export function TaskCard({ task, onToggleComplete, className }: TaskCardProps) {
  const isCompleted = task.completed

  return (
    <div
      className={cn(
        "group flex items-start gap-4 rounded-lg border p-4 transition-colors hover:bg-muted/50",
        isCompleted && "bg-muted/40",
        className
      )}
    >
      <button
        onClick={() => onToggleComplete?.(task.id)}
        className="mt-0.5 rounded-full p-1 hover:bg-accent focus:outline-none focus:ring-2 focus:ring-ring"
        aria-label={isCompleted ? "Mark as incomplete" : "Mark as complete"}
      >
        {isCompleted ? (
          <CheckCircle2 className="h-6 w-6 text-green-600" />
        ) : (
          <Circle className="h-6 w-6 text-muted-foreground group-hover:text-primary" />
        )}
      </button>

      <div className="flex-1 space-y-1">
        <h3 className={cn("font-medium", isCompleted && "line-through text-muted-foreground")}>
          {task.title}
        </h3>
        {task.description && (
          <p className="text-sm text-muted-foreground">{task.description}</p>
        )}
      </div>
    </div>
  )
}