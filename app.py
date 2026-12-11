"""A small web app to explore the cleaned loss data.

Run:  streamlit run app.py
(Run `python generate_data.py` and `python pipeline.py` first.)
"""

import sqlite3

import pandas as pd
import streamlit as st

from pipeline import DB_FILE, run_query

st.set_page_config(page_title="Loss data dashboard", layout="wide")
st.title("Loss data dashboard")
st.caption("Synthetic data, cleaned by validate.py and stored in SQLite.")

if not DB_FILE.exists():
    st.error("No database found. Run `python generate_data.py` and `python pipeline.py` first.")
    st.stop()

with sqlite3.connect(DB_FILE) as conn:
    losses = pd.read_sql_query("SELECT * FROM losses", conn)

# --- sidebar filters ---
countries = st.sidebar.multiselect(
    "Country", sorted(losses["country"].unique()), default=sorted(losses["country"].unique())
)
lines = st.sidebar.multiselect(
    "Line of business",
    sorted(losses["line_of_business"].unique()),
    default=sorted(losses["line_of_business"].unique()),
)
view = losses[losses["country"].isin(countries) & losses["line_of_business"].isin(lines)]

# --- key numbers ---
c1, c2, c3 = st.columns(3)
c1.metric("Claims", f"{len(view):,}")
c2.metric("Total loss (EUR)", f"{view['loss_amount_eur'].sum():,.0f}")
c3.metric("Largest loss (EUR)", f"{view['loss_amount_eur'].max():,.0f}" if len(view) else "-")

# --- charts ---
left, right = st.columns(2)
left.subheader("Total loss by country")
left.bar_chart(view.groupby("country")["loss_amount_eur"].sum())
right.subheader("Total loss by line of business")
right.bar_chart(view.groupby("line_of_business")["loss_amount_eur"].sum())

# --- data quality ---
st.subheader("Data quality: rows rejected during validation")
st.dataframe(run_query("issues_summary"), hide_index=True)

st.subheader("Ten largest losses")
st.dataframe(run_query("ten_largest_losses"), hide_index=True)
