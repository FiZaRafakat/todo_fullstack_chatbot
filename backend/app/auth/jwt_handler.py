"""JWT token handling for authentication."""
import logging
from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt

from app.config import settings

logger = logging.getLogger(__name__)


def decode_jwt(token: str, secret: str) -> dict:
    """Decode and verify JWT token.

    Args:
        token: JWT token string
        secret: Secret key for verification

    Returns:
        Decoded payload dictionary

    Raises:
        JWTError: If token is invalid, expired, or signature verification fails
    """
    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=[settings.JWT_ALGORITHM],
        )
        return payload
    except jwt.ExpiredSignatureError:
        logger.warning("JWT token has expired")
        raise JWTError("Token expired")
    except jwt.JWTClaimsError as e:
        logger.warning(f"JWT claims error: {e}")
        raise JWTError("Invalid token claims")
    except Exception as e:
        logger.warning(f"JWT decode error: {e}")
        raise JWTError("Invalid token")


def extract_user_id(payload: dict) -> str:
    """Extract user_id from JWT payload.

    Args:
        payload: Decoded JWT payload

    Returns:
        User ID string

    Raises:
        JWTError: If user_id claim is missing
    """
    # Check for user_id in various possible claim names
    user_id = payload.get("sub") or payload.get("user_id") or payload.get("userId")

    if not user_id:
        logger.warning("JWT payload missing user identifier (sub/user_id)")
        raise JWTError("Missing required claims: user identifier not found")

    return str(user_id)


def verify_jwt_token(token: str) -> str:
    """Verify JWT token and extract user_id.

    This is the main entry point for JWT verification in the application.

    Args:
        token: JWT token string

    Returns:
        User ID extracted from verified token

    Raises:
        JWTError: If token is invalid, expired, or missing required claims
    """
    # Decode and verify token signature
    payload = decode_jwt(token, settings.BETTER_AUTH_SECRET)

    # Extract and return user_id
    user_id = extract_user_id(payload)

    logger.info(f"Successfully verified JWT for user: {user_id}")
    return user_id


def create_test_jwt(user_id: str, email: str = None, expiry_minutes: int = 60) -> str:
    """Create a test JWT token.

    THIS IS FOR TESTING/DEVELOPMENT ONLY.
    In production, JWTs should be issued by Better Auth on the frontend.

    Args:
        user_id: User identifier
        email: User email address
        expiry_minutes: Token expiration in minutes

    Returns:
        JWT token string
    """
    now = datetime.utcnow()
    payload = {
        "sub": user_id,
        "user_id": user_id,
        "email": email or user_id,
        "iat": now,
        "exp": now + timedelta(minutes=expiry_minutes),
    }

    token = jwt.encode(payload, settings.BETTER_AUTH_SECRET, algorithm=settings.JWT_ALGORITHM)
    return token
