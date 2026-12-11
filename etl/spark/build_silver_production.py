from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from etl.config import CFG


def build_silver_production() -> None:

    spark = (
        SparkSession.builder
        .appName(CFG["app_name"])
        .master("local[*]")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    bronze_df = spark.read.parquet(
        CFG["bronze_production_dir"]
    )

    production_df = (
        bronze_df
        .withColumnRenamed("udi", "uid")
        .withColumnRenamed("product_id", "product_id")
        .withColumnRenamed("product_type", "product_type")
        .withColumnRenamed("air_temperature", "air_temperature")
        .withColumnRenamed("process_temperature", "process_temperature")
        .withColumnRenamed("tool_wear", "tool_wear")
        .withColumnRenamed("rotational_speed", "rpm")
        .withColumnRenamed("torque", "torque")
        .withColumnRenamed("production_time", "timestamp_created")
        .withColumnRenamed("machine_failure", "machine_failure")
        .withColumnRenamed("twf", "twf")
        .withColumnRenamed("hdf", "hdf")
        .withColumnRenamed("pwf", "pwf")
        .withColumnRenamed("osf", "osf")
        .withColumnRenamed("rnf", "rnf")
        .withColumnRenamed("machine_id", "machine_id")
        .withColumnRenamed("ingested_at", "ingested_at")
    )

    invalid_df = production_df.filter(
        (
            F.col("product_id").isNull()
        ) |
        (
            F.col("machine_id").isNull()
        ) |
        (
            F.col("timestamp_created").isNull()
        ) |
        (
            ~F.col("product_type").isin("L", "M", "H")
        ) |
        (
            ~F.col("machine_id").rlike("^M.*")
        )
    )

    quarantine_df = (
        invalid_df
        .withColumn(
            "reason",
            F.lit("manufacturing_validation_failed")
        )
    )

    valid_df = production_df.subtract(invalid_df)

    valid_df.write \
        .mode("overwrite") \
        .parquet(CFG["silver_production_dir"])

    quarantine_df.write \
        .mode("overwrite") \
        .json(
            "medallion/silver/quarantine/production_events"
        )

    total_records = production_df.count()
    valid_records = valid_df.count()
    quarantine_records = quarantine_df.count()

    print("\n========== SILVER PRODUCTION ==========")
    print(f"Total Records      : {total_records}")
    print(f"Valid Records      : {valid_records}")
    print(f"Quarantined Records: {quarantine_records}")
    print("=======================================\n")

    spark.stop()


if __name__ == "__main__":
    build_silver_production()