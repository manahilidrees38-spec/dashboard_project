"""One function per chart; each returns a Matplotlib figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from filters import DATE, VALUE, PRICE

COLORS = ["#155e63", "#3a8f8a", "#76b6a8", "#e0a526", "#b5652d", "#6b4c7a", "#8a9a5b", "#56728c"]
sns.set_theme(style="whitegrid", palette=COLORS)

def _fig(title, x="", y=""):
    fig, ax = plt.subplots(figsize=(7, 4.5), layout="constrained")
    ax.set(title=title, xlabel=x, ylabel=y)
    return fig, ax

def pie(df):
    fig, ax = _fig("Share of transactions by payment method")
    n = df["Payment Method"].value_counts()
    ax.pie(n, labels=n.index, autopct="%1.1f%%", colors=COLORS)
    return fig

def histogram(df):
    fig, ax = _fig("Distribution of transaction value", VALUE, "Transactions")
    sns.histplot(df[VALUE], bins=30, ax=ax)
    return fig

def _monthly(df):
    return df.set_index(DATE)[VALUE].resample("MS").sum()

def line(df):
    fig, ax = _fig("Monthly sales", "Month", "Sales")
    m = _monthly(df)
    ax.plot(m.index, m.values, marker="o", color=COLORS[0])
    fig.autofmt_xdate()
    return fig

def bar(df):
    fig, ax = _fig("Total sales by category", "Sales", "Category")
    t = df.groupby("Category")[VALUE].sum().sort_values(ascending=False)
    sns.barplot(x=t.values, y=t.index, color=COLORS[0], ax=ax)
    return fig

def scatter(df):
    fig, ax = _fig("Unit price vs transaction value", PRICE, VALUE)
    sns.scatterplot(data=df, x=PRICE, y=VALUE, hue="Location", alpha=.4, ax=ax)
    return fig

def box(df):
    fig, ax = _fig("Transaction value by category", VALUE, "Category")
    sns.boxplot(data=df, x=VALUE, y="Category", color=COLORS[2], ax=ax)
    return fig

def heatmap(df):
    fig, ax = _fig("Correlation of numerical features")
    sns.heatmap(df.select_dtypes("number").corr(), annot=True, fmt=".2f",
                cmap="BrBG", vmin=-1, vmax=1, ax=ax)
    return fig

def area(df):
    fig, ax = _fig("Cumulative sales", "Month", "Sales to date")
    m = _monthly(df).cumsum()
    ax.fill_between(m.index, m.values, color=COLORS[1], alpha=.7)
    fig.autofmt_xdate()
    return fig

def count(df):
    fig, ax = _fig("Transactions per category", "Transactions", "Category")
    sns.countplot(data=df, y="Category", order=df["Category"].value_counts().index,
                  color=COLORS[1], ax=ax)
    return fig

def violin(df):
    fig, ax = _fig("Value density by location", "Location", VALUE)
    sns.violinplot(data=df, x="Location", y=VALUE, hue="Location", cut=0, ax=ax)
    return fig
