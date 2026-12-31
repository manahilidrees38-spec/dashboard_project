import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
import charts
from filters import DATA, VALUE, clean, sidebar

st.set_page_config(page_title="Retail sales dashboard", layout="wide")

@st.cache_data
def load():
    return clean(pd.read_csv(DATA))

df = sidebar(load())
st.title("Retail store sales dashboard")
st.write("Explore what sells, how customers pay and how sales change over time. "
         "Use the sidebar to filter every chart. The data is synthetic.")
if df.empty:
    st.warning("No records match. Change or reset the filters.")
    st.stop()

kpis = {"Records": f"{len(df):,}", "Total sales": f"{df[VALUE].sum():,.0f}",
        "Average sale": f"{df[VALUE].mean():,.2f}", "Highest sale": f"{df[VALUE].max():,.2f}",
        "Lowest sale": f"{df[VALUE].min():,.2f}"}
for col, (name, value) in zip(st.columns(len(kpis)), kpis.items()):
    col.metric(name, value)

sections = {"Trends over time": [charts.line, charts.area],
            "Categories and payments": [charts.bar, charts.count, charts.pie],
            "Distributions": [charts.histogram, charts.box, charts.violin],
            "Relationships": [charts.scatter, charts.heatmap]}
for title, funcs in sections.items():
    st.header(title)
    cols = st.columns(2)
    for i, make in enumerate(funcs):
        fig = make(df)
        cols[i % 2].pyplot(fig)
        plt.close(fig)

with st.expander("View filtered data"):
    st.dataframe(df)
