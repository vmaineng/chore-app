from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://chore:chore@localhost:5432/chore"
    db_iam_auth: bool = False

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()