from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AnyUrl

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    DATABASE_URL: AnyUrl
    API_TITLE: str = "Contacts API"
    API_VERSION: str = "1.0.0"

settings = Settings()
