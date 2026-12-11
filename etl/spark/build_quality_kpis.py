'''
Produced Parts
Measured Parts
Pass Parts
Fail Parts
Fail Rate
Measurement Rate
'''

from pyspark.sql import functions as F


def build_quality_kpis(measurements_df):

    return (
        measurements_df
        .groupBy("product_type")
        .agg(
            F.count("*").alias("measured_parts"),

            F.sum(
                F.when(
                    F.col("inspection_result") == "PASS",
                    1
                ).otherwise(0)
            ).alias("pass_parts"),

            F.sum(
                F.when(
                    F.col("inspection_result") == "FAIL",
                    1
                ).otherwise(0)
            ).alias("fail_parts")
        )
        .withColumn(
            "pass_rate",
            F.round(
                F.col("pass_parts")
                / F.col("measured_parts")
                * 100,
                2
            )
        )
        .withColumn(
            "fail_rate",
            F.round(
                F.col("fail_parts")
                / F.col("measured_parts")
                * 100,
                2
            )
        )
    )