import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]  # services/users-service
DEFAULT_SQLITE_PATH = BASE_DIR / "users.db"


class Settings:
    database_url_env: str | None = os.getenv("DATABASE_URL")
    sqlite_path: str = os.getenv("SQLITE_PATH", str(DEFAULT_SQLITE_PATH))

    jwt_secret: str = os.getenv("JWT_SECRET", "change-me")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    jwt_expire_minutes: int = int(os.getenv("JWT_EXPIRE_MINUTES", "480"))
    internal_api_key: str = os.getenv("INTERNAL_API_KEY", "internal-dev-key")

    @property
    def database_url(self) -> str:
        # Default: isolated SQLite file (Database per Service)
        if self.database_url_env:
            return self.database_url_env
        return f"sqlite:///{Path(self.sqlite_path).as_posix()}"


settings = Settings()
