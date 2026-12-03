from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "online_retail_clean.csv.gz"

st.set_page_config(
    page_title="Online Retail | Executive BI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container {padding-top: 1.6rem; padding-bottom: 2rem; max-width: 1440px;}
      [data-testid="stMetric"] {background:#111c31; border:1px solid #263a59; padding:16px 18px; border-radius:12px;}
      [data-testid="stMetricLabel"] {color:#a9b8cf;}
      div[data-testid="stAlert"] {border-radius:10px;}
      h1, h2, h3 {letter-spacing:-0.02em;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading and preparing transactions…")
def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            "Clean dataset is missing. Run `python prepare_data.py` from the project folder."
        )
    data = pd.read_csv(
        DATA_PATH,
        compression="gzip",
        parse_dates=["OrderDate"],
        dtype={"InvoiceNo": "string", "ProductCode": "string", "CustomerID": "string"},
        low_memory=False,
    )
    data["Country"] = data["Country"].fillna("Unknown")
    data["Product"] = data["Product"].fillna("Unspecified product")
    data["CustomerID"] = data["CustomerID"].astype("string")
    data["Month"] = data["OrderDate"].dt.to_period("M").dt.to_timestamp()
    return data


def money(value: float) -> str:
    return f"£{value:,.0f}"


def percent_change(current: float, previous: float) -> str | None:
    if previous == 0 or pd.isna(previous):
        return None
    return f"{(current / previous - 1) * 100:+.1f}% vs prior period"


st.title("Online Retail Executive Dashboard")
st.caption(
    "Transaction-level analysis of the UCI Online Retail dataset · Positive sales only · Currency: GBP (£)"
)

try:
    df = load_data()
except (FileNotFoundError, OSError, ValueError) as exc:
    st.error(str(exc))
    st.stop()

min_date = df["OrderDate"].min().date()
max_date = df["OrderDate"].max().date()

with st.sidebar:
    st.header("Explore the data")
    selected_dates = st.date_input(
        "Order date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        help="Choose a shorter window to see comparable previous-period KPI changes.",
    )
    countries = sorted(df["Country"].dropna().unique().tolist())
    selected_countries = st.multiselect(
        "Country",
        options=countries,
        default=[],
        placeholder="All countries",
    )
    product_query = st.text_input(
        "Product description contains",
        placeholder="e.g. candle, mug, heart",
        help="Case-insensitive text search across product descriptions.",
    )
    st.divider()
    st.caption("Source: UCI Machine Learning Repository · CC BY 4.0")

if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date = end_date = selected_dates

if start_date > end_date:
    st.warning("The start date must be on or before the end date.")
    st.stop()

start_ts = pd.Timestamp(start_date)
end_exclusive = pd.Timestamp(end_date) + pd.DateOffset(days=1)
mask = (df["OrderDate"] >= start_ts) & (df["OrderDate"] < end_exclusive)
if selected_countries:
    mask &= df["Country"].isin(selected_countries)
if product_query.strip():
    mask &= df["Product"].str.contains(product_query.strip(), case=False, na=False, regex=False)
filtered = df.loc[mask].copy()

if filtered.empty:
    st.warning("No sales match these filters. Try a wider date range or remove a filter.")
    st.stop()

# Compare the selected interval with the immediately preceding interval of equal length.
period_days = (pd.Timestamp(end_date) - pd.Timestamp(start_date)).days + 1
previous_start = start_ts - pd.DateOffset(days=int(period_days))
previous_mask = (df["OrderDate"] >= previous_start) & (df["OrderDate"] < start_ts)
if selected_countries:
    previous_mask &= df["Country"].isin(selected_countries)
if product_query.strip():
    previous_mask &= df["Product"].str.contains(product_query.strip(), case=False, na=False, regex=False)
previous = df.loc[previous_mask]

revenue = float(filtered["Revenue"].sum())
orders = int(filtered["InvoiceNo"].nunique())
customers = int(filtered["CustomerID"].nunique())
units = int(filtered["Quantity"].sum())
avg_order = revenue / orders if orders else 0.0
prev_revenue = float(previous["Revenue"].sum())
prev_orders = int(previous["InvoiceNo"].nunique())
prev_customers = int(previous["CustomerID"].nunique())
prev_units = int(previous["Quantity"].sum())
prev_avg_order = prev_revenue / prev_orders if prev_orders else 0.0

kpis = st.columns(5)
kpis[0].metric("Gross sales", money(revenue), percent_change(revenue, prev_revenue), help="Sum of quantity × unit price for included positive transactions.")
kpis[1].metric("Orders", f"{orders:,}", percent_change(orders, prev_orders))
kpis[2].metric("Customers", f"{customers:,}", percent_change(customers, prev_customers), help="Transactions without a CustomerID remain in sales, but are not counted here.")
kpis[3].metric("Units sold", f"{units:,}", percent_change(units, prev_units))
kpis[4].metric("Average order value", money(avg_order), percent_change(avg_order, prev_avg_order))

st.caption(
    f"Showing {len(filtered):,} line items from {pd.Timestamp(start_date):%d %b %Y} to "
    f"{pd.Timestamp(end_date):%d %b %Y}. KPI deltas compare with the preceding interval of equal length."
)

# Automated insight: derive the statements directly from the currently filtered records.
country_sales = filtered.groupby("Country", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
product_sales = filtered.groupby("Product", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
monthly = filtered.groupby("Month", as_index=False).agg(Revenue=("Revenue", "sum"), Orders=("InvoiceNo", "nunique"))
insights = []
if not country_sales.empty:
    leader = country_sales.iloc[0]
    share = leader["Revenue"] / revenue * 100 if revenue else 0
    insights.append(f"**Leading market:** {leader['Country']} contributes {share:.1f}% of filtered sales ({money(float(leader['Revenue']))}).")
if not product_sales.empty:
    top_product = product_sales.iloc[0]
    insights.append(f"**Top product description:** {top_product['Product']} leads by sales at {money(float(top_product['Revenue']))}.")
if len(monthly) >= 2:
    latest = monthly.iloc[-1]
    prior_month = monthly.iloc[-2]
    if prior_month["Revenue"] > 0:
        change = (latest["Revenue"] / prior_month["Revenue"] - 1) * 100
        direction = "increased" if change >= 0 else "decreased"
        insights.append(
            f"**Recent movement:** monthly sales {direction} {abs(change):.1f}% from "
            f"{prior_month['Month']:%b %Y} to {latest['Month']:%b %Y}. The latest month may be partial."
        )

with st.container(border=True):
    st.subheader("Automated insight")
    for item in insights:
        st.markdown(f"- {item}")
    st.info("Business follow-up: use the country and product filters to identify where to review inventory, fulfilment, and campaign priorities. Sales alone do not establish the cause of a change.")

left, right = st.columns([1.25, 1])
with left:
    st.subheader("Sales over time")
    fig_trend = px.line(
        monthly, x="Month", y="Revenue", markers=True,
        labels={"Month": "Month", "Revenue": "Sales (£)"},
        template="plotly_dark", color_discrete_sequence=["#52b6ff"],
    )
    fig_trend.update_layout(margin=dict(l=10, r=10, t=15, b=10), hovermode="x unified")
    fig_trend.update_traces(hovertemplate="%{x|%b %Y}<br>Sales: £%{y:,.2f}<extra></extra>")
    st.plotly_chart(fig_trend, width="stretch")

with right:
    st.subheader("Top countries by sales")
    country_plot = country_sales.head(12).sort_values("Revenue")
    fig_country = px.bar(
        country_plot, x="Revenue", y="Country", orientation="h", text_auto=".2s",
        labels={"Revenue": "Sales (£)", "Country": "Country"},
        template="plotly_dark", color="Revenue", color_continuous_scale="Tealgrn",
    )
    fig_country.update_layout(margin=dict(l=10, r=10, t=15, b=10), coloraxis_showscale=False)
    fig_country.update_traces(hovertemplate="%{y}<br>Sales: £%{x:,.2f}<extra></extra>")
    st.plotly_chart(fig_country, width="stretch")

left2, right2 = st.columns([1, 1.25])
with left2:
    st.subheader("Top product descriptions")
    top_products = product_sales.head(12).sort_values("Revenue")
    fig_products = px.bar(
        top_products, x="Revenue", y="Product", orientation="h", text_auto=".2s",
        labels={"Revenue": "Sales (£)", "Product": "Product"},
        template="plotly_dark", color="Revenue", color_continuous_scale="Blues",
    )
    fig_products.update_layout(margin=dict(l=10, r=10, t=15, b=10), coloraxis_showscale=False)
    fig_products.update_traces(hovertemplate="%{y}<br>Sales: £%{x:,.2f}<extra></extra>")
    st.plotly_chart(fig_products, width="stretch")

with right2:
    st.subheader("Order size vs. sales")
    order_view = filtered.groupby("InvoiceNo", as_index=False).agg(
        Units=("Quantity", "sum"), Revenue=("Revenue", "sum"), Country=("Country", "first")
    )
    if len(order_view) > 2500:
        order_view = order_view.sample(2500, random_state=42)
    fig_scatter = px.scatter(
        order_view, x="Units", y="Revenue", color="Country", size="Revenue",
        size_max=18, opacity=0.62,
        labels={"Units": "Units in order", "Revenue": "Order sales (£)"},
        template="plotly_dark", hover_data={"Country": True, "Units": ":,", "Revenue": ":£,.2f"},
    )
    fig_scatter.update_layout(margin=dict(l=10, r=10, t=15, b=10), legend_title_text="Country")
    st.plotly_chart(fig_scatter, width="stretch")
    st.caption("Each dot is an order. A random, reproducible sample is shown when more than 2,500 orders match the filters.")

st.subheader("Filtered transaction details")
preview_cols = ["OrderDate", "InvoiceNo", "ProductCode", "Product", "Country", "Quantity", "UnitPrice", "Revenue"]
st.dataframe(
    filtered[preview_cols].sort_values("OrderDate", ascending=False).head(1000),
    width="stretch",
    hide_index=True,
    column_config={
        "OrderDate": st.column_config.DatetimeColumn("Order date", format="DD MMM YYYY HH:mm"),
        "UnitPrice": st.column_config.NumberColumn("Unit price (£)", format="£%.2f"),
        "Revenue": st.column_config.NumberColumn("Line sales (£)", format="£%.2f"),
        "Quantity": st.column_config.NumberColumn("Quantity", format="%d"),
    },
)

csv_bytes = filtered.drop(columns=["Month"], errors="ignore").to_csv(index=False).encode("utf-8")
st.download_button(
    "Download all filtered rows as CSV",
    data=csv_bytes,
    file_name="online_retail_filtered.csv",
    mime="text/csv",
    type="primary",
)

with st.expander("Data notes and limitations"):
    st.markdown(
        """
        - This is the UCI Online Retail transaction dataset for a UK-based non-store retailer. The original observation period is December 2010–December 2011.
        - The dashboard uses the original transaction currency, GBP. Revenue is calculated as quantity × unit price; it is **not profit**.
        - Cancellations/returns (invoice numbers beginning with `C`), non-positive quantities/prices, and rows missing essential product/date/country fields are excluded from this positive-sales view.
        - Rows with missing customer IDs remain in sales totals, but are omitted from the unique-customer count.
        - The source has no cost, profit, marketing spend, or assigned product category fields. No profit margin or category claims are inferred.
        """
    )
