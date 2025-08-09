import streamlit as st
import pandas as pd
import asyncio
from agent import find_properties_wa

st.set_page_config(page_title="WA Property Finder", layout="wide")
st.title("WA Properties: $500k–$700k (realestate.com.au)")

with st.sidebar:
    min_price = st.number_input("Min price", 0, 5_000_000, 500_000, step=25_000)
    max_price = st.number_input("Max price", 0, 5_000_000, 700_000, step=25_000)
    pages = st.slider("Pages to scan", 1, 20, 5)
    go = st.button("Find Listings")

if go:
    with st.spinner("Scanning listings... (please allow 10–30s)"):
        data = asyncio.run(find_properties_wa(min_price, max_price, pages))

    if not data:
        st.warning("No listings found in that range.")
    else:
        df = pd.DataFrame(data)
        st.success(f"Found {len(df)} listings")
        st.dataframe(df, use_container_width=True)
        st.download_button("Download CSV", df.to_csv(index=False).encode(), "wa_listings.csv", "text/csv")
        st.download_button("Download JSON", df.to_json(orient="records", force_ascii=False, indent=2).encode("utf-8"), "wa_listings.json", "application/json")