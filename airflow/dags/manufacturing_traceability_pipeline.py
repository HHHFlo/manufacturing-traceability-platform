from __future__ import annotations

import pendulum
from datetime import datetime, timedelta, timezone
from pathlib import Path

from airflow.sdk import dag, task
from airflow.providers.standard.operators.bash import BashOperator


PROJECT = "/opt/airflow/project"
LAST_RUN_FILE = Path(PROJECT) / "checkpoints" / "last_airflow_run.txt"

DEFAULT_ARGS = {
    "retries": 2,
    "retry_delay": timedelta(minutes=1),
    "retry_exponential_backoff": True,
}


@dag(
    dag_id="manufacturing_traceability",
    schedule="@hourly",
    start_date=pendulum.datetime(
        2026,
        12,
        1,
        tz="UTC"
    ),
    catchup=False,
    default_args=DEFAULT_ARGS,
    tags=["manufacturing", "traceability"],
)


def manufacturing_traceability():

    extract_production = BashOperator(
        task_id="extract_production",
        bash_command=(
            f"cd {PROJECT} && "
            f"python -m etl.extract.extract_production"
        )
    )

    ingest_measurements = BashOperator(
        task_id="ingest_measurements",
        bash_command=(
            f"cd {PROJECT} && "
            f"python -m etl.extract.ingest_measurements"
        )
    )

    silver_production = BashOperator(
        task_id="silver_production",
        bash_command=(
            f"cd {PROJECT} && "
            f"python -m etl.spark.build_silver_production"
        )
    )

    silver_measurements = BashOperator(
        task_id="silver_measurements",
        bash_command=(
            f"cd {PROJECT} && "
            f"python -m etl.spark.build_silver_measurements"
        )
    )

    gold = BashOperator(
        task_id="gold",
        bash_command=(
            f"cd {PROJECT} && "
            f"python -m etl.spark.build_gold"
        )
    )

    @task
    def record_workflow_start():
        LAST_RUN_FILE.parent.mkdir(parents=True, exist_ok=True)
        LAST_RUN_FILE.write_text(
            datetime.now(timezone.utc).isoformat(),
            encoding="utf-8",
        )

    record_run = record_workflow_start()

    record_run >> [extract_production, ingest_measurements]
    [extract_production, ingest_measurements] >> silver_production
    silver_production >> silver_measurements >> gold


manufacturing_traceability()