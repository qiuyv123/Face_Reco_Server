import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[2]
SRC_DIR = BASE_DIR / "src"
DEFAULT_ENV_FILE = BASE_DIR / ".env"

load_dotenv(DEFAULT_ENV_FILE)


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _resolve_from_base(path_value: str) -> Path:
    candidate = Path(path_value)
    if candidate.is_absolute():
        return candidate
    return (BASE_DIR / candidate).resolve()


def _normalize_database_url(database_url: str) -> str:
    sqlite_prefix = "sqlite:///"
    if not database_url.startswith(sqlite_prefix):
        return database_url

    sqlite_path = database_url[len(sqlite_prefix):]
    if sqlite_path in {":memory:", ""}:
        return database_url
    if sqlite_path.startswith("/"):
        return database_url

    return f"{sqlite_prefix}{_resolve_from_base(sqlite_path).as_posix()}"


APP_ENV = os.getenv("APP_ENV", "development")
DEBUG = _as_bool(os.getenv("DEBUG"), default=APP_ENV != "production")

SECRET_KEY = os.getenv("SECRET_KEY", "")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60 * 24))

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "change-me")

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))

DEFAULT_DB_PATH = SRC_DIR / "sql_app.db"
DATABASE_URL = _normalize_database_url(
    os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH.as_posix()}")
)

FRONTEND_DIR = _resolve_from_base(os.getenv("FRONTEND_DIR", "src/frontend"))
CORS_ALLOW_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ALLOW_ORIGINS", "*").split(",")
    if origin.strip()
]
CORS_ALLOW_CREDENTIALS = _as_bool(os.getenv("CORS_ALLOW_CREDENTIALS"), default=True)


def validate_production_config() -> None:
    if APP_ENV != "production":
        return

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY must be set in production.")
    if ADMIN_PASSWORD == "change-me":
        raise RuntimeError("ADMIN_PASSWORD must be changed in production.")
