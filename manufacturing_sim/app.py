import pandas as pd
import os, time, random
import psycopg2
from datetime import datetime, timezone
from random import randint
from shared.ai4i_loader import load_ai4i_dataset
import requests

pw_for_test = "mesSecret123"

DB_CONN = (
    f"host={os.getenv('DB_HOST', 'localhost')} "
    f"port={os.getenv('DB_PORT', '5433')} "
    f"dbname={os.getenv('DB_NAME', 'mes')} " 
    f"user={os.getenv('DB_USER', 'mes')} "
    f"password={os.getenv('DB_PASSWORD', pw_for_test)}"
)
ai4i_csv = os.environ.get("DATA_PATH", "data") + "/ai4i2020.csv"
CMM_API_KEY = os.environ.get("CMM_API_KEY", "0815")
CMM_API_URL = os.getenv("CMM_API_URL", "http://cmm_sim")
CMM_API_PORT = os.getenv("CMM_API_PORT", "8000")

conn = psycopg2.connect(DB_CONN)
def write_to_db(conn, product: dict) -> None:
    """Insert one product and its line items into the databese."""
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO production_events (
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
            VALUES (
                %(udi)s, 
                %(product_id)s, 
                %(product_type)s, 
                %(air_temperature)s, 
                %(process_temperature)s, 
                %(rotational_speed)s,
                %(torque)s,
                %(tool_wear)s,
                %(machine_failure)s,
                %(twf)s,
                %(hdf)s,
                %(pwf)s,
                %(osf)s,
                %(rnf)s,
                %(machine_id)s,
                %(production_time)s
            )
            """,
            product,
        )
    conn.commit()

def send_measuring_order(product: dict) -> None:
    """Sending a measuring order to the CMM siumulation service."""
    endpoint = "order"
    url = f"{CMM_API_URL}:{CMM_API_PORT}/{endpoint}"
    headers = {
    "X-API-Key": CMM_API_KEY
    } 
    max_retries = 3
    body = {
        "machine_id": product["machine_id"],
        "product_id": product["product_id"],
        "product_type": product["product_type"],
        "air_temperature": product["air_temperature"],
        "process_temperature": product["process_temperature"],
        "rotational_speed": product["rotational_speed"],
        "torque": product["torque"],
        "tool_wear": product["tool_wear"]
    }
    for attempt in range(max_retries):
        try:
            response = requests.post(
                url,
                headers=headers,
                json=body,
                timeout=10
            )
            response.raise_for_status()  # Raise an error for bad responses (4xx and 5xx)
            if response.status_code == 202:
                print(f"Measuring order for product {product['product_id']} sent successfully.")
                return response.status_code, response.json()  # Return the status code and JSON if needed
            if attempt < max_retries - 1:
                wait = 2 ** attempt + random.uniform(0, 1)
                print(f"Attempt {attempt + 1} failed. Retrying in {wait:.2f} seconds...")
                time.sleep(wait)  # Wait before retrying
        except requests.RequestException as e:
            return None, f"Error sending measuring order: {e}"

df = load_ai4i_dataset(ai4i_csv)
df = df.tail(1000).copy()

for _, row in df.iterrows():
    product = row.to_dict()
    product['machine_id'] = 'M_01'
    if row['tool_wear'] == 0:
        time.sleep(60 + randint(-10,10))
    product['production_time'] = datetime.now().replace(microsecond=0)
    write_to_db(conn, product)
    status_code, response = send_measuring_order(product)
    if status_code == 202:
        print(f"Measuring order for product {product['product_id']} sent successfully.")

    time.sleep(15)
