from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "ai_decision_system"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/ai_decision_db"
    CHROMA_PERSIST_DIR: str = "./data/chroma"
    CHROMA_COLLECTION: str = "documents"
    TOP_K: int = 3
    DOCS_DIR: str = "./data/docs"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
