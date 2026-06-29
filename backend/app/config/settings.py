from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    GROQ_API_KEY: str
    SUPABASE_URL: str
    SUPABASE_KEY: str
    CLERK_SECRET_KEY: str
    CHROMA_DB_PATH: str = "./chromadb"

    class Config:
        env_file = ".env"

settings = Settings()