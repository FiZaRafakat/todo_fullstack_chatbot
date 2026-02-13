# Quickstart: Modern UI/UX Implementation

**Feature**: 004-modern-ui-ux
**Date**: 2026-02-08

---

## Prerequisites

- Node.js 18+ installed
- Backend server running on http://localhost:8000
- Git repository cloned

---

## Setup Steps

### 1. Install Dependencies

```bash
cd frontend

# Install shadcn/ui dependencies
npm install class-variance-authority clsx tailwind-merge lucide-react

# Initialize shadcn/ui (if CLI available)
npx shadcn@latest init
# Or manually create components.json
```

### 2. Create Utils File

Create `frontend/lib/utils.ts`:

```typescript
import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```

### 3. Configure Design Tokens

Update `frontend/app/globals.css` with CSS variables:

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  :root {
    --background: 0 0% 100%;
    --foreground: 222.2 84% 4.9%;
    --card: 0 0% 100%;
    --card-foreground: 222.2 84% 4.9%;
    --primary: 221.2 83.2% 53.3%;
    --primary-foreground: 210 40% 98%;
    --secondary: 210 40% 96.1%;
    --secondary-foreground: 222.2 47.4% 11.2%;
    --muted: 210 40% 96.1%;
    --muted-foreground: 215.4 16.3% 46.9%;
    --destructive: 0 84.2% 60.2%;
    --destructive-foreground: 210 40% 98%;
    --border: 214.3 31.8% 91.4%;
    --input: 214.3 31.8% 91.4%;
    --ring: 221.2 83.2% 53.3%;
    --radius: 0.5rem;
  }
}

@layer base {
  * {
    @apply border-border;
  }
  body {
    @apply bg-background text-foreground;
  }
}
```

### 4. Install shadcn Components

```bash
# Add base components
npx shadcn@latest add button
npx shadcn@latest add card
npx shadcn@latest add input
npx shadcn@latest add label
npx shadcn@latest add checkbox
```

Or manually copy from shadcn/ui documentation.

---

## Development Workflow

### Start Development Server

```bash
# Terminal 1: Backend
cd backend
./venv/Scripts/python.exe -m uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend
cd frontend
npm run dev
```

### Implementation Order

1. **Phase 1**: Setup shadcn/ui and design tokens
2. **Phase 2**: Build landing page components
3. **Phase 3**: Build auth page components
4. **Phase 4**: Redesign task dashboard
5. **Phase 5**: Polish and test

### Component Development Pattern

```typescript
// 1. Create component file
// frontend/components/landing/Hero.tsx

'use client';

import { Button } from '@/components/ui/button';

export function Hero() {
  return (
    <section className="py-20 px-4 text-center">
      <h1 className="text-4xl font-bold mb-4">
        Organize your tasks, simplify your life
      </h1>
      <p className="text-xl text-muted-foreground mb-8">
        A clean, focused task manager built for clarity
      </p>
    </section>
  );
}

// 2. Import in page
// frontend/app/page.tsx

import { Hero } from '@/components/landing/Hero';

export default function LandingPage() {
  return (
    <main>
      <Hero />
    </main>
  );
}
```

---

## Testing Checklist

### Visual Testing

- [ ] Landing page renders correctly
- [ ] Auth pages center on screen
- [ ] Task cards display properly
- [ ] Loading states appear
- [ ] Error messages are human-readable
- [ ] Mobile layout works

### Functional Testing

- [ ] Signup creates account and redirects
- [ ] Signin logs in and redirects
- [ ] Logout clears session and redirects
- [ ] Task create adds to list
- [ ] Task toggle updates completion
- [ ] Task edit modifies task
- [ ] Task delete removes from list

### Edge Case Testing

- [ ] Empty task list shows empty state
- [ ] Long task titles truncate
- [ ] Rapid button clicks don't duplicate
- [ ] 404 page displays for invalid routes
- [ ] Session expiry redirects to signin

---

## File Structure After Implementation

```
frontend/
├── app/
│   ├── globals.css          ✓ Updated with design tokens
│   ├── layout.tsx           ✓ Updated fonts/theme
│   ├── page.tsx             ✓ Landing page
│   ├── not-found.tsx        ✓ 404 page
│   ├── signin/page.tsx      ✓ New route
│   ├── signup/page.tsx      ✓ New route
│   └── tasks/page.tsx       ✓ Redesigned
├── components/
│   ├── ui/                  ✓ shadcn components
│   ├── landing/             ✓ Hero, Features, CTA
│   ├── auth/                ✓ AuthCard, forms
│   ├── tasks/               ✓ Header, TaskCard, etc.
│   └── shared/              ✓ Loading, Error
├── lib/
│   ├── utils.ts             ✓ cn() helper
│   ├── auth.ts              (existing)
│   ├── api-client.ts        (existing)
│   └── types.ts             (existing)
└── components.json          ✓ shadcn config
```

---

## Common Issues

### Issue: CSS Variables Not Working

**Solution**: Ensure `@layer base` is properly configured in globals.css

### Issue: Components Not Styled

**Solution**: Check that Tailwind is processing the new component paths

### Issue: Auth Redirect Fails

**Solution**: Update redirect paths in `lib/api-client.ts` from `/auth/login` to `/signin`

### Issue: shadcn CLI Fails

**Solution**: Manually copy component code from shadcn/ui documentation

---

## Useful Commands

```bash
# Add new shadcn component
npx shadcn@latest add [component-name]

# Check for lint errors
npm run lint

# Build for production
npm run build

# Test production build locally
npm run start
```
