import json
from datetime import datetime
from pathlib import Path
from shared.config import PRODUCTS, REFERENCE_VALUES, MEASUREMENTS_FOLDER
import random

PRECISION = 6

def generate_actuals(order):

    spec = PRODUCTS[order.product_type]

    air_delta = (
        order.air_temperature
        - REFERENCE_VALUES["air_temperature"]
    )

    process_delta = (
        order.process_temperature
        - REFERENCE_VALUES["process_temperature"]
    )

    rpm_delta = (
        order.rotational_speed
        - REFERENCE_VALUES["rotational_speed"]
    )

    # -----------------------
    # Inner Diameter
    # -----------------------

    inner = spec["inner"]["nominal"]

    inner -= air_delta * 0.002
    inner += process_delta * 0.003
    inner += rpm_delta * 0.00001
    inner -= order.tool_wear * 0.00020

    inner += random.normalvariate(-0.002, 0.002)
    inner = round(inner, PRECISION)

    # -----------------------
    # Outer Diameter
    # -----------------------

    outer = spec["outer"]["nominal"]

    outer -= air_delta * 0.003
    outer -= process_delta * 0.004
    outer -= rpm_delta * 0.00001
    outer += order.tool_wear * 0.00030

    outer += random.normalvariate(-0.003, 0.003)
    outer = round(outer, PRECISION)
    # -----------------------
    # Flatness
    # -----------------------

    flatness = 0.075

    flatness += abs(process_delta) * 0.002
    flatness += order.tool_wear * 0.00015

    flatness += random.normalvariate(0.000, 0.005)
    flatness = round(flatness, PRECISION)

    # -----------------------
    # Thickness
    # -----------------------

    thickness = spec["thickness"]["nominal"]

    thickness += random.normalvariate(0, 0.01)
    thickness = round(thickness, PRECISION)

    # -----------------------
    # PASS / FAIL
    # -----------------------

    inner_result = "PASS"
    outer_result = "PASS"
    flatness_result = "PASS"
    thickness_result = "PASS"
    inspection_result = "PASS"

    if not (
        spec["inner"]["USG"]
        <= inner
        <= spec["inner"]["OSG"]
    ):
        inner_result = "FAIL"
        inspection_result = "FAIL"

    if not (
        spec["outer"]["USG"]
        <= outer
        <= spec["outer"]["OSG"]
    ):
        outer_result = "FAIL"
        inspection_result = "FAIL"

    if not (
        spec["flatness"]["USG"]
        <= flatness
        <= spec["flatness"]["OSG"]
    ):
        flatness_result = "FAIL"
        inspection_result = "FAIL"

    if not (
        spec["thickness"]["USG"]
        <= thickness
        <= spec["thickness"]["OSG"]
    ):
        thickness_result = "FAIL"
        inspection_result = "FAIL"

    

    result = {
        "product_id": order.product_id,
        "machine_id": order.machine_id,
        "product_type": order.product_type,

        "features": {

            "inner_diameter": {
                "nominal": spec["inner"]["nominal"],
                "USG": spec["inner"]["USG"],
                "OSG": spec["inner"]["OSG"],
                "actual": inner,
                "result": inner_result
            },

            "outer_diameter": {
                "nominal": spec["outer"]["nominal"],
                "USG": spec["outer"]["USG"],
                "OSG": spec["outer"]["OSG"],
                "actual": outer,
                "result": outer_result
            },

            "flatness": {
                "nominal": spec["flatness"]["nominal"],
                "USG": spec["flatness"]["USG"],
                "OSG": spec["flatness"]["OSG"],
                "actual": flatness,
                "result": flatness_result
            },

            "thickness": {
                "nominal": spec["thickness"]["nominal"],
                "USG": spec["thickness"]["USG"],
                "OSG": spec["thickness"]["OSG"],
                "actual": thickness,
                "result": thickness_result
            }
        },

        "inspection_result": inspection_result,
        "timestamp": str(datetime.now().replace(microsecond=0))
    }
    print(f"Measurement generated for product {order.product_id}: {result}")
    return result
    

def save_measurement(result):
    measurements_folder = Path(MEASUREMENTS_FOLDER)
    measurements_folder.mkdir(parents=True, exist_ok=True)
    filename = measurements_folder / f"measurement_{result['product_id']}.json"

    with filename.open("w") as f:
        json.dump(
            result,
            f,
            indent=4
        )
        print(f"[{result['product_id']}] Measurement saved to {filename}")