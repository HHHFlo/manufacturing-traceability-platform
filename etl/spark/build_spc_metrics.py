'''
Cp
Cpk
Pp
Ppk
Mean
StdDev
'''

from pyspark.sql import functions as F
from functools import reduce


FEATURES = [
    (
        "inner_diameter_actual",
        "inner_diameter_USG",
        "inner_diameter_OSG"
    ),
    (
        "outer_diameter_actual",
        "outer_diameter_USG",
        "outer_diameter_OSG"
    ),
    (
        "flatness_actual",
        "flatness_USG",
        "flatness_OSG"
    ),
    (
        "thickness_actual",
        "thickness_USG",
        "thickness_OSG"
    )
]


def build_spc_metrics(measurements_df):

    results = []

    for actual_col, lsl_col, usl_col in FEATURES:

        feature_name = actual_col.replace(
            "_actual",
            ""
        )

        feature_df = (
            measurements_df
            .groupBy("product_type")
            .agg(
                F.avg(actual_col).alias("mean"),
                F.stddev(actual_col).alias("std_dev"),
                F.first(lsl_col).alias("lsl"),
                F.first(usl_col).alias("usl"),
                F.count("*").alias("sample_count")
            )
            .withColumn(
                "feature_name",
                F.lit(feature_name)
            )
            .withColumn(
                "cp",
                F.round(
                    (F.col("usl") - F.col("lsl"))
                    / (6 * F.col("std_dev")),
                    2
                )
            )
            .withColumn(
                "cpk",
                F.round(
                    F.least(
                        (F.col("usl") - F.col("mean"))
                        / (3 * F.col("std_dev")),
                        (F.col("mean") - F.col("lsl"))
                        / (3 * F.col("std_dev"))
                    ),
                    2
                )
            )
            .select(
                "product_type",
                "feature_name",
                "mean",
                "std_dev",
                "cp",
                "cpk",
                "sample_count"
            )
        )

        results.append(feature_df)

    return reduce(
        lambda df1, df2: df1.unionByName(df2),
        results
    )