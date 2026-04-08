from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    api_host: str = "0.0.0.0"
    api_port: int = 8000

    auth_mode: str = "dev"
    secret_key: str = Field(default="dev_secret_key_change_in_production", repr=False)

    ad_server_ip: str = "127.0.0.1"
    ad_domain: str = "example.com"
    ad_base_dn: str | None = None
    ad_default_ou_dn: str | None = None
    ad_default_group_ou_dn: str | None = None
    ad_user: str = "example\\administrator"
    ad_password: str = Field(default="", repr=False)

    db_server_ip: str = "127.0.0.1"
    db_name: str = "AD_Manage_Center"
    db_user: str = "sa"
    db_password: str = Field(default="", repr=False)
    db_driver: str = "ODBC Driver 17 for SQL Server"

    fs_allowed_roots: str = ""
    fs_sync_roots: str = ""
    fs_acl_backup_dir: str = "runtime/acl_backups"
    fs_sync_max_depth: int = 4
    fs_sync_max_paths: int = 5000


settings = Settings()

