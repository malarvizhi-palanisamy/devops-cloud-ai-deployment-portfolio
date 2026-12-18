from pydantic_settings import BaseSettings

class Settings(BaseSettings):

    PROJECT_NAME: str

    DATABASE_URL: str

    POSTGRES_USER: str

    POSTGRES_PASSWORD: str

    POSTGRES_DB: str

    QDRANT_HOST: str

    QDRANT_PORT: int

    LLM_MODEL: str

    VECTOR_DB: str

    SECRET_KEY: str

    ALGORITHM: str

    class Config:

        env_file = "backend/.env"


settings = Settings()
