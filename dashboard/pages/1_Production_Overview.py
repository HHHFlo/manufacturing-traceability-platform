import streamlit as st
import pandas as pd

from services.dataloader import (
    load_machine_kpis,
    load_last_airflow_run_text
)


# -------------------------------------------------------
# HEADER
# -------------------------------------------------------

st.title("🏭 Production Overview")

st.markdown(
    "Monitor production performance, machine conditions "
    "and inspection coverage."
)


# -------------------------------------------------------
# LOAD DATA
# -------------------------------------------------------

df = load_machine_kpis()

last_airflow_run_text = load_last_airflow_run_text()

st.caption(
    f"Last Airflow workflow start: **{last_airflow_run_text}**"
)

if df.empty:
    st.warning("No production data available.")
    st.stop()


# -------------------------------------------------------
# CALCULATE KPIS
# -------------------------------------------------------

produced_parts = int(df["produced_parts"].sum())

measured_parts = int(df["measured_parts"].sum())

machines = int(df["machine_id"].nunique())

machine_failures = int(df["machine_failures"].sum())

# Weighted average tool wear
# Assumption: averages are based on measured parts

total_measured = df["measured_parts"].sum()

avg_tool_wear = (
    (
        df["avg_tool_wear"] * df["measured_parts"]
    ).sum() / total_measured
    if total_measured > 0
    else 0.0
)

inspection_rate = (
    measured_parts / produced_parts * 100
    if produced_parts > 0
    else 0.0
)


# -------------------------------------------------------
# KPI CARDS
# -------------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

with col2:
    st.metric(
        "Produced Parts",
        f"{produced_parts:,}"
    )


with col1:
    st.metric(
        "Machines",
        machines
    )

with col3:
    st.metric(
        "Machine Failures",
        machine_failures
    )

with col4:
    st.metric(
        "Avg Tool Wear",
        f"{avg_tool_wear:.1f} min"
    )




st.divider()


# -------------------------------------------------------
# PRODUCTION BY MACHINE
# -------------------------------------------------------

st.subheader("Production by Machine")

production_by_machine = (
    df[["machine_id", "produced_parts"]]
    .groupby("machine_id")
    .sum()
)

st.bar_chart(
    production_by_machine
)


# -------------------------------------------------------
# MACHINE PERFORMANCE
# -------------------------------------------------------

st.subheader("Machine Performance")

# Select relevant columns
machine_performance = df[
    [
        "machine_id",
        "produced_parts",
        "fail_parts",
        "fail_rate",
        "machine_failures",
        "avg_tool_wear",
        "avg_torque",
        "avg_rpm"
    ]
].copy()

# Machine IDs become columns
machine_performance = (
    machine_performance
    .set_index("machine_id")
    .T
)

# Rename KPI labels
machine_performance.index = [
    "Produced Parts",
    "Failed Parts",
    "Failure Rate (%)",
    "Machine Failures",
    "Avg Tool Wear (min)",
    "Avg Torque (Nm)",
    "Avg RPM"
]

# Format values for readability
machine_performance = machine_performance.round(2)

machine_performance.index.name = "KPI"

st.dataframe(
    machine_performance,
    use_container_width=True
)


st.divider()


# -------------------------------------------------------
# MACHINE FAILURE DISTRIBUTION
# -------------------------------------------------------

st.subheader("Machine Failure Distribution")

failure_columns = [
    "twf_count",
    "hdf_count",
    "pwf_count",
    "osf_count",
    "rnf_count"
]

failure_labels = {
    "twf_count": "Tool Wear Failure",
    "hdf_count": "Heat Dissipation Failure",
    "pwf_count": "Power Failure",
    "osf_count": "Overstrain Failure",
    "rnf_count": "Random Failure"
}

failure_data = (
    df[failure_columns]
    .sum()
    .rename(index=failure_labels)
)

if failure_data.sum() > 0:

    st.bar_chart(failure_data)

else:

    st.info("No machine failures recorded.")


st.divider()


# -------------------------------------------------------
# RAW MACHINE KPI DATA
# -------------------------------------------------------

with st.expander("Show Raw Machine KPI Data"):

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )