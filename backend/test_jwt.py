#!/usr/bin/env python3
"""Development script to generate test JWTs for manual API testing.

Usage:
    python test_jwt.py user_123
    python test_jwt.py user_456 --expiry 30

This will print a JWT token that can be used for testing API endpoints.
"""
import sys
from datetime import datetime, timedelta

# Add app to path for imports
sys.path.insert(0, '.')

from jose import jwt

# Default values (should match your .env)
SECRET = "test-secret-change-in-production"  # Override with your BETTER_AUTH_SECRET
ALGORITHM = "HS256"


def generate_test_jwt(user_id: str, expiry_minutes: int = 60) -> str:
    """Generate a test JWT token.

    Args:
        user_id: User identifier
        expiry_minutes: Token expiration in minutes

    Returns:
        JWT token string
    """
    now = datetime.utcnow()
    payload = {
        "sub": user_id,
        "user_id": user_id,
        "email": f"{user_id}@example.com",
        "iat": now,
        "exp": now + timedelta(minutes=expiry_minutes),
    }

    token = jwt.encode(payload, SECRET, algorithm=ALGORITHM)
    return token


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_jwt.py <user_id> [--expiry minutes]")
        print("Example: python test_jwt.py user_123")
        print("Example: python test_jwt.py user_456 --expiry 30")
        sys.exit(1)

    user_id = sys.argv[1]
    expiry = 60

    if "--expiry" in sys.argv:
        idx = sys.argv.index("--expiry")
        if idx + 1 < len(sys.argv):
            expiry = int(sys.argv[idx + 1])

    token = generate_test_jwt(user_id, expiry)

    print("\n" + "=" * 80)
    print(f"JWT Token for user_id: {user_id}")
    print(f"Expires in: {expiry} minutes")
    print("=" * 80)
    print(f"\n{token}\n")
    print("=" * 80)
    print("\nUse with curl:")
    print(f'curl -H "Authorization: Bearer {token}" http://localhost:8000/api/tasks')
    print("\nOr in Postman/Insomnia:")
    print("  Header: Authorization")
    print(f"  Value: Bearer {token}")
    print("=" * 80 + "\n")
