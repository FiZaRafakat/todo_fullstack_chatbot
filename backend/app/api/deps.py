"""Dependency injection for FastAPI routes."""
import logging
from typing import Generator

from fastapi import Header, HTTPException, status
from jose import JWTError
from sqlmodel import Session

from app.auth.jwt_handler import verify_jwt_token
from app.database import get_db as _get_db

logger = logging.getLogger(__name__)


def get_db() -> Generator[Session, None, None]:
    """Database session dependency.

    Yields:
        Session: Synchronous database session

    Usage:
        @router.get("/items")
        async def get_items(db: Session = Depends(get_db)):
            ...
    """
    yield from _get_db()


async def get_current_user_id(
    authorization: str = Header(None, description="Bearer token for authentication")
) -> str:
    """Extract user_id from JWT token in Authorization header.

    Verifies JWT token and extracts user identity from claims.

    Args:
        authorization: Authorization header with "Bearer <token>" format

    Returns:
        str: User ID from verified JWT token

    Raises:
        HTTPException: 401 if authentication fails (missing, invalid, or expired token)

    Security Note:
        - user_id is NEVER accepted from request body or query parameters
        - user_id comes exclusively from verified JWT token
        - Token signature is verified using BETTER_AUTH_SECRET
    """
    # Check if Authorization header is present
    if not authorization:
        logger.warning("Missing Authorization header")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required: Missing Authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Validate Authorization header format
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        logger.warning(f"Invalid Authorization header format: {authorization[:20]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Authorization header format. Expected: 'Bearer <token>'",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = parts[1]

    # Verify JWT token and extract user_id
    try:
        user_id = verify_jwt_token(token)
        return user_id
    except JWTError as e:
        logger.warning(f"JWT verification failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid authentication credentials: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )
