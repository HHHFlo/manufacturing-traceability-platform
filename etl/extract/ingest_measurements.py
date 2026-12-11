# Ingest new CMM measurement JSON files incrementally into Bronze Parquet
# and route malformed or incomplete records into a Quarantine Parquet dataset.

from datetime import datetime, timezone
import json
from pathlib import Path
import pandas as pd
from etl.config import CFG

REQUIRED_FEATURES = ("inner_diameter", "outer_diameter", "flatness", "thickness")


def load_processed_files(state_file: Path) -> set[str]:
    """Load already processed filenames from state file."""
    if not state_file.exists():
        return set()
    return {
        line.strip()
        for line in state_file.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }


def append_processed_files(state_file: Path, processed: list[str]) -> None:
    """Persist newly processed filenames so subsequent runs stay incremental."""
    if not processed:
        return
    state_file.parent.mkdir(parents=True, exist_ok=True)
    with state_file.open("a", encoding="utf-8") as fh:
        for name in processed:
            fh.write(f"{name}\n")


def evaluate_record(payload: object) -> tuple[bool, str | None]:
    """Validate top-level fields and nested feature objects."""
    if not isinstance(payload, dict):
        return False, "INVALID_JSON_ROOT"
    if not payload.get("product_id"):
        return False, "MISSING_OR_INVALID_PRODUCT_ID"
    if not payload.get("timestamp"):
        return False, "MISSING_OR_INVALID_TIMESTAMP"

    features = payload.get("features")
    if not isinstance(features, dict):
        return False, "MISSING_OR_INVALID_FEATURES"

    for feat in REQUIRED_FEATURES:
        if feat not in features or not isinstance(features[feat], dict):
            return False, f"MISSING_OR_INVALID_FEATURE_{feat.upper()}"

    return True, None


def flatten_measurement(payload: dict, source_file: str, ingested_at: datetime) -> dict:
    """Flatten measurement payload into a tabular row for Bronze Parquet."""
    row: dict = {
        "product_id": payload.get("product_id"),
        "machine_id": payload.get("machine_id"),
        "product_type": payload.get("product_type"),
        "inspection_result": payload.get("inspection_result"),
        "timestamp": payload.get("timestamp"),
        "source_file": source_file,
        "ingested_at": ingested_at,
    }
    features = payload.get("features", {})
    for feat in REQUIRED_FEATURES:
        f_data = features.get(feat, {})
        for metric in ("nominal", "USG", "OSG", "actual", "result"):
            row[f"{feat}_{metric}"] = f_data.get(metric)
    return row


def main() -> None:
    input_dir = Path(CFG["measurements_input_dir"])
    bronze_dir = Path(CFG["bronze_measurements_dir"])
    quarantine_dir = Path(CFG["quarantine_measurements_dir"])
    state_file = Path(CFG["measurements_state_file"])

    bronze_dir.mkdir(parents=True, exist_ok=True)
    quarantine_dir.mkdir(parents=True, exist_ok=True)

    processed_set = load_processed_files(state_file)
    json_files = sorted(input_dir.glob("*.json")) if input_dir.exists() else []
    new_files = [f for f in json_files if f.name not in processed_set]

    print(
        f"[INFO] Found {len(json_files)} JSON file(s), {len(new_files)} new file(s) to ingest.",
        flush=True,
    )

    if not new_files:
        print("[INFO] No new measurement files to process.", flush=True)
        return

    current_time = datetime.now(timezone.utc)
    ingested_at = current_time.isoformat()
    bronze_rows: list[dict] = []
    quarantine_rows: list[dict] = []
    newly_processed: list[str] = []

    for file_path in new_files:
        raw_text = file_path.read_text(encoding="utf-8", errors="replace")
        try:
            payload = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            quarantine_rows.append(
                {
                    "raw_payload": raw_text,
                    "source_file": str(file_path),
                    "ingested_at": ingested_at,
                    "quarantine_reason": f"JSON_DECODE_ERROR: {exc}",
                }
            )
            newly_processed.append(file_path.name)
            continue

        is_valid, reason = evaluate_record(payload)
        if is_valid:
            bronze_rows.append(flatten_measurement(payload, str(file_path), ingested_at))
        else:
            quarantine_rows.append(
                {
                    "raw_payload": json.dumps(payload, ensure_ascii=False),
                    "source_file": str(file_path),
                    "ingested_at": ingested_at,
                    "quarantine_reason": reason,
                }
            )
        newly_processed.append(file_path.name)

    run_tag = current_time.strftime("%Y%m%dT%H%M%SZ")


    if bronze_rows:
        bronze_file = bronze_dir / f"measurements_{run_tag}.parquet"
        pd.DataFrame(bronze_rows).to_parquet(bronze_file, engine="pyarrow", index=False)
        print(f"[INFO] Wrote {len(bronze_rows)} record(s) to '{bronze_file}'", flush=True)

    if quarantine_rows:
        quarantine_file = quarantine_dir / f"quarantine_{run_tag}.parquet"
        pd.DataFrame(quarantine_rows).to_parquet(quarantine_file, engine="pyarrow", index=False)
        print(f"[INFO] Wrote {len(quarantine_rows)} record(s) to '{quarantine_file}'", flush=True)

    append_processed_files(state_file, newly_processed)
    print(f"[INFO] Updated state file '{state_file}' with {len(newly_processed)} file(s).", flush=True)


if __name__ == "__main__":
    main()