import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="AutoVista | Automotive Intelligence", page_icon="🚘", layout="wide")

# ---------- Premium theme: navy + electric blue ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
:root { --navy:#101b31; --blue:#2563eb; --cyan:#0ea5e9; --ink:#17233b; --muted:#64748b; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:#f3f6fc; color:var(--ink); }
[data-testid="stHeader"] { background:rgba(243,246,252,.96); }
.block-container { max-width:1500px; padding:1.7rem 2.2rem 3rem; }
section[data-testid="stSidebar"] { background:linear-gradient(180deg,#101b31 0%,#172b4d 100%); border-right:1px solid #263c60; }
section[data-testid="stSidebar"] * { color:#eaf1ff; }
section[data-testid="stSidebar"] [data-baseweb="select"] *,
section[data-testid="stSidebar"] input,
section[data-testid="stSidebar"] [data-testid="stDateInput"] *,
section[data-testid="stSidebar"] [data-testid="stMultiSelect"] * { color:#17233b !important; }
section[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
 background:#2563eb !important; color:#fff !important; border:0 !important; border-radius:9px !important; font-weight:700 !important;
}
section[data-testid="stSidebar"] [data-testid="stFileUploader"] button:hover { background:#1d4ed8 !important; }
section[data-testid="stSidebar"] [data-testid="stRadio"] label { color:#eaf1ff !important; }
div[data-testid="stRadio"] > label { color:#334155 !important; font-weight:700 !important; }
div[data-testid="stRadio"] [role="radiogroup"] { gap:8px; }
div[data-testid="stRadio"] [role="radio"] {
 background:#fff; border:1px solid #dce5f3; border-radius:10px; padding:9px 15px; color:#334155 !important;
}
div[data-testid="stRadio"] [role="radio"][aria-checked="true"] {
 background:#e8f0ff !important; border:1px solid #2563eb !important; color:#1d4ed8 !important; font-weight:800;
}
.stButton button, .stDownloadButton button {
 background:#2563eb !important; color:#fff !important; border:1px solid #2563eb !important;
 border-radius:10px !important; font-weight:700 !important; padding:.55rem 1rem !important;
}
.stButton button:hover, .stDownloadButton button:hover {
 background:#1d4ed8 !important; border-color:#1d4ed8 !important; color:#fff !important;
 box-shadow:0 5px 14px rgba(37,99,235,.2);
}
.stButton button:focus, .stDownloadButton button:focus { box-shadow:0 0 0 3px rgba(37,99,235,.22) !important; }
div[data-baseweb="select"] > div { border-radius:9px !important; border-color:#d7e0ef !important; }
div[data-testid="stDateInput"] input { border-radius:9px !important; }
.hero { background:linear-gradient(115deg,#101b31 0%,#1d3b68 58%,#2563eb 100%);
 padding:27px 31px; border-radius:20px; color:white; margin-bottom:21px; box-shadow:0 12px 30px rgba(16,35,66,.15); }
.hero .eyebrow { color:#a9ceff; letter-spacing:2px; font-size:.7rem; font-weight:800; margin-bottom:7px; }
.hero h1 { color:#fff !important; font-size:2.05rem; font-weight:800; margin:0 0 6px; }
.hero p { color:#dceaff; margin:0; }
.kpi { background:#fff; border:1px solid #e2eaf5; border-radius:15px; padding:18px 19px; min-height:112px; box-shadow:0 5px 18px rgba(26,42,68,.045); }
.kpi-label { color:#64748b; font-size:.75rem; font-weight:800; letter-spacing:.6px; margin-bottom:8px; }
.kpi-value { color:#14213a; font-size:1.65rem; font-weight:800; line-height:1.2; }
.kpi-note { color:#8794a8; font-size:.73rem; margin-top:7px; }
.section-title { color:#17233b; font-size:1.05rem; font-weight:800; margin:12px 0 9px; }
div[data-testid="stDataFrame"] { border:1px solid #dfe7f2; border-radius:12px; overflow:hidden; }
hr { border-color:#e1e8f2; }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)

def load_data():
    for p in [Path("data/automotive_sales.csv"), Path("automotive_sales.csv")]:
        if p.exists():
            return pd.read_csv(p), str(p)
    return None, None

def inr(x):
    return f"₹{x/100000:.2f} L"

default_df, source = load_data()
with st.sidebar:
    st.markdown("## 🚘 AUTOVISTA")
    st.caption("AUTOMOTIVE SALES INTELLIGENCE")
    uploaded = st.file_uploader("Upload automotive CSV", type=["csv"])
    if uploaded:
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
    st.markdown('<div class="hero"><div class="eyebrow">AUTOMOTIVE BUSINESS INTELLIGENCE</div><h1>Drive decisions with data.</h1><p>Upload an automotive sales CSV to explore brands, models, pricing and demand.</p></div>', unsafe_allow_html=True)
    st.info("Add data/automotive_sales.csv to the repository or upload a CSV from the sidebar.")
    st.stop()

df.columns = [str(c).strip() for c in df.columns]
required = {"order_date","order_id","city","category","product","quantity","unit_price","discount_rate","brand","model_year","fuel_type","transmission","engine_cc","horsepower","mileage_kmpl","exterior_color","seating_capacity","variant","segment"}
missing = required - set(df.columns)
if missing:
    st.error("Dataset is missing columns: " + ", ".join(sorted(missing)))
    st.stop()

data = df.copy()
data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce")
for c in ["quantity","unit_price","discount_rate","model_year","engine_cc","horsepower","mileage_kmpl","seating_capacity"]:
    data[c] = pd.to_numeric(data[c], errors="coerce").fillna(0)
data["gross_sales"] = data["quantity"] * data["unit_price"]
data["discount_value"] = data["gross_sales"] * data["discount_rate"].clip(0,1)
data["net_sales"] = data["gross_sales"] - data["discount_value"]
data["month"] = data["order_date"].dt.to_period("M").astype(str)

with st.sidebar:
    st.markdown("### FILTERS")
    valid = data["order_date"].dropna()
    if not valid.empty:
        date_range = st.date_input("Order date", value=(valid.min().date(), valid.max().date()), min_value=valid.min().date(), max_value=valid.max().date())
    else:
        date_range = None
    brands = sorted(data["brand"].dropna().unique().tolist())
    body_types = sorted(data["category"].dropna().unique().tolist())
    cities = sorted(data["city"].dropna().unique().tolist())
    fuels = sorted(data["fuel_type"].dropna().unique().tolist())
    chosen_brands = st.multiselect("Brand", brands, default=brands)
    chosen_body = st.multiselect("Body type", body_types, default=body_types)
    chosen_cities = st.multiselect("City", cities, default=cities)
    chosen_fuels = st.multiselect("Fuel type", fuels, default=fuels)
    st.divider()
    st.caption(f"Dataset: {source or 'Uploaded CSV'}")
    st.caption(f"{len(data):,} vehicle sale records")

filtered = data.copy()
if date_range and isinstance(date_range, tuple) and len(date_range)==2:
    filtered = filtered[filtered["order_date"].dt.date.between(date_range[0],date_range[1])]
filtered = filtered[filtered["brand"].isin(chosen_brands) & filtered["category"].isin(chosen_body) & filtered["city"].isin(chosen_cities) & filtered["fuel_type"].isin(chosen_fuels)]
if filtered.empty:
    st.warning("No records match the selected filters. Adjust filters in the sidebar.")
    st.stop()

st.markdown('<div class="hero"><div class="eyebrow">AUTOMOTIVE BUSINESS INTELLIGENCE</div><h1>AutoVista — Sales & Market Overview</h1><p>Explore vehicle demand, brand performance, pricing and customer preferences across India.</p></div>', unsafe_allow_html=True)
page = st.radio("Dashboard navigation", ["Overview","Vehicle insights","Data explorer"], horizontal=True, label_visibility="collapsed")

if page == "Overview":
    st.markdown('<div class="section-title">Business overview</div>', unsafe_allow_html=True)
    metrics = [
      ("TOTAL REVENUE", inr(filtered["net_sales"].sum()), "After discounts"),
      ("VEHICLES SOLD", f'{filtered["quantity"].sum():,.0f}', "Units delivered"),
      ("ORDERS", f'{filtered["order_id"].nunique():,}', "Unique order records"),
      ("AVERAGE VEHICLE PRICE", inr(filtered["unit_price"].mean()), "Average listed transaction value")
    ]
    cols=st.columns(4)
    for c,(label,value,note) in zip(cols,metrics):
        c.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>',unsafe_allow_html=True)
    st.markdown("<br>",unsafe_allow_html=True)
    a,b=st.columns([1.5,1])
    with a:
        st.markdown('<div class="section-title">Monthly revenue trend</div>',unsafe_allow_html=True)
        monthly=filtered.dropna(subset=["order_date"]).groupby("month",as_index=False)["net_sales"].sum()
        fig=px.area(monthly,x="month",y="net_sales",template="plotly_white",labels={"month":"Month","net_sales":"Revenue (₹)"})
        fig.update_traces(line_color="#2563eb",fillcolor="rgba(37,99,235,.13)")
        fig.update_layout(height=330,margin=dict(l=8,r=8,t=12,b=8),paper_bgcolor="white",plot_bgcolor="white",font_color="#526078",yaxis=dict(gridcolor="#edf1f7"))
        st.plotly_chart(fig,use_container_width=True)
    with b:
        st.markdown('<div class="section-title">Sales mix by body type</div>',unsafe_allow_html=True)
        body=filtered.groupby("category",as_index=False)["quantity"].sum()
        fig=px.pie(body,names="category",values="quantity",hole=.62,template="plotly_white",color_discrete_sequence=["#2563eb","#0ea5e9","#14b8a6","#f59e0b","#8b5cf6"])
        fig.update_layout(height=330,margin=dict(l=8,r=8,t=12,b=8),paper_bgcolor="white",font_color="#526078",legend_title_text="")
        fig.update_traces(textposition="inside",textinfo="percent")
        st.plotly_chart(fig,use_container_width=True)
    a,b=st.columns(2)
    with a:
        st.markdown('<div class="section-title">Top automotive brands</div>',unsafe_allow_html=True)
        brand=filtered.groupby("brand",as_index=False)["net_sales"].sum().nlargest(10,"net_sales").sort_values("net_sales")
        fig=px.bar(brand,x="net_sales",y="brand",orientation="h",template="plotly_white",labels={"net_sales":"Revenue (₹)","brand":""})
        fig.update_traces(marker_color="#0ea5e9")
        fig.update_layout(height=350,margin=dict(l=8,r=8,t=12,b=8),paper_bgcolor="white",plot_bgcolor="white",font_color="#526078",xaxis=dict(gridcolor="#edf1f7"))
        st.plotly_chart(fig,use_container_width=True)
    with b:
        st.markdown('<div class="section-title">Fuel preference</div>',unsafe_allow_html=True)
        fuel=filtered.groupby("fuel_type",as_index=False)["quantity"].sum()
        fig=px.bar(fuel,x="fuel_type",y="quantity",template="plotly_white",labels={"fuel_type":"Fuel","quantity":"Vehicles sold"})
        fig.update_traces(marker_color="#14b8a6")
        fig.update_layout(height=350,margin=dict(l=8,r=8,t=12,b=8),paper_bgcolor="white",plot_bgcolor="white",font_color="#526078",yaxis=dict(gridcolor="#edf1f7"))
        st.plotly_chart(fig,use_container_width=True)

elif page == "Vehicle insights":
    st.markdown('<div class="section-title">Vehicle specifications & model performance</div>',unsafe_allow_html=True)
    a,b=st.columns(2)
    with a:
        st.markdown("**Average price by body type**")
        spec=filtered.groupby("category",as_index=False)["unit_price"].mean().sort_values("unit_price",ascending=False)
        fig=px.bar(spec,x="category",y="unit_price",color="category",template="plotly_white",labels={"category":"Body type","unit_price":"Average price (₹)"})
        fig.update_layout(showlegend=False,height=320,margin=dict(l=8,r=8,t=10,b=8),paper_bgcolor="white",font_color="#526078")
        st.plotly_chart(fig,use_container_width=True)
    with b:
        st.markdown("**Mileage vs engine capacity**")
        fig=px.scatter(filtered,x="engine_cc",y="mileage_kmpl",color="fuel_type",size="horsepower",hover_name="product",template="plotly_white",labels={"engine_cc":"Engine (cc)","mileage_kmpl":"Mileage (km/l)"})
        fig.update_layout(height=320,margin=dict(l=8,r=8,t=10,b=8),paper_bgcolor="white",font_color="#526078")
        st.plotly_chart(fig,use_container_width=True)
    st.markdown("**Top-selling models**")
    models=filtered.groupby(["brand","product","segment"],as_index=False).agg(vehicles_sold=("quantity","sum"),revenue=("net_sales","sum")).sort_values("vehicles_sold",ascending=False).head(15)
    st.dataframe(models,use_container_width=True,hide_index=True)
    st.markdown("**Vehicle specification catalogue**")
    specs=["brand","product","segment","category","model_year","variant","fuel_type","transmission","engine_cc","horsepower","mileage_kmpl","exterior_color","seating_capacity","unit_price"]
    catalogue=filtered[specs].drop_duplicates().sort_values(["brand","product","model_year"])
    st.dataframe(catalogue,use_container_width=True,hide_index=True)

else:
    st.markdown('<div class="section-title">Automotive sales records</div>',unsafe_allow_html=True)
    st.caption(f"Showing {len(filtered):,} records after filters. Dataset is synthetic and intended for portfolio/demo analysis.")
    cols=["order_date","order_id","brand","product","category","segment","model_year","variant","fuel_type","transmission","engine_cc","horsepower","mileage_kmpl","exterior_color","seating_capacity","city","quantity","unit_price","discount_rate","net_sales"]
    st.dataframe(filtered[cols],use_container_width=True,hide_index=True)
    st.download_button("Download filtered automotive CSV",filtered.to_csv(index=False).encode("utf-8"),file_name="autovista_filtered_sales.csv",mime="text/csv")
    st.download_button("Download full source dataset",data.to_csv(index=False).encode("utf-8"),file_name="automotive_sales_1800_records.csv",mime="text/csv")

st.caption("Demo dataset: 1,800 synthetic vehicle-sale records. Revenue is calculated from quantity × unit price × (1 − discount). Specifications are illustrative, not official manufacturer claims.")
