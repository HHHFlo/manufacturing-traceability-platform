from pyspark.sql import functions as F


def build_machine_kpis(traceability_df, production_df):

    # -------------------------------------------------------
    # PRODUCTION COUNTS
    # -------------------------------------------------------

    production_counts = (
        production_df
        .groupBy("machine_id")
        .agg(
            F.countDistinct("product_id").alias(
                "produced_parts"
            )
        )
    )

    # -------------------------------------------------------
    # MACHINE KPIS
    # -------------------------------------------------------

    machine_kpis = (
        traceability_df
        .groupBy("machine_id")
        .agg(
            F.countDistinct("product_id").alias(
                "measured_parts"
            ),

            F.avg("tool_wear").alias(
                "avg_tool_wear"
            ),

            F.avg("torque").alias(
                "avg_torque"
            ),

            F.avg("rpm").alias(
                "avg_rpm"
            ),

            F.sum(
                F.when(
                    F.col("inspection_result") == "FAIL",
                    1
                ).otherwise(0)
            ).alias("fail_parts"),

            F.sum(
                F.when(
                    F.col("machine_failure") == True,
                    1
                ).otherwise(0)
            ).alias("machine_failures"),

            F.sum(
                F.when(
                    F.col("twf") == True,
                    1
                ).otherwise(0)
            ).alias("twf_count"),

            F.sum(
                F.when(
                    F.col("hdf") == True,
                    1
                ).otherwise(0)
            ).alias("hdf_count"),

            F.sum(
                F.when(
                    F.col("pwf") == True,
                    1
                ).otherwise(0)
            ).alias("pwf_count"),

            F.sum(
                F.when(
                    F.col("osf") == True,
                    1
                ).otherwise(0)
            ).alias("osf_count"),

            F.sum(
                F.when(
                    F.col("rnf") == True,
                    1
                ).otherwise(0)
            ).alias("rnf_count")
        )
    )

    # -------------------------------------------------------
    # JOIN PRODUCTION AND MACHINE KPIS
    # -------------------------------------------------------

    result = (
        production_counts
        .join(
            machine_kpis,
            on="machine_id",
            how="left"
        )
        .fillna(0)
    )

    # -------------------------------------------------------
    # FAIL RATE
    # -------------------------------------------------------

    result = result.withColumn(
        "fail_rate",
        F.when(
            F.col("measured_parts") > 0,
            F.round(
                F.col("fail_parts")
                / F.col("measured_parts") * 100,
                2
            )
        ).otherwise(F.lit(0.0))
    )

    # -------------------------------------------------------
    # INSPECTION RATE
    # -------------------------------------------------------

    result = result.withColumn(
        "inspection_rate",
        F.when(
            F.col("produced_parts") > 0,
            F.round(
                F.col("measured_parts")
                / F.col("produced_parts") * 100,
                2
            )
        ).otherwise(F.lit(0.0))
    )

    return result