import os


class Settings:
    secret_key = os.getenv("GATEWAY_SECRET_KEY", "dev-gateway-secret")
    jwt_secret = os.getenv("JWT_SECRET", "change-me")
    jwt_algorithm = os.getenv("JWT_ALGORITHM", "HS256")
    users_service_url = os.getenv("USERS_SERVICE_URL", "http://localhost:8001")
    appointments_service_url = os.getenv("APPOINTMENTS_SERVICE_URL", "http://localhost:8002")
    billing_service_url = os.getenv("BILLING_SERVICE_URL", "http://localhost:8003")
    internal_api_key = os.getenv("INTERNAL_API_KEY", "internal-dev-key")


settings = Settings()
