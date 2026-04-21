from functools import lru_cache

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    project_name: str = "InterviewIQ API"
    project_description: str = "Production-style backend for technical interview simulation and evaluation."
    api_v1_prefix: str = "/api/v1"
    environment: str = "development"
    debug: bool = False

    postgres_server: str = "db"
    postgres_port: int = 5432
    postgres_user: str = "interviewiq"
    postgres_password: str = "interviewiq"
    postgres_db: str = "interviewiq"
    database_url: str | None = None
    test_database_url: str = "sqlite:///./test.db"

    jwt_secret_key: str = "change-me"
    jwt_refresh_secret_key: str = "change-me-too"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 60 * 24 * 7

    log_level: str = "INFO"
    allowed_origins: list[str] = ["http://localhost:3000", "http://localhost:5173", "http://localhost:8000"]

    default_admin_email: str = "admin@interviewiq.dev"
    default_admin_password: str = "Admin123!"

    @computed_field  # type: ignore[prop-decorator]
    @property
    def sqlalchemy_database_uri(self) -> str:
        if self.database_url:
            return self.database_url
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_server}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
