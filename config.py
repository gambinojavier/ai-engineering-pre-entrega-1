from typing import Literal
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8",
                                      extra="ignore", hide_input_in_errors=True)

    llm_provider: Literal["openai", "anthropic", "gemini", "mock"] = "mock"

    openai_api_key: SecretStr | None = None
    openai_model: str = Field(default="gpt-4.1-mini", min_length=1)
    anthropic_api_key: SecretStr | None = None
    anthropic_model: str = Field(default="claude-haiku-4-5", min_length=1)
    gemini_api_key: SecretStr | None = None
    gemini_model: str = Field(default="gemini-3.5-flash-lite", min_length=1)

    timeout_seconds: float = Field(default=30, gt=0, allow_inf_nan=False)
    max_attempts: int = Field(default=3, ge=1)


settings = Settings()


class ConfigError(ValueError):
    pass


def obtener_clave(clave: SecretStr | None, variable: str) -> str:
    # Solo se descubre el secreto al pasarlo al SDK.
    if clave is None or not clave.get_secret_value().strip():
        raise ConfigError(f"Falta {variable} en el .env")
    return clave.get_secret_value()
