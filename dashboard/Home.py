import streamlit as st
import pandas as pd
from pathlib import Path
import os


# -------------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------------

st.set_page_config(
    page_title="Manufacturing Traceability Platform",
    page_icon="🏭",
    layout="wide"
)


# -------------------------------------------------------
# DATA CONFIG
# -------------------------------------------------------

GOLD_PATH = os.environ.get("MACHINE_KPIS", "/app/data/gold/machine_kpis")

# -------------------------------------------------------
# LOAD DATA
# -------------------------------------------------------

def load_machine_kpis():

    return pd.read_parquet(GOLD_PATH)


try:
    machine_kpis = load_machine_kpis()

except (FileNotFoundError, OSError) as e:
    st.error(f"Could not load machine KPIs: {e}")
    st.stop()


if machine_kpis.empty:
    st.warning("No machine KPI data available.")
    st.stop()


# -------------------------------------------------------
# CALCULATE KPIS
# -------------------------------------------------------

produced_parts = int(
    machine_kpis["produced_parts"].sum()
)

measured_parts = int(
    machine_kpis["measured_parts"].sum()
)

machines = int(
    machine_kpis["machine_id"].nunique()
)

inspection_rate = (
    measured_parts / produced_parts * 100
    if produced_parts > 0
    else 0.0
)


# -------------------------------------------------------
# HEADER
# -------------------------------------------------------

st.title("🏭 Manufacturing Traceability Platform")

st.markdown(
    """
    **Production Monitoring | Quality Intelligence | Traceability**

    A centralized platform connecting manufacturing
    process data with quality inspection results.
    """
)

st.divider()


# -------------------------------------------------------
# KPI CARDS
# -------------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Produced Parts",
        value=f"{produced_parts:,}"
    )

with col2:
    st.metric(
        label="Measured Parts",
        value=f"{measured_parts:,}"
    )

with col3:
    st.metric(
        label="Machines",
        value=machines
    )

with col4:
    st.metric(
        label="Inspection Rate",
        value=f"{inspection_rate:.2f}%"
    )


st.divider()


# -------------------------------------------------------
# PLATFORM OVERVIEW
# -------------------------------------------------------

st.subheader("Platform Overview")

st.markdown(
    """
    This platform integrates manufacturing and
    quality inspection data into a unified
    traceability system.

    **Available modules:**

    - **Production Overview:** Monitor production KPIs
      and machine operating conditions.

    - **Quality Overview:** Analyze inspection results
      and quality performance.

    - **Traceability Search:** Retrieve production
      and inspection information for individual parts.

    - **Root Cause Analysis:** Explore relationships
      between process parameters and quality deviations.

    - **SPC Dashboard:** Monitor process stability
      and capability.
    """
)


# -------------------------------------------------------
# FOOTER
# -------------------------------------------------------

st.divider()

st.caption(
    "Manufacturing Traceability and Quality Intelligence Platform"
)