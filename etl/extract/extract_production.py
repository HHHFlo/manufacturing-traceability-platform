# Extract production_events from PostgreSQL into the Bronze Parquet layer.

import os
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
import psycopg2
from etl.config import CFG

print(CFG)

def main() -> None:
    """Read production_events from PostgreSQL and write a Bronze Parquet file."""
    bronze_dir = Path(CFG["bronze_production_dir"])
    bronze_dir.mkdir(parents=True, exist_ok=True)
    output_file = bronze_dir / "production_events.parquet"

    host = CFG["db_host"]
    port = int(CFG["db_port"])
    dbname = CFG["db_name"]
    user = CFG["db_user"]
    password = CFG["db_password"]
    connect_timeout = int(CFG.get("db_connect_timeout", 5))

    try:
        # Set client encoding on the connection after connect or via env before import
        with closing(
            psycopg2.connect(
                host=host,
                port=port,
                dbname=dbname,
                user=user,
                password=password,
                connect_timeout=connect_timeout,
            )
        ) as conn:
            with conn:
                with conn.cursor() as cur:
                    cur.execute("SET client_encoding TO 'UTF8';")
                    cur.execute("SELECT * FROM production_events;")
                    rows = cur.fetchall()
                    columns = [desc.name for desc in cur.description]

        df = pd.DataFrame(rows, columns=columns)
        if "production_time" in df.columns:
            df["production_time"] = df["production_time"].apply(
                lambda val: val.isoformat() if pd.notna(val) else None
            )
        df["ingested_at"] = datetime.now(timezone.utc).isoformat()


        df.to_parquet(output_file, engine="pyarrow", index=False)
        print(
            f"[INFO] Extracted {len(df)} row(s) to '{output_file}'",
            flush=True,
        )
    except Exception as exc:
        print(
            f"[ERROR] Failed to extract production_events from {host}:{port}/{dbname}: {exc}",
            flush=True,
        )
        raise


if __name__ == "__main__":
    main()