import os


class Config:
    """Base configuration loaded from environment variables."""

    SECRET_KEY: str = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://localhost:27017/telegram_monitor")
    DEBUG: bool = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    # Flask API server
    FLASK_HOST: str = os.getenv("FLASK_HOST", "127.0.0.1")
    FLASK_PORT: int = int(os.getenv("FLASK_PORT", "5000"))

    # Telegram credentials
    TELEGRAM_API_ID: int = int(os.getenv("TELEGRAM_API_ID", "0"))
    TELEGRAM_API_HASH: str = os.getenv("TELEGRAM_API_HASH", "")
    TELEGRAM_PHONE: str = os.getenv("TELEGRAM_PHONE", "")
    TELEGRAM_CHANNELS: list[str] = [
        ch.strip()
        for ch in os.getenv("TELEGRAM_CHANNELS", "").split(",")
        if ch.strip()
    ]


class TestingConfig(Config):
    """Configuration used during testing."""

    TESTING: bool = True
    MONGO_URI: str = "mongodb://localhost:27017/telegram_monitor_test"
