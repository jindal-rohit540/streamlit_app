import streamlit as st
import pandas as pd
import plotly.express as px

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Netflix Titles Dashboard",
    page_icon="🎬",
    layout="wide",
)

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("netflix_titles.csv")

    # Parse date_added → year
    df["date_added"] = pd.to_datetime(df["date_added"].str.strip(), errors="coerce")
    df["year_added"] = df["date_added"].dt.year

    # Keep only primary country (first value before comma)
    df["primary_country"] = df["country"].str.split(",").str[0].str.strip()

    return df

df = load_data()

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🎬 Netflix Titles — Exploratory Dashboard")
st.markdown(
    "A beginner-friendly Streamlit dashboard built on the **Netflix Titles** dataset. "
    "Explore content type, ratings, country distribution, and yearly trends."
)
st.divider()

# ── Sidebar filters ───────────────────────────────────────────────────────────
st.sidebar.header("🔍 Filters")

content_type = st.sidebar.multiselect(
    "Content Type",
    options=df["type"].dropna().unique().tolist(),
    default=df["type"].dropna().unique().tolist(),
)

year_min = int(df["year_added"].min())
year_max = int(df["year_added"].max())
year_range = st.sidebar.slider(
    "Year Added to Netflix",
    min_value=year_min,
    max_value=year_max,
    value=(2015, year_max),
)

# Apply filters
filtered = df[
    (df["type"].isin(content_type)) &
    (df["year_added"] >= year_range[0]) &
    (df["year_added"] <= year_range[1])
]

# ── KPI cards ─────────────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

col1.metric("📋 Total Titles", f"{len(filtered):,}")
col2.metric("🎥 Movies", f"{(filtered['type'] == 'Movie').sum():,}")
col3.metric("📺 TV Shows", f"{(filtered['type'] == 'TV Show').sum():,}")
col4.metric("🌍 Countries", f"{filtered['primary_country'].nunique():,}")

st.divider()

# ── Section 1 : Sample data ───────────────────────────────────────────────────
st.subheader("📄 Sample Data (first 10 rows)")
st.dataframe(
    filtered[["title", "type", "director", "country", "release_year", "rating", "listed_in"]]
    .head(10)
    .reset_index(drop=True),
    use_container_width=True,
)

st.divider()

# ── Section 2 : Charts row 1 ─────────────────────────────────────────────────
st.subheader("📊 Content Breakdown")

c1, c2 = st.columns(2)

# Chart 1 — Movies vs TV Shows (Pie)
with c1:
    type_counts = filtered["type"].value_counts().reset_index()
    type_counts.columns = ["Type", "Count"]
    fig_pie = px.pie(
        type_counts,
        names="Type",
        values="Count",
        title="Movies vs TV Shows",
        color_discrete_sequence=["#E50914", "#221F1F"],
        hole=0.4,
    )
    fig_pie.update_traces(textinfo="percent+label")
    st.plotly_chart(fig_pie, use_container_width=True)

# Chart 2 — Top 10 Ratings (Bar)
with c2:
    rating_counts = (
        filtered["rating"]
        .value_counts()
        .head(10)
        .reset_index()
    )
    rating_counts.columns = ["Rating", "Count"]
    fig_rating = px.bar(
        rating_counts,
        x="Rating",
        y="Count",
        title="Top 10 Content Ratings",
        color="Count",
        color_continuous_scale="Reds",
        text_auto=True,
    )
    fig_rating.update_layout(coloraxis_showscale=False, xaxis_title="Rating", yaxis_title="Count")
    st.plotly_chart(fig_rating, use_container_width=True)

st.divider()

# ── Section 3 : Charts row 2 ─────────────────────────────────────────────────
st.subheader("📈 Trends & Geography")

c3, c4 = st.columns(2)

# Chart 3 — Titles added per year (Line)
with c3:
    yearly = (
        filtered.groupby(["year_added", "type"])
        .size()
        .reset_index(name="Count")
    )
    fig_trend = px.line(
        yearly,
        x="year_added",
        y="Count",
        color="type",
        markers=True,
        title="Titles Added to Netflix per Year",
        color_discrete_map={"Movie": "#E50914", "TV Show": "#B20710"},
        labels={"year_added": "Year", "Count": "Titles Added"},
    )
    st.plotly_chart(fig_trend, use_container_width=True)

# Chart 4 — Top 15 Countries (Horizontal Bar)
with c4:
    top_countries = (
        filtered["primary_country"]
        .value_counts()
        .head(15)
        .reset_index()
    )
    top_countries.columns = ["Country", "Count"]
    fig_country = px.bar(
        top_countries,
        x="Count",
        y="Country",
        orientation="h",
        title="Top 15 Countries by Content Volume",
        color="Count",
        color_continuous_scale="Reds",
        text_auto=True,
    )
    fig_country.update_layout(
        yaxis={"categoryorder": "total ascending"},
        coloraxis_showscale=False,
    )
    st.plotly_chart(fig_country, use_container_width=True)

st.divider()

# ── Section 4 : Release year histogram ───────────────────────────────────────
st.subheader("🗓️ Content by Release Year")

fig_hist = px.histogram(
    filtered,
    x="release_year",
    color="type",
    nbins=50,
    title="Distribution of Titles by Release Year",
    color_discrete_map={"Movie": "#E50914", "TV Show": "#564d4d"},
    labels={"release_year": "Release Year"},
    barmode="overlay",
    opacity=0.8,
)
fig_hist.update_layout(bargap=0.1)
st.plotly_chart(fig_hist, use_container_width=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.caption("Built with ❤️ using Streamlit + Plotly | Data: Netflix Titles Dataset (Kaggle)")
