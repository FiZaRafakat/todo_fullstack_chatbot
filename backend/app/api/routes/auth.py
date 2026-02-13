"""Authentication endpoints for user login and signup."""
import hashlib
import logging
import secrets
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from app.auth.jwt_handler import create_test_jwt
from app.config import settings
from app.database import get_db
from app.models.user import User

logger = logging.getLogger(__name__)

router = APIRouter()


class LoginRequest(BaseModel):
    """Login request payload."""
    email: str = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class SignupRequest(BaseModel):
    """Signup request payload."""
    email: str = Field(..., description="User email address")
    password: str = Field(..., min_length=6, description="User password (min 6 chars)")


class AuthResponse(BaseModel):
    """Authentication response with JWT token."""
    token: str = Field(..., description="JWT access token")
    user: dict = Field(..., description="User information")


def hash_password(password: str) -> str:
    """Hash password using SHA256.

    Note: In production, use bcrypt or argon2 for better security.
    """
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, password_hash: str) -> bool:
    """Verify password against hash."""
    return hash_password(password) == password_hash


@router.post(
    "/login",
    response_model=AuthResponse,
    status_code=status.HTTP_200_OK,
    summary="User login",
    description="Authenticate user and return JWT token",
)
async def login(request: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    """User login endpoint."""
    try:
        # Find user by email
        statement = select(User).where(User.email == request.email)
        user = db.exec(statement).first()
    except Exception as e:
        logger.error(f"Database error during login: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error. Please try again.",
        )

    if not user or not verify_password(request.password, user.password_hash):
        logger.warning(f"Login failed for email: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Create JWT token
    token = create_test_jwt(user_id=request.email, email=request.email)

    return AuthResponse(
        token=token,
        user={"email": request.email, "id": str(user.id)},
    )


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="User signup",
    description="Create new user account and return JWT token",
)
async def signup(request: SignupRequest, db: Session = Depends(get_db)) -> AuthResponse:
    """User signup endpoint."""
    try:
        # Check if user already exists
        statement = select(User).where(User.email == request.email)
        existing_user = db.exec(statement).first()
    except Exception as e:
        logger.error(f"Database error during signup check: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error. Please try again.",
        )

    if existing_user:
        logger.warning(f"Signup failed - email already exists: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Create new user with hashed password
    new_user = User(
        email=request.email,
        password_hash=hash_password(request.password),
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Database error during user creation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create account. Please try again.",
        )

    logger.info(f"New user registered: {request.email}")

    # Create JWT token
    token = create_test_jwt(user_id=request.email, email=request.email)

    return AuthResponse(
        token=token,
        user={"email": request.email, "id": str(new_user.id)},
    )


class ForgotPasswordRequest(BaseModel):
    """Forgot password request payload."""
    email: str = Field(..., description="User email address")


class ResetPasswordRequest(BaseModel):
    """Reset password request payload."""
    token: str = Field(..., description="Password reset token")
    password: str = Field(..., min_length=6, description="New password")


@router.post(
    "/forgot-password",
    status_code=status.HTTP_200_OK,
    summary="Request password reset",
)
async def forgot_password(request: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """Request a password reset token. Always returns 200 to prevent email enumeration."""
    try:
        statement = select(User).where(User.email == request.email)
        user = db.exec(statement).first()
    except Exception as e:
        logger.error(f"Database error during forgot-password: {e}")
        return {"message": "If an account with that email exists, a reset link has been sent."}

    if user:
        # Generate reset token
        reset_token = secrets.token_urlsafe(32)
        user.password_reset_token = hashlib.sha256(reset_token.encode()).hexdigest()
        user.password_reset_expires = datetime.utcnow() + timedelta(hours=1)
        db.add(user)
        db.commit()

        # In production, send email here. For dev, log the token.
        logger.info(f"Password reset token for {request.email}: {reset_token}")

    return {"message": "If an account with that email exists, a reset link has been sent."}


@router.post(
    "/reset-password",
    status_code=status.HTTP_200_OK,
    summary="Reset password with token",
)
async def reset_password(request: ResetPasswordRequest, db: Session = Depends(get_db)):
    """Reset password using a valid reset token."""
    token_hash = hashlib.sha256(request.token.encode()).hexdigest()

    try:
        statement = select(User).where(User.password_reset_token == token_hash)
        user = db.exec(statement).first()
    except Exception as e:
        logger.error(f"Database error during reset-password: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error. Please try again.",
        )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )

    if user.password_reset_expires and user.password_reset_expires < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset token has expired. Please request a new one.",
        )

    # Update password
    user.password_hash = hash_password(request.password)
    user.password_reset_token = None
    user.password_reset_expires = None
    user.updated_at = datetime.utcnow()
    db.add(user)
    db.commit()

    logger.info(f"Password reset successful for user: {user.email}")

    return {"message": "Password reset successful"}
