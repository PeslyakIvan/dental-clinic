import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_SQLITE_PATH = BASE_DIR / "billing.db"


class Settings:
    database_url_env = os.getenv("DATABASE_URL")
    sqlite_path = os.getenv("SQLITE_PATH", str(DEFAULT_SQLITE_PATH))

    jwt_secret = os.getenv("JWT_SECRET", "change-me")
    jwt_algorithm = os.getenv("JWT_ALGORITHM", "HS256")
    internal_api_key = os.getenv("INTERNAL_API_KEY", "internal-dev-key")
    appointments_service_url = os.getenv("APPOINTMENTS_SERVICE_URL", "http://localhost:8002")

    @property
    def database_url(self):
        if self.database_url_env:
            return self.database_url_env
        return f"sqlite:///{Path(self.sqlite_path).as_posix()}"


settings = Settings()
