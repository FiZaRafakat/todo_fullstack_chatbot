# Research: Creative AI Workspace UI Revamp

**Feature**: 008-ai-workspace-revamp
**Date**: 2026-02-11
**Status**: Complete

## R-001: Theme System Strategy

**Decision**: Use `next-themes` library with Tailwind CSS `class` strategy for dark/light mode.

**Rationale**:
- `next-themes` handles system preference detection, localStorage persistence, and flash-of-unstyled-content (FOUC) prevention out of the box.
- Tailwind's `darkMode: 'class'` strategy allows toggling via `.dark` class on `<html>`, which is the shadcn/ui standard.
- The existing CSS variable system (HSL triplets in `:root`) is already structured for this -- we just add a `.dark` block with overridden values.
- Zero runtime cost; CSS-only switching.

**Alternatives considered**:
- `prefers-color-scheme` media query only: rejected because it doesn't support user override toggle.
- Custom React context: rejected because `next-themes` solves all edge cases (SSR hydration, FOUC, system detection).
- Tailwind v4 `@theme` syntax: compatible; we extend it with CSS variable overrides.

---

## R-002: Animation Strategy

**Decision**: Use CSS transitions and keyframes via Tailwind utility classes. Add `framer-motion` only for complex orchestrated animations (drag-and-drop, page transitions, command palette).

**Rationale**:
- Simple hover/focus micro-interactions (scale, opacity, color) are best handled by CSS `transition` utilities -- zero JS overhead, 60fps guaranteed.
- `framer-motion` is needed for: `AnimatePresence` (mount/unmount animations), `Reorder` (drag-and-drop list), layout animations, and staggered children.
- This hybrid approach keeps the bundle size minimal while enabling rich interactions where needed.

**Alternatives considered**:
- CSS-only for everything: rejected because drag-and-drop reorder and mount/unmount animations require JS orchestration.
- `react-spring`: rejected in favor of `framer-motion` due to better Next.js/React 19 compatibility and larger ecosystem.
- GSAP: rejected due to licensing concerns and overkill for this scope.

---

## R-003: Component Library Strategy

**Decision**: Continue with existing shadcn/ui-style components (Radix UI primitives + CVA + Tailwind). Add specific Radix UI components as needed. No DaisyUI, HeroUI, or MagicUI.

**Rationale**:
- The project already uses Radix UI (checkbox, label, slot) with shadcn/ui patterns. Adding a different component library would create inconsistency.
- Glassmorphism and gradient effects are custom CSS concerns, not component library concerns. Tailwind utilities handle these directly.
- Additional Radix UI components needed: `@radix-ui/react-dialog` (command palette, focus mode), `@radix-ui/react-dropdown-menu` (category picker), `@radix-ui/react-tabs` (filter tabs), `@radix-ui/react-tooltip` (countdown badges), `@radix-ui/react-select` (priority picker).

**Alternatives considered**:
- DaisyUI: rejected because it imposes its own design system, conflicting with custom glassmorphism/gradient theme.
- HeroUI: rejected because it's React-specific with opinionated styling that conflicts with Tailwind-first approach.
- MagicUI: rejected as it's animation-focused components that overlap with our custom framer-motion approach.

---

## R-004: Drag-and-Drop Library

**Decision**: Use `framer-motion`'s `Reorder` component for task reordering.

**Rationale**:
- Since we're already adding `framer-motion` for animations, its `Reorder` API provides drag-and-drop reordering with smooth animations built in.
- No additional dependency needed.
- Handles both mouse and touch interactions.
- Simpler API than `@dnd-kit` or `react-beautiful-dnd` for single-list reordering.

**Alternatives considered**:
- `@dnd-kit`: more powerful for complex drag scenarios but overkill for single-list reordering.
- `react-beautiful-dnd`: deprecated, not maintained for React 19.
- HTML5 Drag API: poor mobile support and no animation control.

---

## R-005: Date Parsing Library

**Decision**: Use `date-fns` for date formatting/display and rely on the Cohere AI agent for natural language date parsing.

**Rationale**:
- Natural language date parsing (e.g., "next Friday", "in 3 days") is an AI feature specified in FR-024. The Cohere agent already processes user input and can extract dates as part of task creation via MCP tools.
- `date-fns` is lightweight (tree-shakeable), handles formatting ("2d 5h", relative time), timezone-aware, and is the standard for date utilities.
- For countdown badges (FR-010), `date-fns` provides `formatDistanceToNow` and `differenceInHours/Days/Months`.

**Alternatives considered**:
- `chrono-node`: dedicated NLP date parser, but duplicates what the AI agent already does.
- `dayjs`: similar to `date-fns` but less tree-shakeable.
- `luxon`: heavier, Moment.js successor, more than needed.

---

## R-006: Email Service for Verification and Password Reset

**Decision**: Use Resend as the email delivery service.

**Rationale**:
- Resend provides a simple REST API, generous free tier (100 emails/day), excellent developer experience, and React Email template support.
- Integrates easily with FastAPI backend via `httpx` POST requests (no SDK dependency needed).
- Handles deliverability, DKIM/SPF setup, and bounce management.

**Alternatives considered**:
- SendGrid: more complex setup, overkill for this use case.
- AWS SES: requires AWS account setup, complex configuration.
- Nodemailer/SMTP: requires SMTP server management, deliverability concerns.

---

## R-007: Authentication Token Storage Strategy

**Decision**: Migrate from localStorage to HTTP-only cookies for access tokens. Implement refresh token rotation with short-lived access tokens (15min) and long-lived refresh tokens (7 days).

**Rationale**:
- HTTP-only cookies prevent XSS token theft (localStorage is vulnerable).
- Short-lived access tokens limit the damage window if a token is compromised.
- Refresh token rotation (new refresh token on each refresh) prevents replay attacks.
- The backend already uses JWT; we enhance it with a `/api/auth/refresh` endpoint.
- Cookies are automatically sent with requests, simplifying frontend code (no manual `Authorization` header).

**Alternatives considered**:
- Keep localStorage with token refresh: rejected because XSS vulnerability remains.
- Session-based auth (server-side sessions): rejected because it violates the constitution's "Stateless by Design" principle.
- Better Auth library: considered but adds complexity; the current custom JWT system is simpler to extend with refresh tokens.

---

## R-008: Conversation History Backend Endpoint

**Decision**: Add a `GET /api/{user_id}/conversations` endpoint to list user's conversations and a `GET /api/{user_id}/chat/{conversation_id}` endpoint to load conversation messages.

**Rationale**:
- The frontend sidebar (FR-020) needs to list past conversations.
- The current backend only has `POST /api/{user_id}/chat` for sending messages.
- Conversations and messages already exist in the database (models exist); we just need read endpoints.

---

## R-009: Task Display Order Persistence

**Decision**: Add a `display_order` integer field to the Task model. Default to creation order. Update via `PATCH /api/tasks/reorder` bulk endpoint.

**Rationale**:
- Drag-and-drop reordering (FR-014) requires a persistent order field.
- A single integer field is the simplest approach. Reordering sends the full ordered list of task IDs, and the backend updates `display_order` for each.
- The GET tasks endpoint gains a default sort by `display_order ASC`.

**Alternatives considered**:
- Linked list (next_id field): more complex, no benefit for single-list reorder.
- Float-based ordering (fractional indexing): more complex, eventual precision issues.
- Client-side only ordering (localStorage): rejected because order must persist across devices.

---

## R-010: New Frontend Dependencies Summary

| Package | Purpose | Version |
|---------|---------|---------|
| `next-themes` | Dark/light mode toggle + persistence | ^0.4.x |
| `framer-motion` | Animations, page transitions, drag-and-drop reorder | ^11.x |
| `date-fns` | Date formatting, countdown badges, relative time | ^4.x |
| `@radix-ui/react-dialog` | Command palette overlay, modals | ^1.x |
| `@radix-ui/react-dropdown-menu` | Category picker dropdown | ^2.x |
| `@radix-ui/react-tabs` | Filter tabs | ^1.x |
| `@radix-ui/react-select` | Priority level selector | ^2.x |
| `@radix-ui/react-tooltip` | Countdown badge tooltips | ^1.x |
| `cmdk` | Command palette search/filter (pairs with Radix Dialog) | ^1.x |

---

## R-011: Constitution Compliance Notes

| Principle | Status | Notes |
|-----------|--------|-------|
| Agent-First Architecture | Compliant | AI features (subtask generation, suggestions, daily summary) flow through Cohere agent and MCP tools. No business logic in backend routing layer. |
| Stateless by Design | Compliant | Theme preference stored client-side (localStorage). Auth uses stateless JWT with cookie transport. No server-side session state. |
| Tool-Driven Behavior | Compliant | Task mutations continue through MCP tools. New fields (priority, due_date, category) are added to existing MCP tool schemas. |
| Spec-Driven Development | Compliant | This plan follows specify -> plan -> task -> implement workflow. |
| Separation of Concerns | Compliant | UI changes are frontend-only. Backend changes are schema/endpoint additions. AI features use existing agent layer. |

**Technology constraint deviation**: The constitution lists "OpenAI ChatKit" for frontend and "OpenAI Agents SDK" for AI framework. The current implementation uses custom React components for chat UI and Cohere SDK for AI. This deviation pre-dates this feature and is inherited. No new deviations introduced.
