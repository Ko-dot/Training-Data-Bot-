from typing import Dict, Any

class Settings:
    """Global factory rules and settings."""
    APP_NAME: str = "Training Data Bot"
    VERSION: str = "0.1.0"
    DEFAULT_CHUNK_SIZE: int = 500
    MAX_WORKERS: int = 4
    DEFAULT_MODEL: str = "gpt-4o-mini"

settings = Settings()