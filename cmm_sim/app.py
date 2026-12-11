from fastapi import FastAPI
from dotenv import load_dotenv
from os import getenv, makedirs
from pydantic import BaseModel
from shared.config import PRODUCTS, REFERENCE_VALUES, MEASUREMENTS_FOLDER
from shared.result_gen import generate_actuals, save_measurement
import random
import json
from datetime import datetime, timezone

#Loading infromation from .env-File
load_dotenv()
api_key = getenv("REGISTER_API_KEY")

#creating instance
app = FastAPI()

#defining class
class MeasuringOrder(BaseModel):
    machine_id: str
    product_id: str
    product_type: str
    air_temperature: float
    process_temperature: float
    rotational_speed: float
    torque: float
    tool_wear: float

from shared.config import PRODUCTS, REFERENCE_VALUES
import random


@app.get("/")
def status():
    return{"status" : "register online"}

@app.post("/order")
def receive_measuring_order(order: MeasuringOrder):
    print(f"Measure product {order.product_id}")
    print(order)

    result = generate_actuals(order)

    save_measurement(result)

    return {
        "status": "accepted",
        "product_id": order.product_id
    }