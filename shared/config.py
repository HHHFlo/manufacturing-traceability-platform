PRODUCTS = {
    "L": {
        "inner": {
            "nominal": 5.00,
            "USG": 4.90,
            "OSG": 5.10
        },
        "outer": {
            "nominal": 25.00,
            "USG": 24.80,
            "OSG": 25.20
        },
        "flatness": {
            "nominal": 0.00,
            "USG": 0.00,
            "OSG": 0.20
        },
        "thickness": {
            "nominal": 0.50,
            "USG": 0.47,
            "OSG": 0.53
        }
    },

    "M": {
        "inner": {
            "nominal": 5.00,
            "USG": 4.90,
            "OSG": 5.10
        },
        "outer": {
            "nominal": 27.00,
            "USG": 26.80,
            "OSG": 27.20
        },
        "flatness": {
            "nominal": 0.00,
            "USG": 0.00,
            "OSG": 0.20
        },
        "thickness": {
            "nominal": 0.55,
            "USG": 0.52,
            "OSG": 0.58
        }
    },

    "H": {
        "inner": {
            "nominal": 5.00,
            "USG": 4.90,
            "OSG": 5.10
        },
        "outer": {
            "nominal": 29.00,
            "USG": 28.80,
            "OSG": 29.20
        },
        "flatness": {
            "nominal": 0.0,
            "USG": 0.00,
            "OSG": 0.20
        },
        "thickness": {
            "nominal": 0.60,
            "USG": 0.57,
            "OSG": 0.63
        }
    }
}


REFERENCE_VALUES = {
    "air_temperature": 293.15,      # 20°C
    "process_temperature": 310.0,
    "rotational_speed": 1500.0
}

MEASUREMENTS_FOLDER = "data/measurements"
MEDALLION_DIR = "medallion"
MEASUREMENT_DURATION = 10.0 # seconds
CHECKPOINTS_DIR = "checkpoints"