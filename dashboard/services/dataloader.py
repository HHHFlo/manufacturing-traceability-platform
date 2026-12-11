from pathlib import Path
import pandas as pd
import os
from datetime import datetime

MACHINE_KPIS = os.environ.get("MACHINE_KPIS", "/app/data/gold/machine_kpis")
QUALITY_KPIS = os.environ.get("QUALITY_KPIS", "/app/data/gold/quality_kpis")
SPC_METRICS = os.environ.get("SPC_METRICS", "/app/data/gold/spc_metrics")
TRACEABILITY_FACTS = os.environ.get("TRACEABILITY_FACTS", "/app/data/gold/traceability_fact")
MEASUREMENTS_SILVER = os.environ.get("MEASUREMENTS_SILVER", "/app/data/silver/measurements")
LAST_AIRFLOW_RUN_FILE = Path("/app/checkpoints/last_airflow_run.txt")



def load_machine_kpis():
    return pd.read_parquet(
        Path(MACHINE_KPIS)
    )


def load_quality_kpis():
    return pd.read_parquet(
        Path(QUALITY_KPIS)
    )


def load_traceability():
    return pd.read_parquet(
        Path(TRACEABILITY_FACTS)
    )


def load_spc_metrics():
    return pd.read_parquet(
        Path(SPC_METRICS)
    )

def load_measurements():
    return pd.read_parquet(
        Path(MEASUREMENTS_SILVER)
    )

def load_last_airflow_run_text():
    if LAST_AIRFLOW_RUN_FILE.exists():
        last_airflow_run = datetime.fromisoformat(
            LAST_AIRFLOW_RUN_FILE.read_text(encoding="utf-8").strip()
        ).astimezone()
        last_airflow_run_text = last_airflow_run.strftime("%Y-%m-%d %H:%M:%S %Z")
    else:
        last_airflow_run_text = "No successful run recorded yet"
    return last_airflow_run_text