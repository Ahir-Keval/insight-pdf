from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    MONGO_URI: str
    DATABASE_NAME: str
    COLLECTION_NAME: str
    GEMINI_API_KEY: str = ""
    GROQ_API_KEY: str
    PINECONE_API_KEY: str
    JWT_SECRET: str = "changeme_use_a_long_random_string_in_production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()