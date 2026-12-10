import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Retail Intelligence", page_icon="📊", layout="wide")

# ---------- Premium dashboard styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #f4f6fb; color: #172033; }
[data-testid="stHeader"] { background: rgba(244,246,251,.92); }
.block-container { max-width: 1450px; padding-top: 2rem; padding-bottom: 3rem; }
section[data-testid="stSidebar"] { background: #101a2c; }
section[data-testid="stSidebar"] * { color: #e7edf8 !important; }
section[data-testid="stSidebar"] [data-baseweb="select"] * { color: #172033 !important; }
.hero { background: linear-gradient(115deg,#111d35 0%,#243e68 58%,#3866a0 100%);
        padding: 28px 32px; border-radius: 20px; color: white; margin-bottom: 24px;
        box-shadow: 0 12px 32px rgba(24,45,78,.16); }
.hero h1 { color: white !important; font-size: 2.05rem; margin: 0 0 6px 0; font-weight: 800; }
.hero p { color: #d5e2f5; margin: 0; font-size: .98rem; }
.eyebrow { color:#9fc5ff; text-transform:uppercase; letter-spacing:2px; font-size:.72rem; font-weight:700; margin-bottom:8px; }
.kpi { background:white; border:1px solid #e7ebf3; border-radius:16px; padding:19px 20px;
       box-shadow:0 5px 18px rgba(26,42,68,.045); min-height:112px; }
.kpi-label { color:#68758b; font-size:.82rem; font-weight:600; margin-bottom:9px; }
.kpi-value { color:#172033; font-size:1.75rem; font-weight:800; line-height:1.2; }
.kpi-note { color:#8792a5; font-size:.75rem; margin-top:7px; }
.section-title { color:#172033; font-size:1.08rem; font-weight:800; margin: 8px 0 12px; }
.panel { background:white; border:1px solid #e7ebf3; border-radius:16px; padding:16px 18px 8px;
         box-shadow:0 5px 18px rgba(26,42,68,.04); }
div[data-testid="stDataFrame"] { border:1px solid #e7ebf3; border-radius:12px; overflow:hidden; }
.stButton button, .stDownloadButton button { border-radius:10px; font-weight:700; }
hr { border-color:#e3e8f1; }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)

def load_data():
    candidates = [Path("data/retail_sales.csv"), Path("retail_sales.csv")]
    for path in candidates:
        if path.exists():
            return pd.read_csv(path), str(path)
    return None, None

def money(value):
    return f"₹{value:,.0f}"

default_df, source = load_data()
with st.sidebar:
    st.markdown("## 📊 RETAIL IQ")
    st.caption("SALES INTELLIGENCE")
    uploaded = st.file_uploader("Upload sales CSV", type=["csv"])
    if uploaded is not None:
        try:
            df = pd.read_csv(uploaded)
            source = uploaded.name
        except Exception as exc:
            st.error(f"Could not read CSV: {exc}")
            st.stop()
    elif default_df is not None:
        df = default_df.copy()
    else:
        df = None
    st.divider()

if df is None:
    st.markdown('<div class="hero"><div class="eyebrow">Retail intelligence</div><h1>Sales performance, clearly.</h1><p>Upload a retail sales CSV to explore revenue, products and customer markets.</p></div>', unsafe_allow_html=True)
    st.info("Add data/retail_sales.csv to the repository or upload a CSV from the sidebar.")
    st.stop()

df.columns = [str(c).strip() for c in df.columns]
required = {"order_date", "quantity", "unit_price", "discount_rate"}
missing = required - set(df.columns)
if missing:
    st.error("Required columns missing: " + ", ".join(sorted(missing)))
    st.caption("Expected columns: order_date, order_id, city, category, product, quantity, unit_price, discount_rate.")
    st.stop()

data = df.copy()
data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce")
for col in ["quantity", "unit_price", "discount_rate"]:
    data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0)

data["gross_sales"] = data["quantity"] * data["unit_price"]
data["discount_amount"] = data["gross_sales"] * data["discount_rate"].clip(0, 1)
data["net_sales"] = data["gross_sales"] - data["discount_amount"]
data["month"] = data["order_date"].dt.to_period("M").astype(str)

with st.sidebar:
    st.markdown("### FILTERS")
    valid_dates = data["order_date"].dropna()
    if not valid_dates.empty:
        date_range = st.date_input("Order date range", value=(valid_dates.min().date(), valid_dates.max().date()),
                                   min_value=valid_dates.min().date(), max_value=valid_dates.max().date())
    else:
        date_range = None
    cats = sorted(data["category"].dropna().astype(str).unique()) if "category" in data else []
    cities = sorted(data["city"].dropna().astype(str).unique()) if "city" in data else []
    chosen_cats = st.multiselect("Category", cats, default=cats)
    chosen_cities = st.multiselect("City", cities, default=cities)
    st.divider()
    st.caption(f"Source: {source or 'Uploaded CSV'}")
    st.caption(f"{len(data):,} source records")

filtered = data.copy()
if date_range and isinstance(date_range, tuple) and len(date_range) == 2:
    filtered = filtered[filtered["order_date"].dt.date.between(date_range[0], date_range[1])]
if "category" in filtered:
    filtered = filtered[filtered["category"].astype(str).isin(chosen_cats)]
if "city" in filtered:
    filtered = filtered[filtered["city"].astype(str).isin(chosen_cities)]
if filtered.empty:
    st.warning("No records match these filters. Adjust the filters in the sidebar.")
    st.stop()

orders = filtered["order_id"].nunique() if "order_id" in filtered else len(filtered)
gross = filtered["gross_sales"].sum()
net = filtered["net_sales"].sum()
discount = filtered["discount_amount"].sum()
units = filtered["quantity"].sum()

st.markdown(f"""
<div class="hero">
  <div class="eyebrow">RETAIL PERFORMANCE OVERVIEW</div>
  <h1>Retail Intelligence Dashboard</h1>
  <p>Understand sales performance, product mix and city-level trends — all in one place.</p>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="section-title">Business overview</div>', unsafe_allow_html=True)
kpis = [
    ("NET SALES", money(net), "After discounts"),
    ("GROSS SALES", money(gross), "Before discounts"),
    ("TOTAL ORDERS", f"{orders:,}", "Unique order IDs"),
    ("UNITS SOLD", f"{units:,.0f}", f"Discounts applied: {money(discount)}"),
]
cols = st.columns(4)
for col, (label, value, note) in zip(cols, kpis):
    col.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
left, right = st.columns([1.55, 1])
with left:
    st.markdown('<div class="section-title">Monthly net sales</div>', unsafe_allow_html=True)
    monthly = filtered.dropna(subset=["order_date"]).groupby("month", as_index=False)["net_sales"].sum()
    if not monthly.empty:
        fig = px.line(monthly, x="month", y="net_sales", markers=True,
                      labels={"month":"Month", "net_sales":"Net sales"}, template="plotly_white")
        fig.update_traces(line=dict(color="#3768d5", width=3), marker=dict(size=8, color="#3768d5"),
                          fill="tozeroy", fillcolor="rgba(55,104,213,.10)")
        fig.update_layout(height=330, margin=dict(l=8,r=8,t=18,b=8), paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="white", font_color="#526078", yaxis=dict(gridcolor="#edf0f6"))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No valid dates available for the selected records.")
with right:
    st.markdown('<div class="section-title">Sales by category</div>', unsafe_allow_html=True)
    if "category" in filtered:
        cat = filtered.groupby("category", as_index=False)["net_sales"].sum().sort_values("net_sales", ascending=False)
        fig = px.pie(cat, names="category", values="net_sales", hole=.62,
                     color_discrete_sequence=["#3768d5","#19a7a0","#f2a541","#8b6bd6","#e16b83"])
        fig.update_layout(height=330, margin=dict(l=8,r=8,t=18,b=8), paper_bgcolor="rgba(0,0,0,0)",
                          font_color="#526078", legend_title_text="")
        fig.update_traces(textposition="inside", textinfo="percent")
        st.plotly_chart(fig, use_container_width=True)

left2, right2 = st.columns(2)
with left2:
    st.markdown('<div class="section-title">Top products by net sales</div>', unsafe_allow_html=True)
    if "product" in filtered:
        top = filtered.groupby("product", as_index=False)["net_sales"].sum().nlargest(8, "net_sales").sort_values("net_sales")
        fig = px.bar(top, x="net_sales", y="product", orientation="h",
                     labels={"net_sales":"Net sales", "product":""}, template="plotly_white")
        fig.update_traces(marker_color="#19a7a0")
        fig.update_layout(height=320, margin=dict(l=8,r=8,t=12,b=8), paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="white", font_color="#526078", xaxis=dict(gridcolor="#edf0f6"))
        st.plotly_chart(fig, use_container_width=True)
with right2:
    st.markdown('<div class="section-title">Sales by city</div>', unsafe_allow_html=True)
    if "city" in filtered:
        city = filtered.groupby("city", as_index=False)["net_sales"].sum().sort_values("net_sales", ascending=False)
        fig = px.bar(city, x="city", y="net_sales",
                     labels={"net_sales":"Net sales", "city":""}, template="plotly_white")
        fig.update_traces(marker_color="#6479d8")
        fig.update_layout(height=320, margin=dict(l=8,r=8,t=12,b=8), paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="white", font_color="#526078", yaxis=dict(gridcolor="#edf0f6"))
        st.plotly_chart(fig, use_container_width=True)

st.markdown("<hr>", unsafe_allow_html=True)
st.markdown('<div class="section-title">Transaction details</div>', unsafe_allow_html=True)
display_cols = [c for c in ["order_date","order_id","city","category","product","quantity","unit_price","discount_rate"] if c in filtered]
view = filtered[display_cols].copy()
view["Net sales"] = filtered["net_sales"].round(2)
view["Gross sales"] = filtered["gross_sales"].round(2)
st.dataframe(view, use_container_width=True, hide_index=True)
st.download_button("⬇ Download filtered transactions", filtered.to_csv(index=False).encode("utf-8"),
                   file_name="retail_sales_filtered.csv", mime="text/csv")
st.caption("Net sales = Quantity × Unit Price × (1 − Discount Rate). Profit is not displayed because the dataset does not contain product cost data.")
