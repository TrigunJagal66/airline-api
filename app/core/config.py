from pydantic_settings import BaseSettings
from pydantic import Field, field_validator


class Settings(BaseSettings):
    # Environment
    ENV: str = Field(default="development")

    # Database
    DATABASE_URL: str = Field(..., min_length=1)

    # JWT
    SECRET_KEY: str = Field(..., min_length=32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(..., gt=0)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(..., gt=0)

    # 🔹 Business Rules
    REFUND_WINDOW_HOURS: int = Field(default=24, gt=0)

    @field_validator("DATABASE_URL", "SECRET_KEY", mode="before")
    @classmethod
    def not_empty(cls, value):
        if not value or not str(value).strip():
            raise ValueError("Environment variable must not be empty")
        return value

    @property
    def is_production(self) -> bool:
        return self.ENV.lower() == "production"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
