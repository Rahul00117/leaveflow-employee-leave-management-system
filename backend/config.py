from pathlib import Path
import os
import secrets
import json
from datetime import timedelta


BASE_DIR = Path(__file__).resolve().parent


def _load_persisted_secrets():
    secrets_file = BASE_DIR / ".leaveflow_secrets.json"
    if not secrets_file.exists():
        return {}, secrets_file
    try:
        return json.loads(secrets_file.read_text(encoding="utf-8")), secrets_file
    except Exception:
        # If the file is corrupt/unreadable, generate new secrets rather than crashing.
        return {}, secrets_file


def _get_or_create_secret(env_value: str | None, key_name: str, default_length: int = 64) -> str:
    if env_value:
        return env_value

    persisted, secrets_file = _load_persisted_secrets()
    if isinstance(persisted, dict) and key_name in persisted and persisted[key_name]:
        return str(persisted[key_name])

    generated = secrets.token_urlsafe(default_length)
    try:
        if not secrets_file.exists():
            secrets_file.write_text(json.dumps({key_name: generated}, indent=2), encoding="utf-8")
        else:
            current, _ = _load_persisted_secrets()
            if not isinstance(current, dict):
                current = {}
            current[key_name] = generated
            secrets_file.write_text(json.dumps(current, indent=2), encoding="utf-8")
    except Exception:
        # If persistence fails, fall back to runtime secret (may invalidate tokens after restart).
        pass
    return generated


class Config:
    # Load secrets from environment. If not provided, generate a runtime key so the app remains runnable locally.
    # (Token generation + verification must share the same process lifetime keys.)
    SECRET_KEY = _get_or_create_secret(os.environ.get("LEAVEFLOW_SECRET_KEY"), "SECRET_KEY", default_length=64)
    JWT_SECRET_KEY = _get_or_create_secret(
        os.environ.get("LEAVEFLOW_JWT_SECRET_KEY"), "JWT_SECRET_KEY", default_length=64
    )
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'leaveflow.db'}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024
    UPLOAD_FOLDER = str(BASE_DIR / "uploads")
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
    DEFAULT_ADMIN_EMAIL = "admin@company.com"
    DEFAULT_ADMIN_PASSWORD = "Admin@123"
    DEFAULT_ADMIN_NAME = "Super Admin"
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        seconds=int(os.environ.get("LEAVEFLOW_JWT_ACCESS_TOKEN_EXPIRES_SECONDS", 60 * 60 * 24 * 7))
    )


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
