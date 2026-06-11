from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    groq_api_key: str = Field(..., alias="GROQ_API_KEY")
    groq_model: str = Field("openai/gpt-oss-20b", alias="GROQ_MODEL")
    api_base_url: str = Field("http://127.0.0.1:8000", alias="API_BASE_URL")
    low_stock_threshold: int = Field(10, alias="LOW_STOCK_THRESHOLD")
    products_csv_path: str = Field("data/products.csv", alias="PRODUCTS_CSV_PATH")
    conversation_log_path: str = Field(
        "data/conversation_log.csv", alias="CONVERSATION_LOG_PATH"
    )
    log_level: str = Field("INFO", alias="LOG_LEVEL")


@lru_cache
def get_settings() -> Settings:
    return Settings()
