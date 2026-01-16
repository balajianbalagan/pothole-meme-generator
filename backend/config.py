import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings"""

    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))

    # Feature flags
    ENABLE_IMAGE_GENERATION: bool = os.getenv("ENABLE_IMAGE_GENERATION", "True").lower() == "true"
    ENABLE_FRONTEND_MEME_GENERATION: bool = os.getenv("ENABLE_FRONTEND_MEME_GENERATION", "False").lower() == "true"
    ENABLE_RATE_LIMITING: bool = os.getenv("ENABLE_RATE_LIMITING", "True").lower() == "true"
    ENABLE_CAPTCHA: bool = os.getenv("ENABLE_CAPTCHA", "True").lower() == "true"

    # CORS Origins - can be extended via CORS_ORIGINS env var (comma-separated)
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost",
        "http://localhost:8000",
    ] + (
        os.getenv("CORS_ORIGINS", "").split(",") if os.getenv("CORS_ORIGINS") else []
    )

    # Security: Cloudflare Turnstile CAPTCHA
    TURNSTILE_SECRET_KEY: str = os.getenv("TURNSTILE_SECRET_KEY", "")

    # Security: Rate Limiting
    RATE_LIMIT_UPLOAD: str = os.getenv("RATE_LIMIT_UPLOAD", "3/hour")
    RATE_LIMIT_LEADERBOARD: str = os.getenv("RATE_LIMIT_LEADERBOARD", "60/hour")
    RATE_LIMIT_COUNCILLOR_MEME: str = os.getenv("RATE_LIMIT_COUNCILLOR_MEME", "30/hour")
    RATE_LIMIT_REVERSE_GEOCODE: str = os.getenv("RATE_LIMIT_REVERSE_GEOCODE", "100/hour")
    RATE_LIMIT_CONFIG: str = os.getenv("RATE_LIMIT_CONFIG", "60/hour")
    RATE_LIMIT_IMAGES: str = os.getenv("RATE_LIMIT_IMAGES", "200/hour")

    # File Validation
    MAX_IMAGE_SIZE_MB: float = float(os.getenv("MAX_IMAGE_SIZE_MB", "5"))
    MIN_IMAGE_WIDTH: int = int(os.getenv("MIN_IMAGE_WIDTH", "320"))
    MIN_IMAGE_HEIGHT: int = int(os.getenv("MIN_IMAGE_HEIGHT", "240"))
    MAX_IMAGE_WIDTH: int = int(os.getenv("MAX_IMAGE_WIDTH", "4096"))
    MAX_IMAGE_HEIGHT: int = int(os.getenv("MAX_IMAGE_HEIGHT", "4096"))

    # Location-Based Duplicate Detection
    LOCATION_DUPLICATE_RADIUS_M: float = float(os.getenv("LOCATION_DUPLICATE_RADIUS_M", "50"))
    LOCATION_DUPLICATE_DAYS: int = int(os.getenv("LOCATION_DUPLICATE_DAYS", "7"))

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/dbname")

    # Freepik API (Image Upscaler)
    FREEPIK_API_KEY: str = os.getenv("FREEPIK_API_KEY", "")

    # Google Gemini API (Cartoon Generation)
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    # Twitter/X API (Social Media Sharing - OAuth 1.0a User Context)
    X_API_KEY: str = os.getenv("X_API_KEY", "")  # Consumer Key
    X_API_SECRET: str = os.getenv("X_API_SECRET", "")  # Consumer Secret
    X_ACCESS_TOKEN: str = os.getenv("X_ACCESS_TOKEN", "")  # Access Token
    X_ACCESS_TOKEN_SECRET: str = os.getenv("X_ACCESS_TOKEN_SECRET", "")  # Access Token Secret

    API_VERSION: str = "v1"
    API_TITLE: str = "Backend API"
    API_DESCRIPTION: str = "FastAPI Backend Boilerplate"


settings = Settings()
