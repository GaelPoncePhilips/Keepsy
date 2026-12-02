from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str
    PORT: int = 8000
    JWT_SECRET: str
    ACCESS_TOKEN_MINUTOS: int = 15
    REFRESH_TOKEN_DIAS: int = 30
    # Orígenes permitidos por CORS, separados por coma
    CORS_ORIGINS: str = "http://localhost:3000"
    # Archivos subidos: carpeta en disco y URL pública con la que se sirven
    MEDIA_DIR: str = "media"
    MEDIA_URL: str = "http://localhost:8000/media"
    # Cookies de sesión (keepsy_access / keepsy_refresh). En producción con HTTPS: COOKIE_SECURE=true
    COOKIE_SAMESITE: str = "lax"
    COOKIE_SECURE: bool = False
    # GIFs (Giphy). Sin API key, /api/gifs responde 503 y el cliente oculta la pestaña de GIFs
    GIPHY_API_KEY: str | None = None
    GIPHY_RATING: str = "pg-13"
    # Recuperar contraseña: URL pública de la app y SMTP. Sin SMTP_HOST el enlace se escribe en el log del servidor.
    APP_URL: str = "http://localhost:5173"
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = ""

    # Entorno de pruebas (keepsy.gaelcloud.org/test): activa /api/dev/* (cuentas sin contraseña, borrados, pull).
    DEV_MODE: bool = False
    PULL_SCRIPT: str = ""

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()
