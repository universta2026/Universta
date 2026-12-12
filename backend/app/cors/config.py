from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Default = the Postgres container from docker-compose (host port 5433).
    # Override it by setting DATABASE_URL in the .env file.
    database_url: str = "postgresql+psycopg://abroad:abroad_pw@127.0.0.1:5433/abroad"

    # Websites allowed to call this API from a browser.
    cors_origins: list[str] = ["http://localhost:3000"]

    # Extra allowed websites, comma separated, from the ALLOWED_ORIGINS environment variable, e.g.
    # ALLOWED_ORIGINS=https://my-project.vercel.app,https://www.example.com
    allowed_origins: str = ""

    # Secret that lets the Next.js server ask for unpublished content (draft preview), sent as the X-Preview-Token header.
    # Empty = preview is switched off. Never send this value to a browser.
    preview_token: str = ""

    @property
    def all_origins(self) -> list[str]:
        extra = [o.strip().rstrip("/") for o in self.allowed_origins.split(",") if o.strip()]
        return list(dict.fromkeys([*self.cors_origins, "http://127.0.0.1:3000", *extra]))

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
