"""FastAPI application entry point."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.models.task import Task  # Import models to register SQLModel metadata
from app.models.conversation import Conversation  # Register conversation model
from app.models.message import Message  # Register message model
from app.models.user import User  # Register user model for auth
from app.models.category import Category  # Register category model


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager.

    Handles startup and shutdown events.
    """
    # Startup: Initialize database tables
    init_db()
    yield
    # Shutdown: Add cleanup logic here if needed


# Create FastAPI application
app = FastAPI(
    title="Task CRUD API",
    description="Backend REST API for multi-user task management with strict per-user isolation",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "environment": settings.ENVIRONMENT}


# Register routers
from app.api.routes import tasks, auth, chat, mcp, categories

app.include_router(tasks.router, prefix=settings.API_PREFIX, tags=["Tasks"])
app.include_router(auth.router, prefix=settings.API_PREFIX, tags=["Auth"])
app.include_router(chat.router, prefix=settings.API_PREFIX, tags=["Chat"])
app.include_router(mcp.router, prefix=f"{settings.API_PREFIX}/mcp", tags=["MCP"])
app.include_router(categories.router, prefix=settings.API_PREFIX, tags=["Categories"])
