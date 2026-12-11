import streamlit as st
import plotly.express as px

from services.dataloader import (
    load_last_airflow_run_text,
    load_traceability
)

st.title("📊 Root Cause Analysis")

df = load_traceability()

last_airflow_run_text = load_last_airflow_run_text()

st.caption(
    f"Last Airflow workflow start: **{last_airflow_run_text}**"
)

# ==================================================
# Filters
# ==================================================

col1, col2 = st.columns(2)

with col1:
    product_type = st.selectbox(
        "Product Type",
        ["All", "L", "M", "H"]
    )

with col2:
    process_parameter = st.selectbox(
        "Process Parameter",
        [
            "Tool Wear",
            "Process Temperature",
            "Air Temperature",
            "Rotational Speed"
        ]
    )

# ==================================================
# Configuration
# ==================================================

process_parameters = {
    "Tool Wear": "tool_wear",
    "Process Temperature": "process_temperature",
    "Air Temperature": "air_temperature",
    "Rotational Speed": "rpm"
}

features = {
    "Inner Diameter": "inner_diameter",
    "Outer Diameter": "outer_diameter",
    "Flatness": "flatness",
    "Thickness": "thickness"
}

x_col = process_parameters[process_parameter]

# ==================================================
# Filter Data
# ==================================================

filtered_df = df.copy()

if product_type != "All":
    filtered_df = filtered_df[
        filtered_df["product_type"] == product_type
    ].copy()

# ==================================================
# Display Mode
# ==================================================

display_mode = st.radio(
    "Measurement Display",
    ["Actual Value", "Deviation from Nominal"],
    horizontal=True
)

st.caption(
    f"Measurements: {len(filtered_df)}"
)

# ==================================================
# Create Four Scatter Plots
# ==================================================

for feature_name, feature in features.items():

    actual_col = f"{feature}_actual"
    nominal_col = f"{feature}_nominal"

    plot_df = filtered_df.copy()

    if display_mode == "Deviation from Nominal":

        plot_df["measurement_value"] = (
            plot_df[actual_col]
            - plot_df[nominal_col]
        )

        y_label = "Deviation from Nominal [mm]"

    else:

        plot_df["measurement_value"] = (
            plot_df[actual_col]
        )

        y_label = f"{feature_name} [mm]"

    plot_df = plot_df.dropna(
        subset=[x_col, "measurement_value"]
    )

    st.subheader(feature_name)

    if plot_df.empty:
        st.info("No measurements available.")
        continue

    fig = px.scatter(
        plot_df,
        x=x_col,
        y="measurement_value",
        color="inspection_result",
        color_discrete_map={
            "PASS": "green",
            "FAIL": "red"
        },
        hover_data=[
            "product_id",
            "machine_id",
            "product_type",
            actual_col,
            nominal_col
        ],
        labels={
            x_col: process_parameter,
            "measurement_value": y_label
        },
        opacity=0.6
    )

    if display_mode == "Deviation from Nominal":

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color="blue",
            annotation_text="Nominal"
        )

    fig.update_layout(
        height=400,
        margin=dict(
            l=20,
            r=20,
            t=20,
            b=20
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )