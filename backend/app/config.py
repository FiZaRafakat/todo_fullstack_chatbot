"""Application configuration using pydantic-settings."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    DATABASE_URL: str = "sqlite:///./test.db"  # Use SQLite for local development

    # Application
    ENVIRONMENT: str = "development"
    API_PREFIX: str = "/api"

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173", "http://localhost:8000", "todo-fullstack-m1t9g3h4q-fiza-rafakats-projects.vercel.app"] # Added for local frontend development

    # Authentication (JWT)
    SECRET_KEY: str = "super-secret-jwt-key" # Placeholder for local development
    BETTER_AUTH_SECRET: str = "super-secret-jwt-key"  # Same as SECRET_KEY for consistency
    JWT_EXPIRY_DAYS: int = 7
    JWT_ALGORITHM: str = "HS256"

    # Cohere AI Configuration
    COHERE_API_KEY: str = ""  # Required - get from https://cohere.com
    COHERE_MODEL: str = "command-r-plus"
    COHERE_MAX_TOKENS: int = 1024
    COHERE_TEMPERATURE: float = 0.3

    # Agent Configuration
    AGENT_MAX_TOOL_ITERATIONS: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    def __init__(self, **kwargs):
        """Initialize settings with validation."""
        super().__init__(**kwargs)
        # Validate required JWT settings
        if not self.SECRET_KEY:
            raise ValueError(
                "SECRET_KEY is required for JWT authentication."
            )
        if not self.BETTER_AUTH_SECRET:
            raise ValueError(
                "BETTER_AUTH_SECRET is required for JWT authentication."
            )


# Global settings instance
settings = Settings()
