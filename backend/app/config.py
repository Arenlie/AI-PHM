from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+psycopg2://phm:phm123456@localhost:5432/aii_phm"
    SECRET_KEY: str = "change-me"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    HEALTH_FEATURE_INTERVAL_SECONDS: int = 1
    HEALTH_WAVEFORM_ARCHIVE_INTERVAL_SECONDS: int = 600

    class Config:
        env_file = ".env"


settings = Settings()
