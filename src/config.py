from functools import lru_cache
from typing import Optional

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class BrokerSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="RABBITMQ_")

    default_user: str = "engine"
    default_pass: SecretStr = Field(default="engine_secret")
    host: str = "rabbitmq"
    port: int = 5672
    management_port: int = 15672
    vhost: str = "/"

    @property
    def broker_url(self) -> str:
        password = self.default_pass.get_secret_value()
        return f"amqp://{self.default_user}:{password}@{self.host}:{self.port}{self.vhost}"


class BackendSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="REDIS_")

    host: str = "redis"
    port: int = 6379
    db: int = 0
    password: Optional[SecretStr] = None

    @property
    def result_backend_url(self) -> str:
        if self.password:
            pw = self.password.get_secret_value()
            return f"redis://:{pw}@{self.host}:{self.port}/{self.db}"
        return f"redis://{self.host}:{self.port}/{self.db}"


class CelerySettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CELERY_")

    worker_concurrency: int = 4
    worker_prefetch_multiplier: int = 1
    task_soft_time_limit: int = 300
    task_time_limit: int = 600
    task_max_retries: int = 3


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    broker: BrokerSettings = Field(default_factory=BrokerSettings)
    backend: BackendSettings = Field(default_factory=BackendSettings)
    celery: CelerySettings = Field(default_factory=CelerySettings)
    log_level: str = "INFO"
    log_format: str = "console"


@lru_cache
def get_settings() -> Settings:
    return Settings()
