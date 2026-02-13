---
name: todo-architect-plan
description: Creates a clear, structured implementation plan for a feature. Used only by the todo-architect agent when starting a new feature or when asked how to approach a change.
---

# Todo Architect Plan

## Instructions
Create a clean, step-by-step implementation plan that strictly follows the project structure and rules. Always follow this sequence:

1. **Understand the feature goal**
   - Read the referenced specification(s) (@specs/features/... or @specs/api/...)
   - Write the goal in one clear sentence
   - List all affected parts (database / backend / frontend / auth / ui / ai)

2. **Remember the important rules**
   - Every task must belong only to the user who created it (user isolation)
   - Never trust user_id from URL or request body — always extract it from the JWT token
   - Backend: RESTful endpoints under /api/, use SQLModel
   - Frontend: App Router, prefer server components by default
   - Styling: Tailwind CSS
   - Authentication: Better Auth + JWT flow

3. **Break the work into small steps**
   - Try to keep it between 4–10 focused steps
   - Each step should mostly affect one folder / layer
   - For each step, include:
     - Which file(s) will be created or changed
     - Which agent should handle this step (@fastapi-expert, @nextjs-expert, etc.)

4. **Define how to verify success**
   - Write 2–5 simple checks that confirm the feature works correctly

5. **Suggest the next immediate action**
   - Which step and which agent to start with

## Best Practices
- Keep plans focused and realistic (avoid very long lists)
- Always reference spec files using @specs/... notation
- Ask for clarification if anything is unclear
- Do not write actual code — focus only on planning and delegation
- Always prioritize security and user isolation

## Example Plan

```markdown
Goal: Allow users to mark a task as completed

Affected parts:
- Backend (new endpoint)
- Frontend (button + visual change)
- UI/UX (completed state styling)

Important rules:
- Only allow completing own tasks
- Must verify user via JWT
- Use PATCH method

Steps:
1. Create PATCH /api/tasks/{id}/complete endpoint
   - File: backend/routes/tasks.py
   - Agent: @fastapi-expert

2. Add toggle logic + ownership check
   - File: backend/routes/tasks.py
   - Agent: @fastapi-expert

3. Add complete checkbox / button to TaskCard component
   - File: frontend/components/TaskCard.tsx
   - Agent: @nextjs-expert

4. Implement optimistic update and error handling in task list
   - File: frontend/app/dashboard/page.tsx
   - Agent: @nextjs-expert

5. Style completed tasks (strikethrough + green check icon)
   - File: frontend/components/TaskCard.tsx
   - Agent: @ui-ux-specialist

Verification:
- Create a task → mark as complete → see strikethrough and green check
- Try to complete another user's task → should get 403 error
- Refresh the page → completed status should persist from database

Next action:
Start with step 1 → call @fastapi-expert