from pyspark.sql import functions as F


def build_traceability_facts(
    production_df,
    measurements_df
):

    return (
        production_df.alias("p")
        .join(
            measurements_df.alias("m"),
            on="product_id",
            how="left"
        )
        .select(
            "product_id",

            F.col("p.machine_id").alias("machine_id"),
            F.col("p.product_type").alias("product_type"),

            "timestamp_created",

            F.col("m.timestamp").alias(
                "inspection_timestamp"
            ),

            "air_temperature",
            "process_temperature",
            "rpm",
            "torque",
            "tool_wear",

            "machine_failure",
            "twf",
            "hdf",
            "pwf",
            "osf",
            "rnf",

            # Inner Diameter
            "inner_diameter_nominal",
            "inner_diameter_USG",
            "inner_diameter_OSG",
            "inner_diameter_actual",
            "inner_diameter_in_tolerance",

            # Outer Diameter
            "outer_diameter_nominal",
            "outer_diameter_USG",
            "outer_diameter_OSG",
            "outer_diameter_actual",
            "outer_diameter_in_tolerance",
            # Flatness
            "flatness_nominal",
            "flatness_USG",
            "flatness_OSG",
            "flatness_actual",
            "flatness_in_tolerance",

            # Thickness
            "thickness_nominal",
            "thickness_USG",
            "thickness_OSG",
            "thickness_actual",
            "thickness_in_tolerance",

            "inspection_result"
        )
    )