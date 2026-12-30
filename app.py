
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="BrickView | Real Estate Analytics",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "brickview.db"


# ============================================================
# 2. CITY COORDINATES FOR MAP VISUALIZATION
# ============================================================

CITY_COORDINATES = {
    "Chicago": {"latitude": 41.8781, "longitude": -87.6298},
    "Houston": {"latitude": 29.7604, "longitude": -95.3698},
    "Los Angeles": {"latitude": 34.0522, "longitude": -118.2437},
    "New York": {"latitude": 40.7128, "longitude": -74.0060},
    "Phoenix": {"latitude": 33.4484, "longitude": -112.0740}
}


# ============================================================
# 3. DATABASE CONNECTION AND DATA LOADING
# ============================================================

@st.cache_data
def load_data():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at: {DB_PATH}"
        )

    conn = sqlite3.connect(DB_PATH)

    try:
        listings = pd.read_sql_query(
            "SELECT * FROM listings", conn
        )

        agents = pd.read_sql_query(
            "SELECT * FROM agents", conn
        )

        sales = pd.read_sql_query(
            "SELECT * FROM sales", conn
        )

        attributes = pd.read_sql_query(
            "SELECT * FROM property_attributes", conn
        )

    finally:
        conn.close()

    return listings, agents, sales, attributes


# ============================================================
# 4. LOAD DATA
# ============================================================

st.title("🏠 BrickView - Real Estate Analytics")

st.markdown(
    "Explore property listings, pricing trends, "
    "sales performance and real estate insights."
)

try:
    listings, agents, sales, attributes = load_data()

except Exception as e:
    st.error(f"Database loading error: {e}")
    st.stop()


# Normalize column names for consistent processing
for df in [listings, agents, sales, attributes]:
    df.columns = df.columns.str.lower().str.strip()


# Convert date columns
listings["date_listed"] = pd.to_datetime(
    listings["date_listed"], errors="coerce"
)

sales["date_sold"] = pd.to_datetime(
    sales["date_sold"], errors="coerce"
)


# Ensure numeric columns
listings["price"] = pd.to_numeric(
    listings["price"], errors="coerce"
)

sales["sale_price"] = pd.to_numeric(
    sales["sale_price"], errors="coerce"
)

sales["days_on_market"] = pd.to_numeric(
    sales["days_on_market"], errors="coerce"
)


# ============================================================
# 5. SIDEBAR FILTERS
# ============================================================

st.sidebar.title("🎛️ Dashboard Filters")

st.sidebar.markdown("Filter the property data below.")


# City filter
city_options = sorted(
    listings["city"].dropna().unique().tolist()
)

selected_cities = st.sidebar.multiselect(
    "Select City",
    options=city_options,
    default=city_options
)


# Property type filter
property_options = sorted(
    listings["property_type"].dropna().unique().tolist()
)

selected_types = st.sidebar.multiselect(
    "Property Type",
    options=property_options,
    default=property_options
)


# Price filter
min_price = float(listings["price"].min())
max_price = float(listings["price"].max())

if min_price == max_price:
    selected_price = (min_price, max_price)

else:
    selected_price = st.sidebar.slider(
        "Price Range ($)",
        min_value=min_price,
        max_value=max_price,
        value=(min_price, max_price),
        step=10000.0,
        format="$%.0f"
    )


# Agent filter
agent_lookup = {}

if "name" in agents.columns:

    for _, agent in agents.iterrows():
        agent_lookup[agent["agent_id"]] = agent["name"]

else:
    agent_lookup = {
        agent_id: str(agent_id)
        for agent_id in agents["agent_id"].dropna()
    }

agent_options = sorted(
    agent_lookup.values()
)

selected_agents = st.sidebar.multiselect(
    "Select Agent",
    options=agent_options,
    default=agent_options
)


# Date filter
valid_dates = listings["date_listed"].dropna()

if not valid_dates.empty:

    min_date = valid_dates.min().date()
    max_date = valid_dates.max().date()

    selected_dates = st.sidebar.date_input(
        "Listing Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

else:
    selected_dates = None


# ============================================================
# 6. APPLY FILTERS
# ============================================================

filtered_listings = listings.copy()

filtered_listings = filtered_listings[
    filtered_listings["city"].isin(selected_cities)
]

filtered_listings = filtered_listings[
    filtered_listings["property_type"].isin(selected_types)
]

filtered_listings = filtered_listings[
    filtered_listings["price"].between(
        selected_price[0],
        selected_price[1]
    )
]


# Filter by agent
filtered_listings["agent_name"] = (
    filtered_listings["agent_id"].map(agent_lookup)
)

filtered_listings = filtered_listings[
    filtered_listings["agent_name"].isin(selected_agents)
]


# Filter by listing date
if selected_dates and len(selected_dates) == 2:

    start_date, end_date = selected_dates

    filtered_listings = filtered_listings[
        filtered_listings["date_listed"].dt.date.between(
            start_date, end_date
        )
    ]

# ============================================================
# PROPERTY ATTRIBUTES INTEGRATION
# ============================================================

filtered_property_details = filtered_listings.merge(
    attributes,
    on="listing_id",
    how="left"
)
# ============================================================
# 7. FILTERED SALES DATA
# ============================================================

filtered_sales = sales[
    sales["listing_id"].isin(
        filtered_listings["listing_id"]
    )
].copy()


# Merge sales with listings and agent information
sales_details = filtered_sales.merge(
    filtered_listings[
        ["listing_id", "city", "property_type", "agent_id"]
    ],
    on="listing_id",
    how="left"
)

sales_details["agent_name"] = (
    sales_details["agent_id"].map(agent_lookup)
)


# ============================================================
# 8. KEY PERFORMANCE INDICATORS
# ============================================================

st.divider()

col1, col2, col3, col4 = st.columns(4)

total_properties = len(filtered_listings)

total_agents = filtered_listings[
    "agent_id"
].nunique()

total_sales = len(filtered_sales)

average_price = filtered_listings[
    "price"
].mean()

col1.metric(
    "🏠 Total Properties",
    f"{total_properties:,}"
)

col2.metric(
    "🧑‍💼 Active Agents",
    f"{total_agents:,}"
)

col3.metric(
    "💰 Total Sales",
    f"{total_sales:,}"
)

col4.metric(
    "📊 Average Listing Price",
    f"${average_price:,.0f}" if pd.notna(average_price)
    else "$0"
)

st.divider()


# ============================================================
# 9. INTERACTIVE PROPERTY MAP
# ============================================================

st.subheader("📍 Property Locations Across the USA")

map_data = (
    filtered_listings.groupby("city")
    .size()
    .reset_index(name="total_properties")
)

map_data["latitude"] = map_data["city"].map(
    lambda city: CITY_COORDINATES.get(
        city, {}
    ).get("latitude")
)

map_data["longitude"] = map_data["city"].map(
    lambda city: CITY_COORDINATES.get(
        city, {}
    ).get("longitude")
)

map_data = map_data.dropna(
    subset=["latitude", "longitude"]
)

if not map_data.empty:

    fig_map = px.scatter_geo(
        map_data,
        lat="latitude",
        lon="longitude",
        size="total_properties",
        color="city",
        hover_name="city",
        hover_data={
            "total_properties": True,
            "latitude": False,
            "longitude": False
        },
        scope="usa",
        projection="albers usa",
        size_max=40,
        title="Property Distribution by City"
    )

    fig_map.update_layout(
        height=450,
        margin=dict(l=0, r=0, t=50, b=0),
        legend_title_text="City"
    )

    st.plotly_chart(
        fig_map,
        width="stretch"
    )

else:
    st.info("No property locations available for the selected filters.")


st.divider()


# ============================================================
# 10. AVERAGE PRICE BY PROPERTY TYPE
# ============================================================

st.subheader("📊 Property & Sales Analysis")

col1, col2 = st.columns(2)

with col1:

    price_by_type = (
        filtered_listings.groupby("property_type")["price"]
        .mean()
        .reset_index()
    )

    price_by_type = price_by_type.sort_values(
        "price", ascending=False
    )

    if not price_by_type.empty:

        fig_price = px.bar(
            price_by_type,
            x="property_type",
            y="price",
            title="Average Price by Property Type",
            labels={
                "property_type": "Property Type",
                "price": "Average Price ($)"
            },
            text_auto="$.3s"
        )

        fig_price.update_layout(
            height=380,
            showlegend=False
        )

        st.plotly_chart(
            fig_price,
            width="stretch"
        )

    else:
        st.info("No property price data available.")


# ============================================================
# 11. NUMBER OF SALES BY AGENT
# ============================================================

with col2:

    if not sales_details.empty:

        sales_by_agent = (
            sales_details.groupby("agent_name")
            .size()
            .reset_index(name="total_sales")
            .sort_values("total_sales", ascending=False)
            .head(10)
        )

        fig_agent = px.bar(
            sales_by_agent,
            x="agent_name",
            y="total_sales",
            title="Number of Sales by Agent",
            labels={
                "agent_name": "Sales Agent",
                "total_sales": "Number of Sales"
            },
            text="total_sales"
        )

        fig_agent.update_layout(
            height=380,
            showlegend=False
        )

        st.plotly_chart(
            fig_agent,
            width="stretch"
        )

    else:
        st.info("No sales data available for the selected filters.")


st.divider()


# ============================================================
# 12. MONTHLY SALES TREND
# ============================================================

st.subheader("📈 Monthly Sales Trend")

monthly_sales = sales_details.dropna(
    subset=["date_sold"]
).copy()

if not monthly_sales.empty:

    monthly_sales["sales_month"] = (
        monthly_sales["date_sold"].dt.to_period("M").astype(str)
    )

    monthly_summary = (
        monthly_sales.groupby("sales_month")
        .agg(
            total_sales=("listing_id", "count"),
            total_revenue=("sale_price", "sum")
        )
        .reset_index()
        .sort_values("sales_month")
    )

    fig_monthly = px.line(
        monthly_summary,
        x="sales_month",
        y="total_sales",
        markers=True,
        title="Monthly Number of Property Sales",
        labels={
            "sales_month": "Month",
            "total_sales": "Number of Sales"
        }
    )

    fig_monthly.update_layout(
        height=400,
        hovermode="x unified"
    )

    st.plotly_chart(
        fig_monthly,
        width="stretch"
    )

else:
    st.info("Monthly sales data is not available.")

# ============================================================
# PROPERTY ATTRIBUTES ANALYSIS
# ============================================================

st.divider()
st.subheader("🏡 Property Attributes Analysis")

col1, col2 = st.columns(2)

# Bedroom distribution
with col1:
    bedroom_data = (
        filtered_property_details["bedrooms"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    bedroom_data.columns = ["bedrooms", "properties"]

    fig_bedrooms = px.bar(
        bedroom_data,
        x="bedrooms",
        y="properties",
        title="Property Distribution by Bedrooms"
    )

    st.plotly_chart(fig_bedrooms, width="stretch")


# Furnishing status distribution
with col2:
    furnishing_data = (
        filtered_property_details["furnishing_status"]
        .fillna("Unknown")
        .value_counts()
        .reset_index()
    )

    furnishing_data.columns = [
        "furnishing_status",
        "properties"
    ]

    fig_furnishing = px.pie(
        furnishing_data,
        names="furnishing_status",
        values="properties",
        title="Properties by Furnishing Status",
        hole=0.4
    )

    st.plotly_chart(fig_furnishing, width="stretch")
# ============================================================
# 13. RECENT PROPERTY LISTINGS
# ============================================================

st.divider()

st.subheader("🏘️ Property Listings")

display_columns = [
    "listing_id",
    "city",
    "property_type",
    "price",
    "area_sqft",
    "date_listed",
    "agent_id",
    "bedrooms",
    "bathrooms",
    "furnishing_status",
    "parking_available"
]

available_columns = [
    col for col in display_columns
    if col in filtered_listings.columns
]

available_columns = [
    col for col in display_columns
    if col in filtered_property_details.columns
]

display_data = filtered_property_details[
    available_columns
].sort_values(
    "date_listed",
    ascending=False
)

st.dataframe(
    display_data,
    width="stretch",
    hide_index=True,
    column_config={
        "price": st.column_config.NumberColumn(
            "Price",
            format="$%.2f"
        ),
        "area_sqft": st.column_config.NumberColumn(
            "Area (sq.ft)",
            format="%.2f"
        )
    }
)


# ============================================================
# 14. DOWNLOAD FILTERED PROPERTY DATA
# ============================================================

st.subheader("📥 Export Property Data")

csv_data = display_data.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="📥 Download Property Data (CSV)",
    data=csv_data,
    file_name="brickview_filtered_properties.csv",
    mime="text/csv"
)

st.caption(
    f"Showing {len(display_data):,} properties "
    "based on the selected filters."
)

st.divider()


# ============================================================
# 15. FOOTER
# ============================================================

st.markdown(
    "### BrickView | Real Estate Analytics Platform"
)

st.caption(
    "Built with Python, SQLite, Pandas, Streamlit and Plotly."
)
