import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_SQLITE_PATH = BASE_DIR / "billing.db"


class Settings:
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME", "billing_db")
    db_user = os.getenv("DB_USER", "postgres")
    db_password = os.getenv("DB_PASSWORD", "postgres")
    database_url_env = os.getenv("DATABASE_URL")
    db_engine = os.getenv("DB_ENGINE", "").lower()

    jwt_secret = os.getenv("JWT_SECRET", "change-me")
    jwt_algorithm = os.getenv("JWT_ALGORITHM", "HS256")
    internal_api_key = os.getenv("INTERNAL_API_KEY", "internal-dev-key")
    appointments_service_url = os.getenv("APPOINTMENTS_SERVICE_URL", "http://localhost:8002")

    @property
    def database_url(self):
        if self.database_url_env:
            return self.database_url_env
        if self.db_engine == "postgres" or self.db_host:
            host = self.db_host or "localhost"
            return (
                f"postgresql+psycopg2://{self.db_user}:{self.db_password}"
                f"@{host}:{self.db_port}/{self.db_name}"
            )
        db_path = os.getenv("SQLITE_PATH", str(DEFAULT_SQLITE_PATH))
        return f"sqlite:///{Path(db_path).as_posix()}"


settings = Settings()
