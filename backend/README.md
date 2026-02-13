# Task CRUD Backend API

Backend REST API for multi-user task management with strict per-user isolation.

## Tech Stack

- **Framework**: FastAPI (async web framework)
- **ORM**: SQLModel (SQLAlchemy + Pydantic)
- **Database**: Neon Serverless PostgreSQL
- **Python**: 3.11+

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and update with your database credentials:

```bash
cp ../.env.example .env
```

Edit `.env` and set your `DATABASE_URL` and `BETTER_AUTH_SECRET`:

```
DATABASE_URL=postgresql+asyncpg://user:password@hostname:5432/database_name
BETTER_AUTH_SECRET=your-generated-secret-here
```

**Generate a secure secret** for JWT authentication:

```bash
openssl rand -base64 32
```

Copy the output and use it as your `BETTER_AUTH_SECRET` value.

### 3. Run the Application

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### 4. View API Documentation

- Interactive docs (Swagger UI): `http://localhost:8000/docs`
- Alternative docs (ReDoc): `http://localhost:8000/redoc`
- OpenAPI schema: `http://localhost:8000/openapi.json`

## API Endpoints

### Task Operations

- `POST /api/tasks` - Create a new task
- `GET /api/tasks` - List all tasks (filtered by user)
- `GET /api/tasks/{id}` - Get a specific task
- `PUT /api/tasks/{id}` - Update a task
- `DELETE /api/tasks/{id}` - Delete a task
- `PATCH /api/tasks/{id}/complete` - Toggle task completion

## Security

- All endpoints enforce per-user task isolation
- `user_id` is extracted from authentication context (not from request body)
- Cross-user access attempts return 403 Forbidden
- Non-existent tasks return 404 Not Found

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app initialization
│   ├── database.py          # DB session and engine setup
│   ├── config.py            # Environment variables & settings
│   ├── models/
│   │   ├── __init__.py
│   │   └── task.py          # Task SQLModel definition
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── task.py          # Pydantic request/response schemas
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py          # Dependency injection
│   │   └── routes/
│   │       ├── __init__.py
│   │       └── tasks.py     # Task CRUD endpoints
│   └── services/
│       ├── __init__.py
│       └── task_service.py  # Task business logic (optional)
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Pytest fixtures
│   ├── test_task_model.py   # Unit tests for Task model
│   └── test_task_api.py     # Integration tests for endpoints
├── requirements.txt
└── README.md
```

## Development

### Running Tests

```bash
pytest
```

### Code Quality

Follow FastAPI best practices:
- Use async/await for all database operations
- Leverage Pydantic for automatic validation
- Use dependency injection for database sessions
- Keep routes thin, logic in services when needed
