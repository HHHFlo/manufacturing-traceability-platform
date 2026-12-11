from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from etl.config import CFG

METRICS = ["inner_diameter", "outer_diameter", "flatness", "thickness"]


def build_silver_measurements() -> None:
    spark = (
        SparkSession.builder
        .appName(CFG["app_name"])
        .master("local[*]")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    measurements_df = spark.read.parquet(CFG["bronze_measurements_dir"])
    production_df = spark.read.parquet(CFG["silver_production_dir"]).select("product_id").distinct()

    # Hilfsfunktion: Prüft Konsistenz zwischen Messwert, Grenzen und altem PASS/FAIL-String
    def is_metric_invalid(prefix: str):
        actual = F.col(f"{prefix}_actual")
        usg = F.col(f"{prefix}_USG")
        osg = F.col(f"{prefix}_OSG")
        res = F.col(f"{prefix}_result")

        in_bounds = (actual >= usg) & (actual <= osg)
        return (
            actual.isNull() | usg.isNull() | osg.isNull() | res.isNull() |
            (in_bounds & (res != "PASS")) |
            (~in_bounds & (res == "PASS"))
        )

    # 1. Traceability via Left-Join prüfen
    enriched_df = (
        measurements_df.alias("m")
        .join(production_df.alias("p"), on="product_id", how="left")
        .withColumn("has_traceability", F.col("p.product_id").isNotNull())
    )

    # 2. Fehlergründe sammeln
    validated_df = enriched_df.withColumn(
        "errors",
        F.array_compact(
            F.array(
                F.when(F.col("product_id").isNull() | F.col("machine_id").isNull(), F.lit("missing_key_id")),
                F.when(F.col("product_id").isNotNull() & ~F.col("has_traceability"), F.lit("missing_traceability")),
                *[
                    F.when(is_metric_invalid(m), F.lit(f"invalid_{m}"))
                    for m in METRICS
                ]
            )
        )
    )

    # 3. Valid-Daten aufbereiten: PASS/FAIL -> Boolean (in_tolerance) umwandeln
    valid_df = validated_df.filter(F.size("errors") == 0).drop("has_traceability", "errors")

    for m in METRICS:
        valid_df = (
            valid_df
            .withColumn(f"{m}_in_tolerance", F.col(f"{m}_result") == "PASS")
            .drop(f"{m}_result")
        )

    # 4. Quarantine-Daten (behalten Originalwerte zur Fehleranalyse)
    quarantine_df = (
        validated_df.filter(F.size("errors") > 0)
        .withColumn("reason", F.concat_ws(", ", "errors"))
        .drop("has_traceability", "errors")
    )

    valid_df.cache()
    quarantine_df.cache()

    valid_df.write.mode("overwrite").parquet(CFG["silver_measurements_dir"])
    quarantine_df.write.mode("overwrite").json(
        CFG.get("silver_quarantine_measurements_dir", "medallion/silver/quarantine/measurements")
    )

    print("\n========= SILVER MEASUREMENTS =========")
    print(f"Total Records      : {measurements_df.count()}")
    print(f"Valid Records      : {valid_df.count()}")
    print(f"Quarantined Records: {quarantine_df.count()}")
    print("=======================================\n")

    valid_df.unpersist()
    quarantine_df.unpersist()
    spark.stop()


if __name__ == "__main__":
    build_silver_measurements()
