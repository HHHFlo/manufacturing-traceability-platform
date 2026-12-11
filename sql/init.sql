-- sql/init.sql - runs once, automatically, on first database boot
CREATE TABLE production_events (
    udi INTEGER NOT NULL,

    product_id VARCHAR(20) PRIMARY KEY,
    product_type VARCHAR(1) NOT NULL,

    air_temperature NUMERIC(6,2) NOT NULL,
    process_temperature NUMERIC(6,2) NOT NULL,
    rotational_speed INTEGER NOT NULL,
    torque NUMERIC(6,2) NOT NULL,
    tool_wear INTEGER NOT NULL,

    machine_failure BOOLEAN NOT NULL,

    twf BOOLEAN NOT NULL,
    hdf BOOLEAN NOT NULL,
    pwf BOOLEAN NOT NULL,
    osf BOOLEAN NOT NULL,
    rnf BOOLEAN NOT NULL,

    machine_id VARCHAR(10) NOT NULL,
    production_time TIMESTAMP NOT NULL
);
