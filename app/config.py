from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Lead Automation API V2"
    DATABASE_URL: str = "sqlite:///./leads.db"
    REDIS_URL: str = "redis://localhost:6379/0"

    WHATSAPP_API_URL: str = ""
    WHATSAPP_API_TOKEN: str = ""
    ENABLE_REAL_WHATSAPP: bool = False

    CRM_WEBHOOK_URL: str = ""
    ENABLE_REAL_CRM: bool = False

    OPENAI_API_KEY: str = ""
    ENABLE_REAL_AI: bool = False

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
