FROM apache/airflow:3.3.0

# Spark needs a JVM even though you invoke it from Python.
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends default-jdk procps \
 && apt-get clean \
 && rm -rf /var/lib/apt/lists/*

# PySpark goes in as the airflow user, into Airflow's Python.
USER airflow
RUN pip install --no-cache-dir pyspark==4.1.2