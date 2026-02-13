# Hackathon Todo - Frontend

Next.js 16+ frontend application with Better Auth JWT authentication for task management.

## Features

- User authentication (signup, login, logout) with Better Auth
- Task CRUD operations (create, read, update, delete)
- Task completion toggling with optimistic UI updates
- Filtering by completion status (All, Completed, Incomplete)
- Sorting by date or title (ascending/descending)
- Responsive design (mobile-first)
- Loading states and error handling
- JWT-based authentication with automatic token injection

## Tech Stack

- **Framework**: Next.js 16+ (App Router)
- **Language**: TypeScript 5+
- **Styling**: Tailwind CSS 4+
- **Authentication**: Better Auth with JWT plugin
- **State Management**: React hooks (useState, useEffect)
- **API Client**: Custom fetch wrapper with automatic JWT injection

## Prerequisites

- Node.js 18+ and npm
- Backend API running on `http://localhost:8000` (see `/backend` directory)
- Matching `BETTER_AUTH_SECRET` between frontend and backend

## Installation

1. Install dependencies:

```bash
cd frontend
npm install
```

2. Create `.env.local` file (copy from `.env.local.example`):

```bash
cp .env.local.example .env.local
```

3. Configure environment variables in `.env.local`:

```env
# Backend API URL
NEXT_PUBLIC_API_URL=http://localhost:8000

# Better Auth Secret (MUST match backend)
BETTER_AUTH_SECRET=your-secret-key-here
```

**IMPORTANT**: Generate a secure secret with:
```bash
openssl rand -base64 32
```

## Development

Start the development server:

```bash
npm run dev
```

The app will be available at `http://localhost:3000`.

## Building for Production

```bash
npm run build
npm start
```

## Project Structure

```
frontend/
├── app/                      # Next.js App Router
│   ├── layout.tsx            # Root layout
│   ├── page.tsx              # Landing page (redirects)
│   ├── globals.css           # Global styles
│   ├── auth/
│   │   ├── login/page.tsx    # Login page
│   │   └── signup/page.tsx   # Signup page
│   └── tasks/
│       └── page.tsx          # Main task management page
├── components/               # Reusable UI components
│   ├── TaskList.tsx          # Task list display
│   ├── TaskItem.tsx          # Individual task component
│   ├── TaskForm.tsx          # Create/edit form
│   ├── LoadingState.tsx      # Loading indicators
│   └── ErrorState.tsx        # Error display with retry
├── lib/                      # Core logic and utilities
│   ├── auth.ts               # Better Auth configuration
│   ├── api-client.ts         # Centralized API client
│   └── types.ts              # TypeScript types
└── public/                   # Static assets

```

## Key Design Decisions

### Server vs Client Components

- **Server Components**: Default for all pages and layouts (better performance)
- **Client Components**: Only for interactive elements (forms, buttons, state management)
  - Marked with `'use client'` directive
  - Used in: login/signup pages, tasks page, task form

### API Integration

All API calls go through the centralized API client (`lib/api-client.ts`):

```typescript
import { apiClient } from '@/lib/api-client';

// Automatically attaches JWT from Better Auth session
const tasks = await apiClient.getTasks();
const task = await apiClient.createTask({ title: 'New task' });
```

**Benefits**:
- Single source of truth for API base URL
- Automatic JWT token injection
- Consistent error handling
- 401 responses trigger automatic redirect to login

### Authentication Flow

1. User signs up or logs in via Better Auth
2. JWT token stored in session (handled by Better Auth)
3. All API requests automatically include `Authorization: Bearer <token>` header
4. Backend validates JWT and extracts user_id
5. On 401 response, user automatically redirected to login

### State Management

Uses React hooks with optimistic UI updates:

- **Optimistic Updates**: UI updates immediately before API call completes
- **Error Handling**: Reverts optimistic update if API call fails
- **Loading States**: Disables UI elements during async operations

Example (toggle completion):

```typescript
// 1. Update UI immediately
setTasks(prev => prev.map(task =>
  task.id === taskId ? { ...task, completed: !task.completed } : task
));

// 2. Call API
const updatedTask = await apiClient.toggleTaskComplete(taskId);

// 3. Update with server response (or revert on error)
setTasks(prev => prev.map(task =>
  task.id === updatedTask.id ? updatedTask : task
));
```

## API Endpoints Used

All endpoints require JWT authentication except signup/login:

- `POST /auth/signup` - Create account
- `POST /auth/login` - Authenticate user
- `GET /tasks` - List all user's tasks (supports filtering and sorting)
- `POST /tasks` - Create new task
- `GET /tasks/{id}` - Get single task
- `PATCH /tasks/{id}` - Update task
- `DELETE /tasks/{id}` - Delete task

## Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API base URL | Yes | `http://localhost:8000` |
| `BETTER_AUTH_SECRET` | JWT signing secret (must match backend) | Yes | - |

## Common Issues

### 401 Unauthorized Error

- Ensure `BETTER_AUTH_SECRET` matches between frontend and backend
- Check that JWT token is being sent in `Authorization` header
- Verify backend is running and accessible

### CORS Errors

- Backend must allow frontend origin in CORS configuration
- Check `CORS_ORIGINS` in backend `.env`

### Session Not Persisting

- Check browser console for Better Auth errors
- Ensure cookies are not being blocked
- Verify `BETTER_AUTH_SECRET` is set correctly

## Testing

Manual testing checklist:

1. **Authentication**:
   - [ ] Can create new account
   - [ ] Can log in with existing account
   - [ ] Can log out
   - [ ] Session persists across page refreshes
   - [ ] Redirected to login when not authenticated

2. **Task Management**:
   - [ ] Can view task list
   - [ ] Can create new task
   - [ ] Can edit existing task
   - [ ] Can delete task (with confirmation)
   - [ ] Can toggle task completion

3. **Filtering and Sorting**:
   - [ ] Can filter by All/Completed/Incomplete
   - [ ] Can sort by date or title
   - [ ] Can toggle sort order (asc/desc)

4. **Responsive Design**:
   - [ ] Works on mobile (320px+)
   - [ ] Works on tablet (768px+)
   - [ ] Works on desktop (1920px+)

5. **Error Handling**:
   - [ ] Shows error message when API fails
   - [ ] Shows loading states during operations
   - [ ] Shows empty state when no tasks
   - [ ] Retry button works after error

## Architecture Notes

### Presentational Components

All components in `/components` are **presentational only**:

- No business logic
- No direct API calls
- Receive data and callbacks as props
- Can be tested in isolation

Example:

```typescript
// GOOD: Presentational component
<TaskItem
  task={task}
  onEdit={handleEdit}    // Callback from parent
  onDelete={handleDelete}
/>

// BAD: Business logic in component
<TaskItem task={task} />  // Component makes API calls internally
```

### Centralized API Client

The API client (`lib/api-client.ts`) is the **only place** that makes HTTP requests:

```typescript
// GOOD: Use API client
import { apiClient } from '@/lib/api-client';
const tasks = await apiClient.getTasks();

// BAD: Direct fetch in component
const response = await fetch('/tasks', {
  headers: { Authorization: `Bearer ${token}` }
});
```

### Type Safety

All API responses are typed:

```typescript
import type { Task, TaskCreate, TaskListResponse } from '@/lib/types';

// TypeScript ensures correct usage
const newTask: Task = await apiClient.createTask({
  title: 'New task',
  description: 'Task details'
});
```

## License

MIT
