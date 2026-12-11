import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from html import escape

from services.dataloader import (
    load_last_airflow_run_text,
    load_spc_metrics,
    load_traceability
)


# ==================================================
# Page Header
# ==================================================

st.title("📈 SPC Dashboard")

spc_df = load_spc_metrics()
traceability_df = load_traceability()

last_airflow_run_text = load_last_airflow_run_text()

st.caption(
    f"Last Airflow workflow start: **{last_airflow_run_text}**"
)


# ==================================================
# Data Preparation
# ==================================================

if spc_df.empty:
    st.warning("No SPC metrics available.")
    st.stop()

if traceability_df.empty:
    st.warning("No traceability data available.")
    st.stop()

for col in ["timestamp_created", "inspection_timestamp"]:
    if col in traceability_df.columns:
        traceability_df[col] = pd.to_datetime(
            traceability_df[col],
            errors="coerce"
        )


# ==================================================
# Feature Mapping
# ==================================================

feature_mapping = {
    "inner_diameter": {
        "actual": "inner_diameter_actual",
        "lsl": "inner_diameter_USG",
        "usl": "inner_diameter_OSG",
        "nominal": "inner_diameter_nominal",
    },
    "outer_diameter": {
        "actual": "outer_diameter_actual",
        "lsl": "outer_diameter_USG",
        "usl": "outer_diameter_OSG",
        "nominal": "outer_diameter_nominal",
    },
    "flatness": {
        "actual": "flatness_actual",
        "lsl": "flatness_USG",
        "usl": "flatness_OSG",
        "nominal": "flatness_nominal",
    },
    "thickness": {
        "actual": "thickness_actual",
        "lsl": "thickness_USG",
        "usl": "thickness_OSG",
        "nominal": "thickness_nominal",
    }
}


# ==================================================
# Product Type Filter
# ==================================================

product_types = sorted(
    spc_df["product_type"].dropna().unique()
)

if len(product_types) == 0:
    st.warning("No product types available.")
    st.stop()

product_type = st.selectbox(
    "Product Type",
    product_types
)

spc_filtered = spc_df[
    spc_df["product_type"] == product_type
].copy()

traceability_filtered = traceability_df[
    traceability_df["product_type"] == product_type
].copy()


# ==================================================
# SPC Overview
# ==================================================

st.subheader("Process Capability Overview")

st.dataframe(
    spc_filtered[
        [
            "feature_name",
            "cp",
            "cpk",
            "mean",
            "std_dev",
            "sample_count"
        ]
    ],
    use_container_width=True,
    hide_index=True
)


# ==================================================
# Feature Selection
# ==================================================

available_features = [
    feature
    for feature in spc_filtered["feature_name"].dropna().unique()
    if feature in feature_mapping
]

if not available_features:
    st.warning("No supported features available.")
    st.stop()

feature = st.selectbox(
    "Feature",
    available_features
)

feature_spc = spc_filtered[
    spc_filtered["feature_name"] == feature
].iloc[0]

mapping = feature_mapping[feature]

actual_col = mapping["actual"]
lsl_col = mapping["lsl"]
usl_col = mapping["usl"]
nominal_col = mapping["nominal"]


# ==================================================
# Measurement Count Filter
# ==================================================

st.subheader("Measurement Selection")

traceability_filtered[actual_col] = pd.to_numeric(
    traceability_filtered[actual_col],
    errors="coerce"
)

traceability_filtered = traceability_filtered.dropna(
    subset=[
        "inspection_timestamp",
        actual_col
    ]
)

# Newest measurements first

traceability_filtered = traceability_filtered.sort_values(
    "inspection_timestamp",
    ascending=False
)

total_measurements = len(traceability_filtered)

if total_measurements == 0:
    st.warning(
        "No valid measurements available "
        "for the selected product type and feature."
    )
    st.stop()

measurement_count = st.number_input(
    "Number of Measurements",
    min_value=1,
    max_value=total_measurements,
    value=min(50, total_measurements),
    step=10,
    help="Number of latest measurements displayed in all charts."
)

# Select latest N measurements

feature_df = traceability_filtered.head(
    measurement_count
).copy()

# Chronological order for charts

feature_df = feature_df.sort_values(
    "inspection_timestamp"
).reset_index(drop=True)

st.caption(
    f"Showing the latest {len(feature_df)} "
    f"of {total_measurements} measurements"
)


# ==================================================
# KPI Cards
# ==================================================

st.subheader("Process Capability KPIs")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        "Cp",
        round(feature_spc["cp"], 2)
        if pd.notna(feature_spc["cp"])
        else "N/A"
    )

with col2:
    st.metric(
        "Cpk",
        round(feature_spc["cpk"], 2)
        if pd.notna(feature_spc["cpk"])
        else "N/A"
    )

with col3:
    st.metric(
        "Mean",
        round(feature_spc["mean"], 4)
        if pd.notna(feature_spc["mean"])
        else "N/A"
    )

with col4:
    st.metric(
        "Std Dev",
        round(feature_spc["std_dev"], 4)
        if pd.notna(feature_spc["std_dev"])
        else "N/A"
    )

with col5:
    st.metric(
        "Samples",
        int(feature_spc["sample_count"])
        if pd.notna(feature_spc["sample_count"])
        else "N/A"
    )

st.caption(
    "KPI values are calculated in the Gold layer "
    "and represent the complete SPC dataset."
)


# ==================================================
# Selected Measurement Statistics
# ==================================================

values = feature_df[actual_col]

mean_value = values.mean()
std_value = values.std()

if pd.notna(std_value):
    ucl = mean_value + 3 * std_value
    lcl = mean_value - 3 * std_value
else:
    ucl = None
    lcl = None

# Specification limits

lsl_values = pd.to_numeric(
    feature_df[lsl_col],
    errors="coerce"
).dropna()

usl_values = pd.to_numeric(
    feature_df[usl_col],
    errors="coerce"
).dropna()

lsl = (
    lsl_values.iloc[0]
    if not lsl_values.empty
    else None
)

usl = (
    usl_values.iloc[0]
    if not usl_values.empty
    else None
)


# ==================================================
# Measurement Details Hover
# ==================================================

# Only the same five columns as in Measurement Details

detail_columns = [
    "product_id",
    "machine_id",
    "inspection_timestamp",
    actual_col,
    "inspection_result"
]

detail_columns = [
    col
    for col in detail_columns
    if col in feature_df.columns
]


def format_hover_value(value):

    if pd.isna(value):
        return "N/A"

    if isinstance(value, pd.Timestamp):
        return escape(
            value.strftime("%Y-%m-%d %H:%M:%S")
        )

    if isinstance(value, float):
        return f"{value:.4f}"

    return escape(str(value))


def create_hover_text(df):

    hover_text = []

    for _, row in df.iterrows():

        details = []

        for col in detail_columns:

            value = format_hover_value(row[col])

            details.append(
                f"<b>{escape(str(col))}:</b> {value}"
            )

        hover_text.append(
            "<br>".join(details)
        )

    return hover_text


hover_text = create_hover_text(feature_df)


# ==================================================
# Histogram + Control Chart
# ==================================================

st.subheader("Measurement Distribution & Control Chart")

left, right = st.columns(2)


# ==================================================
# Histogram
# ==================================================

with left:

    fig_hist = px.histogram(
        feature_df,
        x=actual_col,
        nbins=30,
        title=f"{feature} Distribution",
        opacity=0.75
    )

    fig_hist.update_traces(
        marker_color="steelblue",
        selector=dict(type="histogram")
    )

    # Specification limits

    if lsl is not None:

        fig_hist.add_vline(
            x=lsl,
            line_color="red",
            line_dash="dash"
        )

    if usl is not None:

        fig_hist.add_vline(
            x=usl,
            line_color="red",
            line_dash="dash"
        )

    # Mean

    fig_hist.add_vline(
        x=mean_value,
        line_color="green",
        line_dash="dash"
    )

    # Individual measurement points
    # Hover shows only Measurement Details

    fig_hist.add_trace(
        go.Scatter(
            x=feature_df[actual_col],
            y=[0] * len(feature_df),
            mode="markers",
            name="Individual Measurements",
            marker=dict(
                color="orange",
                size=9,
                opacity=0.8
            ),
            text=hover_text,
            hovertemplate=(
                "%{text}"
                "<extra></extra>"
            )
        )
    )

    fig_hist.update_layout(
        xaxis_title=feature,
        yaxis_title="Frequency",
        hovermode="closest"
    )

    st.plotly_chart(
        fig_hist,
        use_container_width=True
    )


# ==================================================
# Control Chart
# ==================================================

with right:

    fig_control = go.Figure()

    fig_control.add_trace(
        go.Scatter(
            x=feature_df.index + 1,
            y=feature_df[actual_col],
            mode="lines+markers",
            name="Measurement",
            line=dict(
                color="steelblue"
            ),
            marker=dict(
                size=7
            ),
            text=hover_text,
            hovertemplate=(
                "%{text}"
                "<extra></extra>"
            )
        )
    )

    # Mean

    fig_control.add_hline(
        y=mean_value,
        line_color="green",
        annotation_text="Mean"
    )

    # Control limits

    if ucl is not None:

        fig_control.add_hline(
            y=ucl,
            line_color="red",
            line_dash="dash",
            annotation_text="UCL"
        )

    if lcl is not None:

        fig_control.add_hline(
            y=lcl,
            line_color="red",
            line_dash="dash",
            annotation_text="LCL"
        )

    fig_control.update_layout(
        title=f"{feature} Control Chart",
        xaxis_title="Measurement Number",
        yaxis_title=feature,
        hovermode="closest"
    )

    st.plotly_chart(
        fig_control,
        use_container_width=True
    )


# ==================================================
# Trend Chart + Boxplot
# ==================================================

st.subheader("Measurement Trend & Variation")

left, right = st.columns(2)


# ==================================================
# Trend Chart
# ==================================================

with left:

    fig_trend = go.Figure()

    fig_trend.add_trace(
        go.Scatter(
            x=feature_df["inspection_timestamp"],
            y=feature_df[actual_col],
            mode="lines+markers",
            name=feature,
            line=dict(
                color="steelblue"
            ),
            marker=dict(
                size=7
            ),
            text=hover_text,
            hovertemplate=(
                "%{text}"
                "<extra></extra>"
            )
        )
    )

    # Specification limits

    if lsl is not None:

        fig_trend.add_hline(
            y=lsl,
            line_color="red",
            line_dash="dash",
            annotation_text="LSL"
        )

    if usl is not None:

        fig_trend.add_hline(
            y=usl,
            line_color="red",
            line_dash="dash",
            annotation_text="USL"
        )

    fig_trend.update_layout(
        title=f"{feature} Trend",
        xaxis_title="Inspection Timestamp",
        yaxis_title=feature,
        hovermode="closest"
    )

    st.plotly_chart(
        fig_trend,
        use_container_width=True
    )


# ==================================================
# Boxplot
# ==================================================

with right:

    fig_box = px.box(
        feature_df,
        x="product_type",
        y=actual_col,
        title=f"{feature} Boxplot",
        points="all"
    )

    fig_box.update_traces(
        marker_color="steelblue"
    )

    fig_box.update_layout(
        xaxis_title="Product Type",
        yaxis_title=feature
    )

    st.plotly_chart(
        fig_box,
        use_container_width=True
    )


# ==================================================
# Selected Measurement Statistics
# ==================================================

st.subheader("Selected Measurement Statistics")

stat_col1, stat_col2, stat_col3 = st.columns(3)

with stat_col1:

    st.metric(
        "Selected Mean",
        f"{mean_value:.4f}"
    )

with stat_col2:

    st.metric(
        "Selected Std Dev",
        f"{std_value:.4f}"
        if pd.notna(std_value)
        else "N/A"
    )

with stat_col3:

    st.metric(
        "Selected Samples",
        len(feature_df)
    )


# ==================================================
# Measurement Details
# ==================================================

with st.expander("Measurement Details"):

    st.dataframe(
        feature_df[detail_columns],
        use_container_width=True,
        hide_index=True
    )