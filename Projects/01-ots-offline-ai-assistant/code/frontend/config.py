from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    BACKEND_URL: str

    model_config = SettingsConfigDict(
        env_file="frontend/.env"
    )


settings = Settings()
