import os, time, sys
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace
import pandas as pd
from shared.ai4i_loader import load_ai4i_dataset
from shared.result_gen import generate_actuals, save_measurement
from shared.config import MEASUREMENTS_FOLDER, MEASUREMENT_DURATION, MEDALLION_DIR, CHECKPOINTS_DIR
from pathlib import Path
import numpy as np
from shutil import rmtree


BASE_DIR = Path(__file__).resolve().parent.parent


ai4i_csv = (
    Path(os.environ.get("DATA_PATH", BASE_DIR / "data"))
    / "ai4i2020.csv"
)
DB_CONN = (
    f"host={os.getenv('DB_HOST', 'localhost')} "
    f"port={os.getenv('DB_PORT', '5433')} "
    f"dbname={os.getenv('DB_NAME', 'mes')} " 
    f"user={os.getenv('DB_USER', 'mes')} "
    f"password={os.getenv('DB_PASSWORD', '')}"
)


def prepare_production_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    - Uses 9000 rows
    - adds column 'production_time'
    - adds column 'machine_id'
    - last row = actual timestamp
    - backwards:
        * std time delay: 5 Sekunden
        * if tool_wear == 0:
            1 minute ± 10 seconds random
    - Only production time 06:00 und 18:00
    - no weekends
    """

    df = df.head(9000).copy()

    # last row = now
    current_time = datetime.now().replace(microsecond=0)

    # check if actual time = valid production time
    current_time = _adjust_to_valid_time(current_time)

    production_times = [None] * len(df)
    production_times[-1] = current_time

    for i in range(len(df) - 2, -1, -1):

        next_time = production_times[i + 1]

        # Delay in case of the following row
        # (bottom up)
        if df.iloc[i + 1]["tool_wear"] == 0:
            delay_seconds = 60 + np.random.randint(-10, 11)
        else:
            delay_seconds = 5

        candidate_time = next_time - timedelta(seconds=delay_seconds)

        production_times[i] = _adjust_backward_to_valid_time(candidate_time)

    df["production_time"] = production_times
    df["machine_id"] = "M_01"

    return df


def _adjust_to_valid_time(ts: datetime) -> datetime:
    """
    bringing timestamp to actual valid production time.
    """
    while True:

        # weekends
        if ts.weekday() >= 5:
            days_back = ts.weekday() - 4
            ts = datetime.combine(
                (ts - timedelta(days=days_back)).date(),
                datetime.min.time()
            ).replace(hour=17, minute=59, second=55)
            continue

        # before production time
        if ts.hour < 6:
            ts = datetime.combine(
                (ts - timedelta(days=1)).date(),
                datetime.min.time()
            ).replace(hour=17, minute=59, second=55)
            continue

        # after production time
        if ts.hour >= 18:
            ts = ts.replace(hour=17, minute=59, second=55)
            continue

        break

    return ts


def _adjust_backward_to_valid_time(ts: datetime) -> datetime:
    """
    going backwards through time:
    - times out of 06:00 - 18:00
    - weekends
    """
    while True:

        # Wochenende
        if ts.weekday() >= 5:
            days_back = ts.weekday() - 4
            ts = datetime.combine(
                (ts - timedelta(days=days_back)).date(),
                datetime.min.time()
            ).replace(hour=17, minute=59, second=55)
            continue

        # Vor 06:00 => auf Vortag 17:59:55 springen
        if ts.hour < 6:
            previous_day = ts.date() - timedelta(days=1)

            ts = datetime.combine(
                previous_day,
                datetime.min.time()
            ).replace(hour=17, minute=59, second=55)
            continue

        break

    return ts

def gen_measurements(data_frame: pd.DataFrame) -> None:
    # Getting every 10th row of dataframe
    df = data_frame.iloc[::10, :].copy()
    for _, row in df.iterrows():
        order = SimpleNamespace(
            machine_id=row["machine_id"],
            product_id=row["product_id"],
            product_type=row["product_type"],
            air_temperature=row["air_temperature"],
            process_temperature=row["process_temperature"],
            rotational_speed=row["rotational_speed"],
            torque=row["torque"],
            tool_wear=row["tool_wear"],
        )
        results = generate_actuals(order)
        results["timestamp"] = str(row["production_time"] + timedelta(seconds=MEASUREMENT_DURATION))
        save_measurement(results)



def empty_directory(path: str | Path) -> None:
    path_obj = Path(path)

    if not path_obj.exists():
        return

    for item in path_obj.rglob("*"):
        if item.is_file() or item.is_symlink():
            item.unlink()




# 1. Connection zu PostgreSQL
conn = psycopg2.connect(DB_CONN)

# 2. load dataset AI4I
df = load_ai4i_dataset(ai4i_csv)
print(f"Imported Dataset '{ai4i_csv}' \n{len(df)} rows")

# 3. preparing the bootstrap dataframe
bootstrap_df = prepare_production_data(df)

# 4. convert to tuples
cols = [
    "udi",
    "product_id",
    "product_type",
    "air_temperature",
    "process_temperature",
    "rotational_speed",
    "torque",
    "tool_wear",
    "machine_failure",
    "twf",
    "hdf",
    "pwf",
    "osf",
    "rnf",
    "machine_id",
    "production_time"
]

rows = bootstrap_df[cols].itertuples(index=False, name=None)

# 5. write to database
cursor = conn.cursor()

# 6. Deleting all rows in the table and resetting the identity sequence
cursor.execute("TRUNCATE TABLE production_events RESTART IDENTITY CASCADE;")

# 7. Inserting the rows into the table using execute_values for efficiency
execute_values(
    cursor,
    """
    INSERT INTO production_events(
        udi,
        product_id,
        product_type,
        air_temperature,
        process_temperature,
        rotational_speed,
        torque,
        tool_wear,
        machine_failure,
        twf,
        hdf,
        pwf,
        osf,
        rnf,
        machine_id,
        production_time
    )
    VALUES %s
    """,
    rows
)

conn.commit()

# 8. delete measurements
print("Resetting measurements...")
empty_directory(MEASUREMENTS_FOLDER)


# 9. generate measurements
gen_measurements(bootstrap_df)

# 10. deleting medallion directories
print("Resetting medallion directories...")
for layer in ["bronze", "silver", "gold"]:
    layer_dir = Path(MEDALLION_DIR) / layer
    layer_dir.mkdir(parents=True, exist_ok=True)
    empty_directory(layer_dir)

# 11. deleting checkpoints
print("Resetting checkpoints...")
checkpoints_dir = Path("checkpoints")
checkpoints_dir.mkdir(parents=True, exist_ok=True)
empty_directory(checkpoints_dir)

# 10. shutdown container

sys.exit(0)