from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="AutoVista | Automotive Intelligence",
    page_icon="🚘",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------- DESIGN SYSTEM -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

:root {
  --navy:#101a2d; --navy2:#172641; --blue:#356df3; --blue2:#2456d8;
  --ink:#17243b; --muted:#718096; --line:#e5ebf4; --canvas:#f4f7fb;
  --teal:#13a89e; --gold:#d99b36;
}
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:var(--canvas); color:var(--ink); }
[data-testid="stHeader"] { background:rgba(244,247,251,.92); }
.block-container { max-width:1540px; padding:1.45rem 2.1rem 3rem; }
h1,h2,h3 { font-family:'Manrope','DM Sans',sans-serif; color:var(--ink); letter-spacing:-.5px; }
p, label { color:var(--ink); }

/* Sidebar brand and navigation */
section[data-testid="stSidebar"] {
  background:linear-gradient(165deg,#101a2d 0%,#172943 62%,#1b3558 100%);
  border-right:1px solid #263a58;
}
section[data-testid="stSidebar"] > div { padding-top:1.2rem; }
section[data-testid="stSidebar"] * { color:#eaf1ff; }
.brand-lockup { display:flex; align-items:center; gap:11px; padding:7px 5px 16px; }
.brand-mark {
  width:43px;height:43px;border-radius:14px;display:flex;align-items:center;justify-content:center;
  background:linear-gradient(135deg,#5b8cff,#1f55d7);color:white;font-size:23px;
  box-shadow:0 8px 20px rgba(40,98,232,.35);
}
.brand-name { font-family:Manrope,sans-serif;font-size:1.22rem;font-weight:800;letter-spacing:1.5px;color:#fff;line-height:1.1; }
.brand-sub { color:#9db1d0;font-size:.61rem;font-weight:700;letter-spacing:1.5px;margin-top:4px; }
.sidebar-caption { color:#91a7c7;font-size:.67rem;font-weight:800;letter-spacing:1.4px;margin:14px 0 7px; }

/* Sidebar controls: white fields on dark sidebar */
section[data-testid="stSidebar"] [data-testid="stDateInput"] label,
section[data-testid="stSidebar"] [data-testid="stDateInput"] label p,
section[data-testid="stSidebar"] [data-testid="stMultiSelect"] label,
section[data-testid="stSidebar"] [data-testid="stSelectbox"] label { color:#dce7f7 !important; }
section[data-testid="stSidebar"] [data-testid="stDateInput"] input {
  background:#fff !important;color:#17243b !important;-webkit-text-fill-color:#17243b !important;
  border:1px solid #d8e1ef !important;border-radius:10px !important;
}
section[data-testid="stSidebar"] [data-testid="stDateInput"] button {
  background:#fff !important;color:#17243b !important;border:0 !important;
}
section[data-testid="stSidebar"] [data-testid="stDateInput"] svg { color:#263b5b !important;fill:#263b5b !important; }
section[data-testid="stSidebar"] [data-baseweb="select"] > div {
  background:#fff !important;border:1px solid #d8e1ef !important;border-radius:10px !important;
}
section[data-testid="stSidebar"] [data-baseweb="select"] input,
section[data-testid="stSidebar"] [data-baseweb="select"] span { color:#17243b !important;-webkit-text-fill-color:#17243b !important; }
[data-baseweb="popover"] [role="option"], [data-baseweb="calendar"] *,
[data-baseweb="popover"] [role="grid"] * { color:#17243b !important; }
[data-baseweb="calendar"] { background:#fff !important; }
section[data-testid="stSidebar"] [data-testid="stFileUploader"] section {
  background:rgba(255,255,255,.07);border:1px dashed #526987;border-radius:12px;
}
section[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
  background:#356df3 !important;color:#fff !important;border:0 !important;border-radius:9px !important;font-weight:700 !important;
}

/* Sidebar radio navigation */
section[data-testid="stSidebar"] [data-testid="stRadio"] > label { color:#9db1d0 !important;font-size:.68rem;font-weight:800;letter-spacing:1.4px; }
section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] { gap:6px; }
section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radio"] {
  background:transparent;border:1px solid transparent;border-radius:10px;padding:10px 12px;
  color:#dce7f7 !important;transition:all .18s ease;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radio"]:hover {
  background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.1);
}
section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radio"][aria-checked="true"] {
  background:linear-gradient(90deg,rgba(53,109,243,.28),rgba(53,109,243,.10));
  border:1px solid rgba(103,151,255,.42);color:#fff !important;font-weight:800;
}

/* Main content components */
.eyebrow { color:#4774c9;font-size:.67rem;font-weight:800;letter-spacing:1.8px;text-transform:uppercase; }
.page-heading { font-family:Manrope,sans-serif;font-size:1.85rem;font-weight:800;letter-spacing:-.9px;color:#14213a;margin:3px 0 3px; }
.page-subtitle { color:#738198;font-size:.9rem;margin-bottom:18px; }
.hero {
  position:relative;overflow:hidden;background:linear-gradient(112deg,#101a2d 0%,#19345b 57%,#285ed5 100%);
  border-radius:21px;padding:27px 30px;color:#fff;margin-bottom:21px;
  box-shadow:0 13px 32px rgba(20,43,80,.13);
}
.hero:after { content:"";position:absolute;width:260px;height:260px;border:1px solid rgba(255,255,255,.12);
  border-radius:50%;right:5%;top:-145px;box-shadow:0 0 0 28px rgba(255,255,255,.035),0 0 0 58px rgba(255,255,255,.025); }
.hero-kicker { color:#b9d0ff;font-size:.66rem;font-weight:800;letter-spacing:2px;text-transform:uppercase; }
.hero-title { color:#fff;font-family:Manrope,sans-serif;font-size:2rem;font-weight:800;letter-spacing:-1px;margin:6px 0 5px; }
.hero-copy { color:#d6e4ff;font-size:.9rem;margin:0;max-width:720px; }
.hero-chip { display:inline-block;margin-top:15px;padding:6px 10px;border:1px solid rgba(255,255,255,.2);
  background:rgba(255,255,255,.09);border-radius:20px;color:#e7efff;font-size:.68rem;font-weight:700; }
.section-head { display:flex;align-items:center;justify-content:space-between;margin:17px 0 10px; }
.section-title { color:#1a2942;font-family:Manrope,sans-serif;font-size:1.02rem;font-weight:800; }
.section-note { color:#8794a8;font-size:.72rem; }
.kpi-card { background:#fff;border:1px solid #e5ebf4;border-radius:15px;padding:17px 18px;min-height:116px;
  box-shadow:0 5px 17px rgba(29,48,78,.035);position:relative;overflow:hidden; }
.kpi-card:before { content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:#356df3; }
.kpi-label { color:#8190a5;font-size:.67rem;font-weight:800;letter-spacing:1px; }
.kpi-value { color:#17243b;font-family:Manrope,sans-serif;font-size:1.55rem;font-weight:800;margin-top:8px;line-height:1.2; }
.kpi-foot { color:#9aa6b7;font-size:.7rem;margin-top:6px; }
.panel { background:#fff;border:1px solid #e5ebf4;border-radius:16px;padding:16px 17px;box-shadow:0 5px 17px rgba(29,48,78,.03); }
div[data-testid="stDataFrame"] { border:1px solid #e3eaf4;border-radius:13px;overflow:hidden; }
.stDownloadButton button,.stButton button {
  background:#356df3 !important;color:#fff !important;border:1px solid #356df3 !important;
  border-radius:10px !important;font-weight:700 !important;padding:.55rem 1rem !important;transition:all .18s ease;
}
.stDownloadButton button:hover,.stButton button:hover {
  background:#2456d8 !important;border-color:#2456d8 !important;color:#fff !important;
  box-shadow:0 6px 16px rgba(53,109,243,.2);transform:translateY(-1px);
}
.stDownloadButton button:focus,.stButton button:focus { box-shadow:0 0 0 3px rgba(53,109,243,.2) !important; }
hr { border-color:#e5ebf4; }
div[data-testid="stAlert"] { border-radius:12px; }
footer { visibility:hidden; }
@media(max-width:800px) {
 .block-container{padding:1rem 1rem 2rem}.hero{padding:22px}.hero-title{font-size:1.55rem}
 .page-heading{font-size:1.5rem}
}
</style>
""", unsafe_allow_html=True)

# ----------------------------- DATA LAYER -----------------------------
def load_default_data():
    candidates = [Path("data/automotive_sales.csv"), Path("automotive_sales.csv")]
    for path in candidates:
        if path.exists():
            return pd.read_csv(path), path.as_posix()
    return None, None

def money_lakh(value):
    return f"₹{value / 100000:,.2f} L"

def section_heading(title, note=""):
    st.markdown(
        f'<div class="section-head"><div class="section-title">{title}</div><div class="section-note">{note}</div></div>',
        unsafe_allow_html=True,
    )

default_df, default_source = load_default_data()

# ----------------------------- SIDEBAR -----------------------------
with st.sidebar:
    st.markdown("""
    <div class="brand-lockup">
      <div class="brand-mark">⌁</div>
      <div><div class="brand-name">AUTOVISTA</div><div class="brand-sub">AUTOMOTIVE INTELLIGENCE</div></div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('<div class="sidebar-caption">WORKSPACE</div>', unsafe_allow_html=True)
    page = st.radio("WORKSPACE", ["Overview", "Vehicle Insights", "Data Explorer"], label_visibility="collapsed")
    st.divider()
    st.markdown('<div class="sidebar-caption">DATA SOURCE</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("Upload automotive CSV", type=["csv"], help="Use a CSV with the AutoVista dataset columns.")
    if uploaded is not None:
        try:
            df = pd.read_csv(uploaded)
            source = uploaded.name
        except Exception as exc:
            st.error(f"Unable to read CSV: {exc}")
            st.stop()
    elif default_df is not None:
        df = default_df.copy()
        source = default_source
    else:
        df, source = None, "No dataset"
    st.divider()

if df is None:
    st.markdown('<div class="hero"><div class="hero-kicker">AUTOMOTIVE BUSINESS INTELLIGENCE</div><div class="hero-title">Make every mile measurable.</div><p class="hero-copy">Upload an automotive sales dataset to explore vehicle demand, pricing, model performance and customer preferences.</p></div>', unsafe_allow_html=True)
    st.info("Add data/automotive_sales.csv to the repository or upload a CSV from the sidebar.")
    st.stop()

df.columns = [str(col).strip() for col in df.columns]
required = {
    "order_date", "order_id", "city", "category", "product", "quantity",
    "unit_price", "discount_rate", "brand", "model_year", "fuel_type",
    "transmission", "engine_cc", "horsepower", "mileage_kmpl",
    "exterior_color", "seating_capacity", "variant", "segment",
}
missing = required.difference(df.columns)
if missing:
    st.error("Dataset is missing required columns: " + ", ".join(sorted(missing)))
    st.stop()

data = df.copy()
data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce")
numeric_cols = [
    "quantity", "unit_price", "discount_rate", "model_year", "engine_cc",
    "horsepower", "mileage_kmpl", "seating_capacity",
]
for col in numeric_cols:
    data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0)
data["gross_sales"] = data["quantity"] * data["unit_price"]
data["discount_value"] = data["gross_sales"] * data["discount_rate"].clip(0, 1)
data["net_sales"] = data["gross_sales"] - data["discount_value"]
data["month"] = data["order_date"].dt.to_period("M").astype(str)

# ----------------------------- FILTERS -----------------------------
with st.sidebar:
    st.markdown('<div class="sidebar-caption">REFINE RESULTS</div>', unsafe_allow_html=True)
    valid_dates = data["order_date"].dropna()
    if not valid_dates.empty:
        selected_dates = st.date_input(
            "Order date range",
            value=(valid_dates.min().date(), valid_dates.max().date()),
            min_value=valid_dates.min().date(),
            max_value=valid_dates.max().date(),
            key="autovista_date_filter",
        )
    else:
        selected_dates = None
    brands = sorted(data["brand"].dropna().unique().tolist())
    body_types = sorted(data["category"].dropna().unique().tolist())
    cities = sorted(data["city"].dropna().unique().tolist())
    fuels = sorted(data["fuel_type"].dropna().unique().tolist())
    selected_brands = st.multiselect("Brand", brands, default=brands)
    selected_bodies = st.multiselect("Body type", body_types, default=body_types)
    selected_cities = st.multiselect("City", cities, default=cities)
    selected_fuels = st.multiselect("Fuel type", fuels, default=fuels)
    st.divider()
    st.markdown(f'<div class="sidebar-caption">DATASET STATUS</div><div style="color:#eaf1ff;font-weight:700;font-size:.86rem">{len(data):,} records loaded</div><div style="color:#91a7c7;font-size:.7rem;margin-top:4px">{source}</div>', unsafe_allow_html=True)

filtered = data.copy()
if selected_dates and isinstance(selected_dates, tuple) and len(selected_dates) == 2:
    filtered = filtered[filtered["order_date"].dt.date.between(selected_dates[0], selected_dates[1])]
filtered = filtered[
    filtered["brand"].isin(selected_brands)
    & filtered["category"].isin(selected_bodies)
    & filtered["city"].isin(selected_cities)
    & filtered["fuel_type"].isin(selected_fuels)
]
if filtered.empty:
    st.warning("No records match these filters. Change one or more filters in the sidebar.")
    st.stop()

# ----------------------------- PAGE HEADER -----------------------------
st.markdown("""
<div class="hero">
  <div class="hero-kicker">AUTOMOTIVE BUSINESS INTELLIGENCE · INDIA</div>
  <div class="hero-title">AutoVista <span style="color:#9fc0ff">/</span> Market Intelligence</div>
  <p class="hero-copy">A clear view of vehicle sales, pricing and customer preferences — turning raw transactions into business insights.</p>
  <span class="hero-chip">● LIVE FILTERED VIEW &nbsp; · &nbsp; POWERED BY PYTHON + STREAMLIT</span>
</div>
""", unsafe_allow_html=True)

# ----------------------------- OVERVIEW -----------------------------
if page == "Overview":
    section_heading("Performance snapshot", f"{len(filtered):,} records in current view")
    metrics = [
        ("NET REVENUE", money_lakh(filtered["net_sales"].sum()), "After applied discounts"),
        ("VEHICLES SOLD", f'{filtered["quantity"].sum():,.0f}', "Total units in selected period"),
        ("UNIQUE ORDERS", f'{filtered["order_id"].nunique():,}', "Distinct order references"),
        ("AVG. VEHICLE VALUE", money_lakh(filtered["unit_price"].mean()), "Average unit selling price"),
    ]
    cards = st.columns(4)
    for col, (label, value, note) in zip(cards, metrics):
        col.markdown(
            f'<div class="kpi-card"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-foot">{note}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.45, 1])
    with left:
        section_heading("Revenue over time", "Monthly net revenue")
        monthly = filtered.dropna(subset=["order_date"]).groupby("month", as_index=False)["net_sales"].sum()
        fig = px.area(monthly, x="month", y="net_sales", template="plotly_white",
                      labels={"month": "Month", "net_sales": "Net revenue (₹)"})
        fig.update_traces(line_color="#356df3", fillcolor="rgba(53,109,243,.14)", hovertemplate="%{x}<br>₹%{y:,.0f}<extra></extra>")
        fig.update_layout(height=340, margin=dict(l=10, r=10, t=15, b=10), paper_bgcolor="white",
                          plot_bgcolor="white", font_color="#526078", yaxis=dict(gridcolor="#edf1f7"),
                          xaxis=dict(gridcolor="#fff"), hoverlabel=dict(bgcolor="#14213a", font_color="white"))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        section_heading("Vehicle mix", "Units by body style")
        body = filtered.groupby("category", as_index=False)["quantity"].sum()
        fig = px.pie(body, names="category", values="quantity", hole=.66, template="plotly_white",
                     color_discrete_sequence=["#356df3", "#13a89e", "#f0ad4e", "#8b78e6", "#e4778a"])
        fig.update_layout(height=340, margin=dict(l=10, r=10, t=15, b=10), paper_bgcolor="white",
                          font_color="#526078", legend_title_text="")
        fig.update_traces(textposition="inside", textinfo="percent", hovertemplate="%{label}<br>%{value:,} units<extra></extra>")
        st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        section_heading("Brand performance", "Top 10 by net revenue")
        brand = filtered.groupby("brand", as_index=False)["net_sales"].sum().nlargest(10, "net_sales").sort_values("net_sales")
        fig = px.bar(brand, x="net_sales", y="brand", orientation="h", template="plotly_white",
                     labels={"net_sales": "Revenue (₹)", "brand": ""})
        fig.update_traces(marker_color="#356df3", hovertemplate="%{y}<br>₹%{x:,.0f}<extra></extra>")
        fig.update_layout(height=365, margin=dict(l=10, r=10, t=12, b=10), paper_bgcolor="white",
                          plot_bgcolor="white", font_color="#526078", xaxis=dict(gridcolor="#edf1f7"))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        section_heading("Fuel preferences", "Vehicle units by fuel type")
        fuel = filtered.groupby("fuel_type", as_index=False)["quantity"].sum()
        fig = px.bar(fuel, x="fuel_type", y="quantity", template="plotly_white",
                     labels={"fuel_type": "Fuel type", "quantity": "Vehicles sold"})
        fig.update_traces(marker_color="#13a89e", hovertemplate="%{x}<br>%{y:,} vehicles<extra></extra>")
        fig.update_layout(height=365, margin=dict(l=10, r=10, t=12, b=10), paper_bgcolor="white",
                          plot_bgcolor="white", font_color="#526078", yaxis=dict(gridcolor="#edf1f7"))
        st.plotly_chart(fig, use_container_width=True)

# ----------------------------- VEHICLE INSIGHTS -----------------------------
elif page == "Vehicle Insights":
    st.markdown('<div class="page-heading">Vehicle Insights</div><div class="page-subtitle">Compare vehicle segments, specifications and model performance.</div>', unsafe_allow_html=True)
    left, right = st.columns(2)
    with left:
        section_heading("Average transaction price", "By body type")
        spec = filtered.groupby("category", as_index=False)["unit_price"].mean().sort_values("unit_price", ascending=False)
        fig = px.bar(spec, x="category", y="unit_price", color="category", template="plotly_white",
                     labels={"category": "Body type", "unit_price": "Average price (₹)"})
        fig.update_layout(showlegend=False, height=340, margin=dict(l=10,r=10,t=12,b=10), paper_bgcolor="white",
                          plot_bgcolor="white", font_color="#526078", yaxis=dict(gridcolor="#edf1f7"))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        section_heading("Efficiency & engine profile", "Mileage vs engine displacement")
        fig = px.scatter(filtered, x="engine_cc", y="mileage_kmpl", color="fuel_type", size="horsepower",
                         hover_name="product", template="plotly_white",
                         labels={"engine_cc":"Engine capacity (cc)", "mileage_kmpl":"Mileage (km/l)", "fuel_type":"Fuel"})
        fig.update_layout(height=340, margin=dict(l=10,r=10,t=12,b=10), paper_bgcolor="white",
                          plot_bgcolor="white", font_color="#526078")
        st.plotly_chart(fig, use_container_width=True)

    section_heading("Top-selling models", "Ranked by recorded vehicle units")
    model_summary = (filtered.groupby(["brand","product","segment"], as_index=False)
                     .agg(vehicles_sold=("quantity","sum"), net_revenue=("net_sales","sum"),
                          avg_price=("unit_price","mean"))
                     .sort_values("vehicles_sold", ascending=False).head(15))
    model_summary["net_revenue"] = model_summary["net_revenue"].round(0)
    model_summary["avg_price"] = model_summary["avg_price"].round(0)
    st.dataframe(model_summary, use_container_width=True, hide_index=True)

    section_heading("Vehicle specification catalogue", "Distinct model / variant combinations")
    spec_cols = ["brand","product","segment","category","model_year","variant","fuel_type","transmission",
                 "engine_cc","horsepower","mileage_kmpl","exterior_color","seating_capacity","unit_price"]
    catalogue = filtered[spec_cols].drop_duplicates().sort_values(["brand","product","model_year"])
    st.dataframe(catalogue, use_container_width=True, hide_index=True)

# ----------------------------- DATA EXPLORER -----------------------------
else:
    st.markdown('<div class="page-heading">Data Explorer</div><div class="page-subtitle">Inspect, filter and export the automotive transaction dataset.</div>', unsafe_allow_html=True)
    section_heading("Transaction records", f"{len(filtered):,} rows currently displayed")
    display_cols = ["order_date","order_id","brand","product","category","segment","model_year","variant",
                    "fuel_type","transmission","engine_cc","horsepower","mileage_kmpl","exterior_color",
                    "seating_capacity","city","quantity","unit_price","discount_rate","net_sales"]
    st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)
    one, two = st.columns(2)
    with one:
        st.download_button("↓  Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"),
                           file_name="autovista_filtered_sales.csv", mime="text/csv", use_container_width=True)
    with two:
        st.download_button("↓  Download full dataset", data.to_csv(index=False).encode("utf-8"),
                           file_name="autovista_automotive_sales.csv", mime="text/csv", use_container_width=True)

st.markdown(
    '<div style="margin-top:24px;padding-top:13px;border-top:1px solid #e5ebf4;color:#98a4b5;font-size:.69rem">'
    'AUTOVISTA · AUTOMOTIVE SALES INTELLIGENCE &nbsp; | &nbsp; Built with Python, Pandas, Plotly and Streamlit'
    '<br>Portfolio demonstration dataset contains synthetic records. Vehicle specifications are illustrative and are not official manufacturer claims.</div>',
    unsafe_allow_html=True,
)
