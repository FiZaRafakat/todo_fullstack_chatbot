# Research: Modern UI/UX & Product Experience

**Feature**: 004-modern-ui-ux
**Date**: 2026-02-08
**Status**: Complete

---

## Research Questions

### 1. shadcn/ui Installation with Next.js 16

**Question**: How to properly install and configure shadcn/ui with Next.js 16 and Tailwind CSS 4?

**Decision**: Use the official shadcn/ui CLI with manual adjustments for Tailwind v4

**Rationale**:
- shadcn/ui is the de-facto standard for modern React component libraries
- Built on Radix UI primitives (accessible, unstyled)
- Copy-paste model means full control over components
- Works well with Tailwind CSS

**Installation Steps**:
```bash
# 1. Initialize shadcn/ui
npx shadcn@latest init

# 2. Install required components
npx shadcn@latest add button card input label checkbox
```

**Tailwind v4 Considerations**:
- Tailwind v4 uses CSS-first configuration
- shadcn/ui expects `tailwind.config.ts` - may need compatibility layer
- CSS variables for theming work in both versions

**Alternatives Considered**:
- Headless UI (Tailwind Labs) - Less components, more manual styling
- Radix Themes - Opinionated styling, less customizable
- MUI/Chakra - Heavier bundle, different styling paradigm

---

### 2. Color Palette and Design Tokens

**Question**: What color palette creates a modern, clean SaaS aesthetic?

**Decision**: Neutral gray scale with subtle blue accent

**Rationale**:
- Neutral colors feel professional and trustworthy
- Gray scale provides good contrast for text
- Blue accent is universally appealing and associated with productivity

**Color Palette**:
```css
:root {
  /* Background */
  --background: 0 0% 100%;        /* White */
  --foreground: 222.2 84% 4.9%;   /* Near black */

  /* Card */
  --card: 0 0% 100%;
  --card-foreground: 222.2 84% 4.9%;

  /* Primary (accent) */
  --primary: 221.2 83.2% 53.3%;   /* Blue */
  --primary-foreground: 210 40% 98%;

  /* Secondary */
  --secondary: 210 40% 96.1%;     /* Light gray */
  --secondary-foreground: 222.2 47.4% 11.2%;

  /* Muted */
  --muted: 210 40% 96.1%;
  --muted-foreground: 215.4 16.3% 46.9%;

  /* Border */
  --border: 214.3 31.8% 91.4%;
  --input: 214.3 31.8% 91.4%;

  /* Destructive (errors) */
  --destructive: 0 84.2% 60.2%;   /* Red */
  --destructive-foreground: 210 40% 98%;

  /* Radius */
  --radius: 0.5rem;
}
```

**Alternatives Considered**:
- Dark theme first - Excluded per spec (out of scope)
- Green accent - Too "eco" feeling for productivity app
- Purple accent - Can feel less professional

---

### 3. Typography Scale

**Question**: What typography creates clear hierarchy and readability?

**Decision**: System font stack with clear size scale

**Rationale**:
- System fonts load instantly (no FOUT/FOIT)
- Inter-like appearance on most systems
- Clear size hierarchy for headings

**Typography**:
```css
/* Font Family */
font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont,
             "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

/* Size Scale */
text-xs:   0.75rem   /* 12px - meta text */
text-sm:   0.875rem  /* 14px - secondary text */
text-base: 1rem      /* 16px - body text */
text-lg:   1.125rem  /* 18px - emphasized body */
text-xl:   1.25rem   /* 20px - small headings */
text-2xl:  1.5rem    /* 24px - section headings */
text-3xl:  1.875rem  /* 30px - page headings */
text-4xl:  2.25rem   /* 36px - hero heading */
```

**Alternatives Considered**:
- Custom font (Inter, Geist) - Adds load time, minimal benefit
- Larger base size - 16px is standard, works well

---

### 4. Component Architecture Pattern

**Question**: How to organize components for maintainability?

**Decision**: Feature-based folder structure with shared primitives

**Rationale**:
- Feature folders (landing, auth, tasks) group related components
- Shared primitives (ui/) from shadcn available everywhere
- Clear separation of concerns
- Easy to navigate codebase

**Structure**:
```
components/
├── ui/           # shadcn primitives (button, card, input, etc.)
├── landing/      # Landing page specific
├── auth/         # Authentication specific
├── tasks/        # Task dashboard specific
└── shared/       # Cross-feature (loading, errors)
```

**Alternatives Considered**:
- Flat structure - Gets messy with many components
- Atomic design (atoms/molecules/organisms) - Overkill for this scale
- Single folder - Less discoverable

---

### 5. Form Handling Pattern

**Question**: How to handle form validation and submission?

**Decision**: React Hook Form with inline validation

**Rationale**:
- Already standard pattern in React ecosystem
- Lightweight, performant
- Works well with shadcn/ui form components
- Can add Zod validation if needed later

**Pattern**:
```tsx
// Simple state-based for our scale
const [email, setEmail] = useState('');
const [password, setPassword] = useState('');
const [error, setError] = useState('');
const [loading, setLoading] = useState(false);

// Validation on submit
const handleSubmit = async (e: FormEvent) => {
  e.preventDefault();
  if (!email) return setError('Email is required');
  if (!password) return setError('Password is required');
  // ... submit
};
```

**Alternatives Considered**:
- React Hook Form + Zod - More setup, good for complex forms
- Formik - Heavier, older pattern
- Native HTML validation - Less control over UX

---

### 6. Loading State Patterns

**Question**: How to show loading states consistently?

**Decision**: Combination of spinners and skeleton screens

**Rationale**:
- Spinners for quick actions (button clicks, form submits)
- Skeletons for content loading (task lists)
- Consistent visual language

**Implementation**:
```tsx
// Button loading
<Button disabled={loading}>
  {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
  {loading ? 'Loading...' : 'Submit'}
</Button>

// Content skeleton
<div className="animate-pulse">
  <div className="h-4 bg-muted rounded w-3/4 mb-2" />
  <div className="h-4 bg-muted rounded w-1/2" />
</div>
```

**Alternatives Considered**:
- Full-page loading - Blocks interaction, feels slow
- No loading states - Confusing UX
- Progress bars - Overkill for our API calls

---

### 7. Route Migration Strategy

**Question**: How to migrate from /auth/login to /signin cleanly?

**Decision**: Create new routes, update redirects, remove old routes

**Rationale**:
- Clean URLs (/signin vs /auth/login)
- Simple migration path
- No need for redirects since this is a redesign

**Migration Steps**:
1. Create `app/signin/page.tsx` and `app/signup/page.tsx`
2. Update `lib/api-client.ts` redirect to `/signin`
3. Update all internal links
4. Remove `app/auth/` folder

**Alternatives Considered**:
- Keep both routes with redirects - Unnecessary complexity
- Use Next.js rewrites - Hidden complexity

---

## Summary

All research questions resolved. No blocking unknowns remain. The implementation plan can proceed with:

1. **shadcn/ui**: Use CLI installation with manual Tailwind v4 adjustments
2. **Colors**: Neutral gray + blue accent palette
3. **Typography**: System fonts with standard Tailwind scale
4. **Components**: Feature-based folder structure
5. **Forms**: Simple state-based with inline validation
6. **Loading**: Spinners for actions, skeletons for content
7. **Routes**: Direct migration to new clean URLs
