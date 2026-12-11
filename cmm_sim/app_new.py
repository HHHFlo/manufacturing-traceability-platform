from fastapi import FastAPI, BackgroundTasks
from dotenv import load_dotenv
from os import getenv
from pydantic import BaseModel
from shared.config import PRODUCTS, REFERENCE_VALUES, MEASUREMENTS_FOLDER, MEASUREMENT_DURATION
from shared.result_gen import generate_actuals, save_measurement
import asyncio
import random


# Creating instance
app = FastAPI()

# Lock, maschine is only allowed to measure one product at a time, so we need to lock the measurement process
cmm_lock = asyncio.Lock()

# Defining class
class MeasuringOrder(BaseModel):
    machine_id: str
    product_id: str
    product_type: str
    air_temperature: float
    process_temperature: float
    rotational_speed: float
    torque: float
    tool_wear: float

# Background task to simulate the CMM measurement process
async def run_cmm_simulation(order: MeasuringOrder):

    async with cmm_lock:
        # Simulate measurement duration
        delay = MEASUREMENT_DURATION
        print(f"[{order.product_id}] started cmm-process (duration: {delay:.1f}s)...")
        
        # Non-blocking wait
        await asyncio.sleep(delay)
        
        # Generate measurement results
        result = generate_actuals(order)
        save_measurement(result)


@app.get("/")
def status():
    return {"status": "register online"}

@app.post("/order", status_code=202)
async def receive_measuring_order(order: MeasuringOrder, background_tasks: BackgroundTasks):
    print(f"[{order.product_id}] Incoming order received: {order}")
    
    # Start the background task for the CMM simulation
    background_tasks.add_task(run_cmm_simulation, order)

    return {
        "status": "accepted",
        "product_id": order.product_id
    }