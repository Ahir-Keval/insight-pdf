from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    MONGO_URI: str
    DATABASE_NAME: str
    COLLECTION_NAME: str
    GEMINI_API_KEY: str = ""
    GROQ_API_KEY: str
    PINECONE_API_KEY: str

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()