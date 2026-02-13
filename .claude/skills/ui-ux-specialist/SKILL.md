---
name: ui-ux-specialist-component
description: Creates, improves or refactors modern, clean, responsive UI components using Tailwind CSS, with proper states, accessibility, micro-interactions and consistent design patterns. Used only by the ui-ux-specialist agent.
---

# UI/UX Specialist Component

## Instructions
Create or enhance UI components following these strict guidelines:

1. **Core styling rules**
   - Use **Tailwind CSS** exclusively — no separate CSS files
   - Mobile-first responsive design (sm:, md:, lg:, xl:)
   - Use `cn()` helper (from class-variance-authority / shadcn) for conditional classes
   - Consistent spacing scale (p-2, p-4, p-6, gap-4, space-y-2, etc.)

2. **States & interactivity**
   - Always include: hover, focus, active, disabled, loading
   - Use `transition-colors`, `duration-200` or `duration-300` for smooth changes
   - Add `focus-visible:ring-2 ring-primary ring-offset-2` for accessibility
   - Use subtle scale (hover:scale-105) or shadow changes

3. **Design system consistency**
   - Semantic colors: primary, secondary, destructive, muted, accent, success
   - Rounded corners: rounded-md or rounded-lg
   - Shadows: shadow-sm, shadow-md (subtle)
   - Typography: text-sm/base/lg, font-medium/semibold
   - Icons: lucide-react, consistent size (h-4 w-4 / h-5 w-5)

4. **Accessibility & semantics**
   - Add `aria-label` or `aria-labelledby` when no visible text
   - Use button or role="button" for interactive elements
   - Proper focus management
   - High contrast (avoid low-contrast combinations)

5. **Common component patterns**
   - Button variants: default, outline, ghost, secondary, destructive, link
   - Card: bordered, elevated, glassmorphic (optional)
   - Input: default, floating-label, with-icon, error state
   - Badge: default, secondary, outline
   - Loading: skeleton shimmer, spinner
   - Feedback: success/error toasts, progress indicators

## Best Practices
- Prefer composition (children, slots) over massive props
- Keep components small and reusable
- Use `variantProps` / cva when creating variants
- Avoid magic numbers — use Tailwind scale
- Add subtle animations only where they add value (no over-animation)
- Test mobile + desktop view

## Example Structure

**Modern Button with variants**

```tsx
// frontend/components/ui/button.tsx
import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "@/lib/utils"

const buttonVariants = cva(
  "inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 ring-offset-background",
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground hover:bg-primary/90",
        destructive: "bg-destructive text-destructive-foreground hover:bg-destructive/90",
        outline: "border border-input bg-background hover:bg-accent hover:text-accent-foreground",
        secondary: "bg-secondary text-secondary-foreground hover:bg-secondary/80",
        ghost: "hover:bg-accent hover:text-accent-foreground",
        link: "text-primary underline-offset-4 hover:underline",
      },
      size: {
        default: "h-10 px-4 py-2",
        sm: "h-9 rounded-md px-3",
        lg: "h-11 rounded-md px-8",
        icon: "h-10 w-10",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  }
)

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, ...props }, ref) => {
    return (
      <button
        className={cn(buttonVariants({ variant, size, className }))}
        ref={ref}
        {...props}
      />
    )
  }
)
Button.displayName = "Button"

export { Button, buttonVariants }