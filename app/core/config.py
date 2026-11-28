import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "QuoteScanner AI"
    API_V1_STR: str = "/api/v1"
    
    GROQ_API_KEY: str
    SERPER_API_KEY: str # Validates this key exists
    OPENAI_API_KEY: str = "placeholder" 

    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:4200", "http://localhost:3000"]

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
        env_file_encoding='utf-8',
        extra='ignore'
    )

settings = Settings()
