"""Loading, cleaning and filtering."""
from pathlib import Path
import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data" / "retail_store_sales.csv"
DATE, VALUE, PRICE, QTY = "Transaction Date", "Total Spent", "Price Per Unit", "Quantity"

def clean(raw):
    df = raw.drop_duplicates().copy()
    for c in df.select_dtypes(exclude=["number", "bool"]).columns:
        df[c] = df[c].astype("string").str.strip()
    df[DATE] = pd.to_datetime(df[DATE], errors="coerce")
    for c in (PRICE, QTY, VALUE):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    # Recover values from Total = Price x Quantity
    df[PRICE] = df[PRICE].fillna(df[VALUE] / df[QTY])
    df[VALUE] = df[VALUE].fillna(df[PRICE] * df[QTY])
    # Each category + price pair identifies an item
    known = df.dropna(subset=["Item"]).drop_duplicates(["Category", PRICE])
    lookup = known.set_index(["Category", PRICE])["Item"].to_dict()
    df["Item"] = [i if pd.notna(i) else lookup.get((c, p), "Unknown")
                  for i, c, p in zip(df["Item"], df["Category"], df[PRICE])]
    df["Discount Applied"] = df["Discount Applied"].astype("string").fillna("Unknown")
    df = df.dropna(subset=[DATE, QTY, VALUE])
    df["Weekday"] = df[DATE].dt.day_name()
    return df.reset_index(drop=True)

def sidebar(df):
    """Build filters from column types, so extra columns are picked up."""
    s = st.sidebar
    s.header("Filters")
    s.button("Reset filters", on_click=st.session_state.clear)
    mask = pd.Series(True, index=df.index)

    lo, hi = df[DATE].min().date(), df[DATE].max().date()
    dates = s.date_input("Date range", (lo, hi), lo, hi, key="dates")
    if len(dates) == 2:
        mask &= df[DATE].dt.date.between(*dates)

    word = s.text_input("Search any text column", key="search")
    text = df.select_dtypes(exclude=["number", "datetime"])
    if word:
        mask &= text.apply(lambda c: c.str.contains(word, case=False, regex=False)).any(axis=1)

    for c in text.columns:
        if 1 < df[c].nunique() <= 50:
            picked = s.multiselect(c, sorted(df[c].unique()), key=c, placeholder="All")
            if picked:
                mask &= df[c].isin(picked)

    for c in df.select_dtypes("number").columns:
        a, b = float(df[c].min()), float(df[c].max())
        if a < b:
            x, y = s.slider(c, a, b, (a, b), key=c)
            mask &= df[c].between(x, y)
    return df[mask]
