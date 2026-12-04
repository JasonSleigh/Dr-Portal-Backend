from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
	model_config = SettingsConfigDict(
		env_file= "env",
		env_file_encoding="utf-8",
		extra="ignore",
	)

	ENVIRONMENT: Literal["development", "staging", "production"] = "development"
	PROJECT_NAME: str = "DRPortal"

	# Database (keep aligned with src/core/database.py)
	DATABASE_URL: str

	# JWT / Auth settings
	SECRET_KEY: str = Field(..., min_length=32)
	JWT_ALGORITHM: str = "HS256"
	ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, ge=5, le=1440)
	REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, ge=1, le=90)

	@field_validator("SECRET_KEY")
	@classmethod
	def validate_secret_key(cls, value: str, info) -> str:
		env = info.data.get("ENVIRONMENT", "development")
		week_values = {"change-me", "secret", "dev-secret-key", "supersecret"}
		if env != "development" and (value.lower() in week_values or len(value) < 32):
			raise ValueError("SECRET_KEY must be at least 32 characters and not a placeholder outside of development")
		return value

@lru_cache
def get_settings() -> Settings:
	return Settings()

settings = get_settings()