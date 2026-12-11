import streamlit as st
import plotly.express as px

from services.dataloader import load_last_airflow_run_text, load_quality_kpis

st.title("📏 Quality Overview")

df = load_quality_kpis()
last_airflow_run_text = load_last_airflow_run_text()
st.caption(f"Last Airflow workflow start: **{last_airflow_run_text}**")

# =========================
# KPI Cards
# =========================

measured_parts = int(df["measured_parts"].sum())
pass_parts = int(df["pass_parts"].sum())
fail_parts = int(df["fail_parts"].sum())

pass_rate = (
    pass_parts / measured_parts * 100
)

fail_rate = (
    fail_parts / measured_parts * 100
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Measured Parts",
        measured_parts
    )

with col2:
    st.metric(
        "Pass Rate",
        f"{pass_rate:.2f}%"
    )

with col3:
    st.metric(
        "Fail Rate",
        f"{fail_rate:.2f}%"
    )

with col4:
    st.metric(
        "Fail Parts",
        fail_parts
    )

st.divider()

# =========================
# Charts
# =========================

left, right = st.columns(2)

with left:

    fig_pass_fail = px.bar(
        df,
        x="product_type",
        y=["pass_parts", "fail_parts"],
        barmode="group",
        title="Pass / Fail by Product Type"
    )

    st.plotly_chart(
        fig_pass_fail,
        use_container_width=True
    )

with right:

    fig_fail_rate = px.bar(
        df,
        x="product_type",
        y="fail_rate",
        color="fail_rate",
        title="Fail Rate by Product Type",
        text_auto=".2f"
    )

    st.plotly_chart(
        fig_fail_rate,
        use_container_width=True
    )

# =========================
# Measurement Distribution
# =========================

fig_distribution = px.pie(
    df,
    names="product_type",
    values="measured_parts",
    title="Measurement Distribution"
)

st.plotly_chart(
    fig_distribution,
    use_container_width=True
)

# =========================
# Details Table
# =========================

with st.expander("Quality KPI Details"):

    st.dataframe(
        df,
        use_container_width=True
    )