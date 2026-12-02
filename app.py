
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Video Game Sales Analysis",
    page_icon="🎮",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
    }

    h1, h2, h3 {
        color: #ffffff;
    }

    .main-title {
        font-size: 38px;
        font-weight: bold;
        color: #00d4ff;
        text-align: center;
    }

    .subtitle {
        text-align: center;
        color: #b0bec5;
        font-size: 16px;
    }

    div[data-testid="stMetric"] {
        background-color: #1c2333;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #303b50;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🎮 Video Game Sales Analysis</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Interactive analysis of video game sales across platforms, '
    'genres, publishers and regions'
    '</div>',
    unsafe_allow_html=True
)

st.write("")

# --------------------------------------------------
# FILE UPLOAD
# --------------------------------------------------

st.sidebar.header("📂 Upload Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Upload your video game sales CSV file",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Please upload your vgsales.csv dataset to begin.")
    st.stop()

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data(show_spinner="Loading dataset...")
def load_data(file):
    data = pd.read_csv(file, low_memory=False)
    return data

try:
    df = load_data(uploaded_file)
except Exception as e:
    st.error(f"Unable to read the uploaded file: {e}")
    st.stop()

# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

required_columns = [
    "Name", "Platform", "Year", "Genre", "Publisher",
    "NA_Sales", "EU_Sales", "JP_Sales",
    "Other_Sales", "Global_Sales"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    st.error(
        "The uploaded dataset is missing these columns: "
        + ", ".join(missing_columns)
    )
    st.stop()

# --------------------------------------------------
# DATA CLEANING
# --------------------------------------------------

df = df.copy()

# Convert numeric columns
numeric_columns = [
    "Year", "NA_Sales", "EU_Sales",
    "JP_Sales", "Other_Sales", "Global_Sales"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Handle missing values
df["Publisher"] = df["Publisher"].fillna("Unknown")
df["Genre"] = df["Genre"].fillna("Unknown")
df["Platform"] = df["Platform"].fillna("Unknown")
df["Name"] = df["Name"].fillna("Unknown")

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("🔍 Dashboard Filters")

year_values = sorted(
    df["Year"].dropna().unique().tolist()
)

platform_values = sorted(
    df["Platform"].dropna().unique().tolist()
)

genre_values = sorted(
    df["Genre"].dropna().unique().tolist()
)

selected_years = st.sidebar.multiselect(
    "Select Year",
    year_values,
    default=year_values
)

selected_platforms = st.sidebar.multiselect(
    "Select Platform",
    platform_values,
    default=platform_values
)

selected_genres = st.sidebar.multiselect(
    "Select Genre",
    genre_values,
    default=genre_values
)

# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered_df = df[
    df["Year"].isin(selected_years)
    & df["Platform"].isin(selected_platforms)
    & df["Genre"].isin(selected_genres)
].copy()

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

st.subheader("📊 Overall Performance")

total_games = filtered_df["Name"].nunique()

total_global_sales = filtered_df["Global_Sales"].sum()

total_platforms = filtered_df["Platform"].nunique()

total_publishers = filtered_df["Publisher"].nunique()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Games",
    f"{total_games:,}"
)

col2.metric(
    "Global Sales",
    f"{total_global_sales:,.2f} M"
)

col3.metric(
    "Platforms",
    f"{total_platforms:,}"
)

col4.metric(
    "Publishers",
    f"{total_publishers:,}"
)

st.divider()

# --------------------------------------------------
# DATASET OVERVIEW
# --------------------------------------------------

with st.expander("📋 View Dataset and Data Quality"):

    st.write("### Dataset Preview")
    st.dataframe(
        filtered_df.head(100),
        use_container_width=True
    )

    st.write("### Dataset Information")

    info_col1, info_col2 = st.columns(2)

    info_col1.metric(
        "Rows",
        f"{len(filtered_df):,}"
    )

    info_col2.metric(
        "Columns",
        f"{filtered_df.shape[1]:,}"
    )

    st.write("### Missing Values")

    missing_data = filtered_df.isnull().sum()

    missing_df = missing_data.reset_index()

    missing_df.columns = ["Column", "Missing Values"]

    st.dataframe(
        missing_df,
        use_container_width=True
    )

    st.write("### Descriptive Statistics")

    st.dataframe(
        filtered_df.describe(),
        use_container_width=True
    )

# --------------------------------------------------
# PLATFORM PERFORMANCE ANALYSIS
# --------------------------------------------------

st.header("🎮 Platform Performance Analysis")

platform_sales = (
    filtered_df.groupby("Platform", as_index=False)
    ["Global_Sales"].sum()
    .sort_values("Global_Sales", ascending=False)
)

fig_platform = px.bar(
    platform_sales,
    x="Platform",
    y="Global_Sales",
    color="Global_Sales",
    color_continuous_scale="Turbo",
    title="Global Sales by Platform",
    labels={
        "Global_Sales": "Global Sales (Millions)",
        "Platform": "Platform"
    }
)

fig_platform.update_layout(
    template="plotly_dark",
    xaxis_title="Platform",
    yaxis_title="Global Sales (Millions)",
    height=500
)

st.plotly_chart(
    fig_platform,
    use_container_width=True
)

# Platform sales table
with st.expander("View Platform Sales Table"):
    st.dataframe(
        platform_sales,
        use_container_width=True
    )

# --------------------------------------------------
# GENRE ANALYSIS
# --------------------------------------------------

st.header("🎯 Genre Analysis")

genre_sales = (
    filtered_df.groupby("Genre", as_index=False)
    ["Global_Sales"].sum()
    .sort_values("Global_Sales", ascending=False)
)

col1, col2 = st.columns(2)

with col1:

    fig_genre = px.bar(
        genre_sales,
        x="Genre",
        y="Global_Sales",
        color="Global_Sales",
        color_continuous_scale="Plasma",
        title="Global Sales by Genre"
    )

    fig_genre.update_layout(
        template="plotly_dark",
        xaxis_title="Genre",
        yaxis_title="Global Sales (Millions)",
        height=450
    )

    st.plotly_chart(
        fig_genre,
        use_container_width=True
    )

with col2:

    fig_pie = px.pie(
        genre_sales,
        names="Genre",
        values="Global_Sales",
        title="Genre Contribution to Global Sales",
        hole=0.4
    )

    fig_pie.update_layout(
        template="plotly_dark",
        height=450
    )

    st.plotly_chart(
        fig_pie,
        use_container_width=True
    )

# --------------------------------------------------
# YEARLY SALES TREND
# --------------------------------------------------

st.header("📈 Yearly Sales Trend")

yearly_sales = (
    filtered_df.dropna(subset=["Year"])
    .groupby("Year", as_index=False)["Global_Sales"]
    .sum()
)

fig_year = px.line(
    yearly_sales,
    x="Year",
    y="Global_Sales",
    markers=True,
    title="Global Video Game Sales Over the Years"
)

fig_year.update_layout(
    template="plotly_dark",
    xaxis_title="Year",
    yaxis_title="Global Sales (Millions)",
    height=450
)

st.plotly_chart(
    fig_year,
    use_container_width=True
)

# --------------------------------------------------
# TOP SELLING GAMES
# --------------------------------------------------

st.header("🏆 Top Selling Games")

top_n = st.slider(
    "Select number of games",
    min_value=5,
    max_value=50,
    value=10
)

top_games = (
    filtered_df.groupby("Name", as_index=False)
    ["Global_Sales"].sum()
    .nlargest(top_n, "Global_Sales")
    .sort_values("Global_Sales", ascending=True)
)

fig_top_games = px.bar(
    top_games,
    x="Global_Sales",
    y="Name",
    orientation="h",
    color="Global_Sales",
    color_continuous_scale="Viridis",
    title=f"Top {top_n} Best-Selling Games"
)

fig_top_games.update_layout(
    template="plotly_dark",
    xaxis_title="Global Sales (Millions)",
    yaxis_title="Game Name",
    height=600
)

st.plotly_chart(
    fig_top_games,
    use_container_width=True
)

# --------------------------------------------------
# PUBLISHER PERFORMANCE
# --------------------------------------------------

st.header("🏢 Publisher Performance Analysis")

top_publishers = (
    filtered_df.groupby("Publisher", as_index=False)
    ["Global_Sales"].sum()
    .nlargest(10, "Global_Sales")
    .sort_values("Global_Sales", ascending=True)
)

fig_publishers = px.bar(
    top_publishers,
    x="Global_Sales",
    y="Publisher",
    orientation="h",
    color="Global_Sales",
    color_continuous_scale="Cividis",
    title="Top 10 Publishers by Global Sales"
)

fig_publishers.update_layout(
    template="plotly_dark",
    xaxis_title="Global Sales (Millions)",
    yaxis_title="Publisher",
    height=500
)

st.plotly_chart(
    fig_publishers,
    use_container_width=True
)

# --------------------------------------------------
# REGIONAL SALES ANALYSIS
# --------------------------------------------------

st.header("🌍 Regional Sales Analysis")

regional_columns = [
    "NA_Sales",
    "EU_Sales",
    "JP_Sales",
    "Other_Sales"
]

region_sales = (
    filtered_df[regional_columns]
    .sum()
    .reset_index()
)

region_sales.columns = ["Region", "Sales"]

region_sales["Region"] = region_sales["Region"].replace({
    "NA_Sales": "North America",
    "EU_Sales": "Europe",
    "JP_Sales": "Japan",
    "Other_Sales": "Other Regions"
})

col1, col2 = st.columns(2)

with col1:

    fig_region = px.bar(
        region_sales,
        x="Region",
        y="Sales",
        color="Region",
        title="Total Sales by Region",
        text_auto=".2f"
    )

    fig_region.update_layout(
        template="plotly_dark",
        yaxis_title="Sales (Millions)",
        height=450
    )

    st.plotly_chart(
        fig_region,
        use_container_width=True
    )

with col2:

    fig_region_pie = px.pie(
        region_sales,
        names="Region",
        values="Sales",
        title="Regional Sales Distribution",
        hole=0.4
    )

    fig_region_pie.update_layout(
        template="plotly_dark",
        height=450
    )

    st.plotly_chart(
        fig_region_pie,
        use_container_width=True
    )

# --------------------------------------------------
# REGIONAL TOP SELLING GAMES
# --------------------------------------------------

st.header("🌎 Top Selling Games by Region")

region_choice = st.selectbox(
    "Select Region",
    {
        "North America": "NA_Sales",
        "Europe": "EU_Sales",
        "Japan": "JP_Sales",
        "Other Regions": "Other_Sales"
    }.keys()
)

region_column = {
    "North America": "NA_Sales",
    "Europe": "EU_Sales",
    "Japan": "JP_Sales",
    "Other Regions": "Other_Sales"
}[region_choice]

regional_top_games = (
    filtered_df.groupby("Name", as_index=False)[region_column]
    .sum()
    .nlargest(10, region_column)
    .sort_values(region_column, ascending=True)
)

fig_regional_top = px.bar(
    regional_top_games,
    x=region_column,
    y="Name",
    orientation="h",
    color=region_column,
    color_continuous_scale="Turbo",
    title=f"Top 10 Games in {region_choice}"
)

fig_regional_top.update_layout(
    template="plotly_dark",
    xaxis_title="Sales (Millions)",
    yaxis_title="Game Name",
    height=500
)

st.plotly_chart(
    fig_regional_top,
    use_container_width=True
)

# --------------------------------------------------
# SALES DISTRIBUTION AND OUTLIERS
# --------------------------------------------------

st.header("📉 Sales Distribution and Outliers")

col1, col2 = st.columns(2)

with col1:

    fig_hist = px.histogram(
        filtered_df,
        x="Global_Sales",
        nbins=30,
        title="Distribution of Global Sales"
    )

    fig_hist.update_layout(
        template="plotly_dark",
        xaxis_title="Global Sales (Millions)",
        yaxis_title="Number of Games",
        height=450
    )

    st.plotly_chart(
        fig_hist,
        use_container_width=True
    )

with col2:

    fig_box = px.box(
        filtered_df,
        y="Global_Sales",
        points="outliers",
        title="Global Sales Outlier Detection"
    )

    fig_box.update_layout(
        template="plotly_dark",
        yaxis_title="Global Sales (Millions)",
        height=450
    )

    st.plotly_chart(
        fig_box,
        use_container_width=True
    )

# --------------------------------------------------
# IQR OUTLIER DETECTION
# --------------------------------------------------

st.subheader("IQR Outlier Analysis")

sales_values = filtered_df["Global_Sales"].dropna()

if not sales_values.empty:

    q1 = sales_values.quantile(0.25)
    q3 = sales_values.quantile(0.75)

    iqr = q3 - q1

    lower_limit = q1 - 1.5 * iqr
    upper_limit = q3 + 1.5 * iqr

    outliers = filtered_df[
        (filtered_df["Global_Sales"] < lower_limit)
        | (filtered_df["Global_Sales"] > upper_limit)
    ]

    c1, c2, c3 = st.columns(3)

    c1.metric("Q1", f"{q1:.2f}")
    c2.metric("Q3", f"{q3:.2f}")
    c3.metric("IQR", f"{iqr:.2f}")

    st.write(f"Lower Limit: {lower_limit:.2f}")
    st.write(f"Upper Limit: {upper_limit:.2f}")

    st.write(f"Number of Outliers: {len(outliers):,}")

    with st.expander("View Outlier Games"):
        st.dataframe(
            outliers,
            use_container_width=True
        )

# --------------------------------------------------
# DOWNLOAD FILTERED DATA
# --------------------------------------------------

st.header("📥 Download Data")

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Dataset",
    data=csv_data,
    file_name="filtered_video_game_sales.csv",
    mime="text/csv"
)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    "<center>Video Game Sales Analysis | "
    "Built with Streamlit and Plotly</center>",
    unsafe_allow_html=True
)
