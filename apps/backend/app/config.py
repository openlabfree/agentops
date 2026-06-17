from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://postgres:postgres@localhost:5432/sweet_flower"
    cors_origins: str = "http://localhost:3000"
    auth_mcp_issuer: str = "sweet-flower-dev"
    auth_mcp_audience: str = "sweet-flower-api"
    auth_mcp_jwks_url: str | None = None
    auth_dev_jwt_secret: str | None = None
    environment: str = "development"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
