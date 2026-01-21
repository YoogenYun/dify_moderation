from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    API_KEY: str = "dify-moderation-api-key"
    KEYWORDS_DIR: Path = Path(__file__).parent.parent.parent / "keywords"
    LOGS_DIR: Path = Path(__file__).parent.parent.parent / "logs"
    PORT: int = 8000


settings = Settings()
