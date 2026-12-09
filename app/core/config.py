import os
from functools import lru_cache

from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=os.getenv("ENV", ".env"), extra="ignore")

    app_name: str = Field(..., alias="APP_NAME")
    environment: str = Field(..., alias="ENVIRONMENT")
    api_v1_prefix: str = Field(..., alias="APP_V1_PREFIX")

    database_url: str = Field(..., alias="DATABASE_URL")

    jwt_secret_key: str = Field(..., alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(..., alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(..., alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(..., alias="REFRESH_TOKEN_EXPIRE_DAYS")

    allowed_origins: list[str] = Field(..., alias="ALLOWED_ORIGINS")

    auto_create_tables: bool = Field(..., alias="AUTO_CREATE_TABLES")
    base_url: str = Field(..., alias="BASE_URL")

    admin_username: str | None = Field(alias="ADMIN_USERNAME")
    admin_email: str | None = Field(alias="ADMIN_EMAIL")
    admin_password: str | None = Field(alias="ADMIN_PASSWORD")

    # ---- CONFIGURATION MAIL (Optionnels désormais) ----
    mail_username: str | None = Field(alias="MAIL_USERNAME")
    mail_password: str | None = Field(alias="MAIL_PASSWORD")
    mail_from: str | None = Field(alias="MAIL_FROM")
    mail_port: int | None = Field(alias="MAIL_PORT")
    mail_server: str | None = Field(
        default=None,
        validation_alias=AliasChoices("MAIL_SERVER", "MAIL_HOST"),
    )
    mail_from_name: str | None = Field(alias="MAIL_FROM_NAME")
    mail_starttls: bool | None = Field(alias="MAIL_STARTTLS")
    mail_ssl_tls: bool | None = Field(alias="MAIL_SSL_TLS")
    use_credentials: bool | None = Field(alias="USE_CREDENTIALS")
    validate_certs: bool | None = Field(alias="VALIDATE_CERTS")

    enable_mail_notification: bool = Field(..., alias="ENABLE_MAIL_NOTIFICATION")

    @field_validator("*", mode="before")
    @classmethod
    def empty_string_to_none(cls, value):
        if value == "":
            return None
        return value

    @field_validator("mail_from", mode="after")
    @classmethod
    def default_mail_from_to_username(cls, value, info):
        if value is None:
            return info.data.get("mail_username")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
