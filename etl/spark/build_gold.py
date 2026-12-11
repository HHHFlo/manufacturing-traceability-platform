'''
Nur Orchestrierung

def main():
    build_traceability_fact()
    build_quality_kpis()
    build_machine_kpis()
    build_spc_metrics()

'''

from pyspark.sql import SparkSession

from etl.config import CFG

from etl.spark.build_traceability_facts import build_traceability_facts
from etl.spark.build_quality_kpis import build_quality_kpis
from etl.spark.build_machine_kpis import build_machine_kpis
from etl.spark.build_spc_metrics import build_spc_metrics


def main():

    spark = (
        SparkSession.builder
        .appName(CFG["app_name"])
        .getOrCreate()
    )

    production_df = spark.read.parquet(
        CFG["silver_production_dir"]
    )

    measurements_df = spark.read.parquet(
        CFG["silver_measurements_dir"]
    )

    traceability_df = build_traceability_facts(
        production_df,
        measurements_df
    )

    quality_kpis_df = build_quality_kpis(
        measurements_df
    )

    machine_kpis_df = build_machine_kpis(
        traceability_df,
        production_df
    )

    spc_metrics_df = build_spc_metrics(
        measurements_df
    )

    traceability_df.write.mode("overwrite").parquet(
        f"{CFG['gold_dir']}/traceability_fact"
    )

    quality_kpis_df.write.mode("overwrite").parquet(
        f"{CFG['gold_dir']}/quality_kpis"
    )

    machine_kpis_df.write.mode("overwrite").parquet(
        f"{CFG['gold_dir']}/machine_kpis"
    )

    spc_metrics_df.write.mode("overwrite").parquet(
        f"{CFG['gold_dir']}/spc_metrics"
    )

if __name__ == "__main__":
    main()