import os
from pathlib import Path

# Optional: load variables from .env if present (safe in Airflow if env vars are already set)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

PROJECT_ROOT = Path(__file__).resolve().parents[1]  # etl/


def _env_path(key: str, default_rel: str) -> str:
    raw = os.getenv(key)
    if raw:
        p = Path(raw)
        return str(p if p.is_absolute() else (PROJECT_ROOT / p).resolve())
    return str((PROJECT_ROOT / default_rel).resolve())


CFG = {
    "app_name": os.getenv("SPARK_APP_NAME", "mes-medallion-etl"),

    # Input & state paths
    "measurements_input_dir": _env_path("MEASUREMENTS_INPUT_DIR", "data/measurements"),
    "measurements_state_file": _env_path("MEASUREMENTS_STATE_FILE", "checkpoints/measurements_ingested.txt"),

    # Medallion: Bronze & Quarantine
    "bronze_measurements_dir": _env_path("BRONZE_MEASUREMENTS_DIR", "medallion/bronze/measurements"),
    "quarantine_measurements_dir": _env_path("QUARANTINE_MEASUREMENTS_DIR", "medallion/bronze/measurements_quarantine"),
    "bronze_production_dir": _env_path("BRONZE_PRODUCTION_DIR", "medallion/bronze/production_events"),

    # Medallion: Silver & Gold (Spark)
    "silver_measurements_dir": _env_path("SILVER_MEASUREMENTS_DIR", "medallion/silver/measurements"),
    "silver_production_dir": _env_path("SILVER_PRODUCTION_DIR", "medallion/silver/production_events"),
    "gold_dir": _env_path("GOLD_DIR", "medallion/gold"),

    # PostgreSQL connection settings
    "db_host": os.getenv("DB_HOST", "localhost"),
    "db_port": int(os.getenv("DB_PORT", "5433")),
    "db_name": os.getenv("DB_NAME", "mes"),
    "db_user": os.getenv("DB_USER", "mes"),
    "db_password": os.getenv("DB_PASSWORD", ""),
    "db_connect_timeout": int(os.getenv("DB_CONNECT_TIMEOUT", "5")),
}