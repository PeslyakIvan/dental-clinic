import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]  # services/users-service
DEFAULT_SQLITE_PATH = BASE_DIR / "users.db"


class Settings:
    db_host: str | None = os.getenv("DB_HOST")
    db_port: str = os.getenv("DB_PORT", "5432")
    db_name: str = os.getenv("DB_NAME", "users_db")
    db_user: str = os.getenv("DB_USER", "postgres")
    db_password: str = os.getenv("DB_PASSWORD", "postgres")
    database_url_env: str | None = os.getenv("DATABASE_URL")
    db_engine: str = os.getenv("DB_ENGINE", "").lower()

    jwt_secret: str = os.getenv("JWT_SECRET", "change-me")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    jwt_expire_minutes: int = int(os.getenv("JWT_EXPIRE_MINUTES", "480"))
    internal_api_key: str = os.getenv("INTERNAL_API_KEY", "internal-dev-key")

    @property
    def database_url(self) -> str:
        if self.database_url_env:
            return self.database_url_env

        # Explicit postgres configuration (docker-compose sets DB_HOST)
        if self.db_engine == "postgres" or self.db_host:
            host = self.db_host or "localhost"
            return (
                f"postgresql+psycopg2://{self.db_user}:{self.db_password}"
                f"@{host}:{self.db_port}/{self.db_name}"
            )

        # Default for local no-Docker run: isolated SQLite file (Database per Service)
        db_path = os.getenv("SQLITE_PATH", str(DEFAULT_SQLITE_PATH))
        return f"sqlite:///{Path(db_path).as_posix()}"


settings = Settings()
