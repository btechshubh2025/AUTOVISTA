import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Retail Sales Analytics",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Styling ----------
st.markdown(
    """
    <style>
    .main {background-color: #f7f8fc;}
    [data-testid="stMetric"] {
        background: white; padding: 18px 18px 14px;
        border: 1px solid #e8eaf2; border-radius: 14px;
    }
    .block-container {padding-top: 1.8rem; padding-bottom: 2rem;}
    h1, h2, h3 {color: #172554;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🛍️ Retail Sales Analytics")
st.caption("Explore revenue, profit, products, categories and sales trends.")

# ---------- Data loading ----------
def load_default_data():
    candidates = [
        Path("data/retail_sales.csv"),
        Path("data/retail_sales_data.csv"),
        Path("retail_sales.csv"),
        Path("retail_sales_data.csv"),
        Path("data.csv"),
    ]
    for file_path in candidates:
        if file_path.exists():
            try:
                return pd.read_csv(file_path), str(file_path)
            except Exception as exc:
                st.warning(f"Could not read {file_path}: {exc}")
    return None, None


def find_column(columns, keywords):
    normalized = {str(col).strip().lower().replace(" ", "_"): col for col in columns}
    for keyword in keywords:
        key = keyword.lower().replace(" ", "_")
        if key in normalized:
            return normalized[key]
    for col in columns:
        clean = str(col).strip().lower().replace(" ", "_")
        if any(keyword.lower().replace(" ", "_") in clean for keyword in keywords):
            return col
    return None


def to_numeric(series):
    return pd.to_numeric(
        series.astype(str).str.replace(r"[$,₹]", "", regex=True).str.strip(),
        errors="coerce",
    )


default_df, source_name = load_default_data()

with st.sidebar:
    st.header("📂 Data")
    uploaded_file = st.file_uploader("Upload your retail CSV", type=["csv"])
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            source_label = uploaded_file.name
        except Exception as exc:
            st.error(f"Unable to read this CSV: {exc}")
            st.stop()
    elif default_df is not None:
        df = default_df.copy()
        source_label = source_name
        st.success(f"Loaded: {source_name}")
    else:
        df = None
        source_label = None
        st.info(
            "Upload your retail sales CSV here, or add it to the repository at "
            "`data/retail_sales.csv`."
        )

if df is None:
    st.subheader("Get started")
    st.markdown(
        """
        This dashboard reads your own CSV file. It does not generate or assume
        business figures.

        **Expected data:** one row per transaction or sales record. Common columns
        include `Date`, `Sales` or `Revenue`, `Profit`, `Quantity`, `Product`,
        `Category` and `Region`.

        Upload the CSV using the sidebar to view your analysis.
        """
    )
    st.stop()

if df.empty:
    st.error("The uploaded CSV has no rows.")
    st.stop()

df.columns = [str(col).strip() for col in df.columns]
st.caption(f"Data source: **{source_label}** · {len(df):,} rows · {len(df.columns)} columns")

# ---------- Column mapping ----------
columns = list(df.columns)
date_guess = find_column(columns, ["date", "order_date", "transaction_date", "sale_date"])
sales_guess = find_column(columns, ["sales", "revenue", "total_amount", "amount", "total"])
profit_guess = find_column(columns, ["profit", "net_profit", "gross_profit"])
quantity_guess = find_column(columns, ["quantity", "qty", "units_sold", "units"])
category_guess = find_column(columns, ["category", "product_category", "department"])
product_guess = find_column(columns, ["product", "product_name", "item", "item_name"])
region_guess = find_column(columns, ["region", "state", "city", "location", "country"])

def index_for_guess(options, guess):
    return options.index(guess) if guess in options else 0

with st.sidebar:
    st.divider()
    st.header("⚙️ Column mapping")
    date_col = st.selectbox("Date column", ["— None —"] + columns,
                            index=(columns.index(date_guess) + 1) if date_guess in columns else 0)
    sales_col = st.selectbox("Sales / revenue column", ["— None —"] + columns,
                             index=(columns.index(sales_guess) + 1) if sales_guess in columns else 0)
    profit_col = st.selectbox("Profit column", ["— None —"] + columns,
                              index=(columns.index(profit_guess) + 1) if profit_guess in columns else 0)
    quantity_col = st.selectbox("Quantity column", ["— None —"] + columns,
                                index=(columns.index(quantity_guess) + 1) if quantity_guess in columns else 0)
    category_col = st.selectbox("Category column", ["— None —"] + columns,
                                index=(columns.index(category_guess) + 1) if category_guess in columns else 0)
    product_col = st.selectbox("Product column", ["— None —"] + columns,
                               index=(columns.index(product_guess) + 1) if product_guess in columns else 0)
    region_col = st.selectbox("Region / location column", ["— None —"] + columns,
                              index=(columns.index(region_guess) + 1) if region_guess in columns else 0)

none = "— None —"
work = df.copy()

# Convert selected data types safely.
if date_col != none:
    work[date_col] = pd.to_datetime(work[date_col], errors="coerce", dayfirst=False)
if sales_col != none:
    work[sales_col] = to_numeric(work[sales_col])
if profit_col != none:
    work[profit_col] = to_numeric(work[profit_col])
if quantity_col != none:
    work[quantity_col] = to_numeric(work[quantity_col])

# ---------- Filters ----------
with st.sidebar:
    st.divider()
    st.header("🔎 Filters")
    if date_col != none and work[date_col].notna().any():
        valid_dates = work[date_col].dropna()
        min_date = valid_dates.min().date()
        max_date = valid_dates.max().date()
        selected_dates = st.date_input("Date range", value=(min_date, max_date),
                                       min_value=min_date, max_value=max_date)
        if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
            start_date, end_date = selected_dates
            work = work[
                work[date_col].dt.date.between(start_date, end_date)
                | work[date_col].isna()
            ]
    if category_col != none:
        category_values = sorted(work[category_col].dropna().astype(str).unique().tolist())
        selected_categories = st.multiselect("Category", category_values, default=category_values)
        work = work[work[category_col].astype(str).isin(selected_categories)]
    if region_col != none:
        region_values = sorted(work[region_col].dropna().astype(str).unique().tolist())
        selected_regions = st.multiselect("Region", region_values, default=region_values)
        work = work[work[region_col].astype(str).isin(selected_regions)]

if work.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ---------- KPI cards ----------
st.subheader("📊 Overview")
kpi_cols = st.columns(4)
kpi_cols[0].metric("Total records", f"{len(work):,}")
if sales_col != none:
    kpi_cols[1].metric("Total sales", f"{work[sales_col].sum(skipna=True):,.2f}")
else:
    kpi_cols[1].metric("Total sales", "Map a sales column")
if profit_col != none:
    kpi_cols[2].metric("Total profit", f"{work[profit_col].sum(skipna=True):,.2f}")
else:
    kpi_cols[2].metric("Total profit", "Map a profit column")
if quantity_col != none:
    kpi_cols[3].metric("Units sold", f"{work[quantity_col].sum(skipna=True):,.0f}")
else:
    kpi_cols[3].metric("Units sold", "Map a quantity column")

# ---------- Charts ----------
st.divider()
left, right = st.columns(2)

with left:
    st.subheader("📈 Sales trend")
    if date_col != none and sales_col != none:
        trend_data = work.dropna(subset=[date_col, sales_col]).copy()
        if not trend_data.empty:
            trend_data["Period"] = trend_data[date_col].dt.to_period("M").astype(str)
            trend = trend_data.groupby("Period", as_index=False)[sales_col].sum()
            fig = px.line(trend, x="Period", y=sales_col, markers=True,
                          title="Monthly sales", template="plotly_white")
            fig.update_layout(xaxis_title="", yaxis_title="Sales", margin=dict(l=10, r=10, t=50, b=10))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No valid date and sales values found.")
    else:
        st.info("Map both a date column and a sales/revenue column to show this chart.")

with right:
    st.subheader("🏷️ Sales by category")
    if category_col != none and sales_col != none:
        category_data = work.groupby(category_col, dropna=False)[sales_col].sum().reset_index()
        category_data[category_col] = category_data[category_col].fillna("Unspecified").astype(str)
        fig = px.bar(category_data.sort_values(sales_col, ascending=False),
                     x=category_col, y=sales_col, color=category_col,
                     title="Revenue by category", template="plotly_white")
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Sales",
                          margin=dict(l=10, r=10, t=50, b=10))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Map both a category column and a sales/revenue column to show this chart.")

left2, right2 = st.columns(2)
with left2:
    st.subheader("🏆 Top products")
    if product_col != none and sales_col != none:
        top_products = (work.groupby(product_col)[sales_col].sum()
                        .nlargest(10).sort_values().reset_index())
        fig = px.bar(top_products, x=sales_col, y=product_col, orientation="h",
                     title="Top 10 products by sales", template="plotly_white")
        fig.update_layout(xaxis_title="Sales", yaxis_title="", margin=dict(l=10, r=10, t=50, b=10))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Map both a product column and a sales/revenue column to show this chart.")

with right2:
    st.subheader("🌍 Sales by region")
    if region_col != none and sales_col != none:
        region_data = work.groupby(region_col, dropna=False)[sales_col].sum().reset_index()
        region_data[region_col] = region_data[region_col].fillna("Unspecified").astype(str)
        fig = px.bar(region_data.sort_values(sales_col, ascending=False),
                     x=region_col, y=sales_col, color=region_col,
                     title="Revenue by region", template="plotly_white")
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Sales",
                          margin=dict(l=10, r=10, t=50, b=10))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Map both a region/location column and a sales/revenue column to show this chart.")

# ---------- Data table and download ----------
st.divider()
st.subheader("📋 Filtered data")
st.dataframe(work, use_container_width=True, hide_index=True)

csv_data = work.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download filtered data as CSV",
    data=csv_data,
    file_name="retail_sales_filtered.csv",
    mime="text/csv",
)

with st.expander("ℹ️ About this dashboard"):
    st.write(
        "This dashboard analyzes the CSV you provide. Column names are detected "
        "automatically where possible, and can be corrected in the sidebar. "
        "Figures are calculated from the uploaded or repository dataset."
    )
