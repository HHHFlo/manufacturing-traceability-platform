import streamlit as st

from services.dataloader import (
    load_last_airflow_run_text,
    load_traceability
)

st.title("🔎 Traceability Search")

traceability = load_traceability()
last_airflow_run_text = load_last_airflow_run_text()

st.caption(f"Last Airflow workflow start: **{last_airflow_run_text}**")
st.caption("Two Product IDs for Presentation: L56162 M19210")

# Search input
search_text = st.text_input(
    "Product ID",
    placeholder="Enter full or partial Product ID"
).strip()

if search_text:

    # Find all matching Product IDs
    matches = traceability[
        traceability["product_id"]
        .astype("string")
        .str.contains(search_text, case=False, regex=False, na=False)
    ]

    if not matches.empty:

        # Get matching Product IDs
        product_ids = (
            matches["product_id"]
            .dropna()
            .astype(str)
            .drop_duplicates()
            .tolist()
        )

        st.success(f"{len(product_ids)} matching products found")

        # Select product (first match by default)
        selected_product = st.selectbox(
            "Select Product ID",
            options=product_ids,
            index=0
        )

        # Display selected product
        result = matches[
            matches["product_id"].astype(str) == selected_product
        ]

        if not result.empty:

            row = result.iloc[0]

            st.subheader(f"Product Details: {selected_product}")

            details = row.to_frame().reset_index()
            details.columns = ["Attribute", "Value"]

            st.dataframe(
                details,
                use_container_width=True,
                hide_index=True
            )

    else:
        st.warning("No matching products found")