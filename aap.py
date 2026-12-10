from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="AutoVista | Mobility Analytics", page_icon="◈", layout="wide", initial_sidebar_state="expanded")

# AutoVista visual system: graphite, soft white and restrained electric-lime accent.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{--bg:#0b0f14;--surface:#121922;--surface2:#18222d;--line:#263341;--text:#f3f6f8;--muted:#91a0ae;--lime:#c8f169;--lime2:#a9d94b}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:var(--bg);color:var(--text)}
[data-testid="stHeader"]{background:rgba(11,15,20,.96)}
.block-container{max-width:1580px;padding:1.4rem 2.4rem 3rem}
h1,h2,h3{font-family:'Space Grotesk',sans-serif;color:var(--text)}
p{color:var(--muted)}
[data-testid="stSidebar"]{background:#0e141c;border-right:1px solid #202b37}
[data-testid="stSidebar"]>div{padding-top:1.35rem}
[data-testid="stSidebar"] *{color:#e8edf1}
.brand{display:flex;align-items:center;gap:12px;padding:8px 4px 22px}
.brand-icon{width:42px;height:42px;border-radius:13px;background:var(--lime);color:#11170b;display:grid;place-items:center;font-size:25px;font-weight:800}
.brand-title{font-family:'Space Grotesk';font-size:1.18rem;font-weight:700;letter-spacing:1.6px;color:#fff}
.brand-sub{font-size:.59rem;letter-spacing:1.7px;color:#8593a1;margin-top:3px}
.side-label{font-size:.64rem;letter-spacing:1.7px;color:#738292;font-weight:800;margin:13px 0 8px}
[data-testid="stSidebar"] [data-testid="stRadio"]>label{display:none}
[data-testid="stSidebar"] [role="radiogroup"]{gap:5px}
[data-testid="stSidebar"] [role="radio"]{background:transparent;border:1px solid transparent;border-radius:9px;padding:10px 12px;color:#aeb9c3!important}
[data-testid="stSidebar"] [role="radio"]:hover{background:#18222d;border-color:#283543}
[data-testid="stSidebar"] [role="radio"][aria-checked="true"]{background:#202c36;border:1px solid #3d4a53;color:var(--lime)!important;font-weight:800}
[data-testid="stSidebar"] label{color:#b9c4cd!important;font-size:.8rem}
[data-testid="stSidebar"] [data-baseweb="select"]>div,[data-testid="stSidebar"] [data-testid="stDateInput"] input{background:#18222d!important;border:1px solid #34414e!important;border-radius:9px!important;color:#f2f5f7!important;-webkit-text-fill-color:#f2f5f7!important}
[data-testid="stSidebar"] [data-testid="stDateInput"] button{background:#18222d!important;color:#f2f5f7!important}
[data-testid="stSidebar"] [data-baseweb="select"] span,[data-testid="stSidebar"] [data-baseweb="select"] input{color:#f2f5f7!important;-webkit-text-fill-color:#f2f5f7!important}
[data-baseweb="popover"],[data-baseweb="calendar"]{background:#fff!important}
[data-baseweb="popover"] *,[data-baseweb="calendar"] *{color:#1c2732!important}
[data-testid="stSidebar"] [data-testid="stFileUploader"] section{background:#151f29;border:1px dashed #43505d;border-radius:12px}
[data-testid="stSidebar"] [data-testid="stFileUploader"] button{background:var(--lime)!important;color:#111!important;border:0!important;border-radius:8px!important}
hr{border-color:#27323d}
.header-row{display:flex;align-items:center;justify-content:space-between;margin-bottom:17px}
.eyebrow{font-size:.65rem;letter-spacing:2.1px;color:var(--lime);font-weight:800;text-transform:uppercase}
.page-title{font-family:'Space Grotesk';font-size:2rem;line-height:1.13;font-weight:700;color:#f5f7f8;margin:5px 0}
.page-desc{color:#8e9ba8;font-size:.88rem;margin:0}
.status-pill{border:1px solid #394a35;background:#1b2919;color:var(--lime);padding:7px 11px;border-radius:30px;font-size:.66rem;font-weight:800;white-space:nowrap}
.hero{background:linear-gradient(115deg,#18232d 0%,#202d34 60%,#283a29 100%);border:1px solid #34433b;border-radius:17px;padding:23px 26px;margin:19px 0 22px;position:relative;overflow:hidden}
.hero:after{content:"";position:absolute;width:190px;height:190px;border:1px solid rgba(200,241,105,.22);border-radius:50%;right:7%;top:-105px;box-shadow:0 0 0 24px rgba(200,241,105,.035),0 0 0 50px rgba(200,241,105,.025)}
.hero-tag{color:var(--lime);font-size:.62rem;letter-spacing:1.8px;font-weight:800}
.hero-head{font-family:'Space Grotesk';font-size:1.65rem;font-weight:700;color:#fff;margin:6px 0}
.hero-copy{font-size:.83rem;color:#b0bbc2;max-width:650px;margin:0}
.section{font-family:'Space Grotesk';font-weight:600;color:#e8edf0;font-size:1rem;margin:18px 0 10px}
.section small{font-family:'DM Sans';font-size:.7rem;font-weight:400;color:#7e8b97;margin-left:8px}
.metric{background:linear-gradient(145deg,#151e28,#111820);border:1px solid #293541;border-radius:13px;padding:16px 17px;min-height:111px}
.metric-label{font-size:.62rem;letter-spacing:1.35px;color:#82919e;font-weight:800}
.metric-value{font-family:'Space Grotesk';font-size:1.55rem;font-weight:700;color:#f4f7f8;margin-top:9px}
.metric-note{font-size:.68rem;color:#82909b;margin-top:4px}
.panel-title{font-family:'Space Grotesk';font-size:.91rem;font-weight:600;color:#e8edf0;margin:9px 0 1px}
.panel-note{font-size:.69rem;color:#82909b;margin-bottom:5px}
div[data-testid="stDataFrame"]{border:1px solid #293541;border-radius:12px;overflow:hidden}
.stButton button,.stDownloadButton button{background:var(--lime)!important;color:#10150b!important;border:1px solid var(--lime)!important;border-radius:9px!important;font-weight:800!important}
.stButton button:hover,.stDownloadButton button:hover{background:#b5e653!important;border-color:#b5e653!important;box-shadow:0 5px 18px rgba(200,241,105,.13)}
[data-testid="stAlert"]{background:#17222b;border:1px solid #34414b;color:#e8edf0}
footer{visibility:hidden}
@media(max-width:850px){.block-container{padding:1rem 1rem 2rem}.page-title{font-size:1.55rem}.hero{padding:19px}}

/* ---------- Theme-safe polish: light + dark ---------- */
/* Streamlit theme attribute is applied to body; keep the app readable in either mode. */
body[data-theme="light"]{
  --bg:#f4f6f8;--surface:#ffffff;--surface2:#eef2f5;--line:#dce3e9;
  --text:#17212b;--muted:#596875;--lime:#527d12;--lime2:#42650d;
}
body[data-theme="dark"]{
  --bg:#0b0f14;--surface:#121922;--surface2:#18222d;--line:#263341;
  --text:#f3f6f8;--muted:#a8b4bf;--lime:#c8f169;--lime2:#a9d94b;
}
/* Keep the brand and page titles visible in both themes. */
.brand-title,.page-title,h1,h2,h3{color:var(--text)!important}
.brand-title{color:#fff!important}
.page-title{color:var(--text)!important}
body[data-theme="dark"] .page-title,
body[data-theme="dark"] h1,body[data-theme="dark"] h2,body[data-theme="dark"] h3{color:#f5f7f8!important}
body[data-theme="light"] .page-title,
body[data-theme="light"] h1,body[data-theme="light"] h2,body[data-theme="light"] h3{color:#17212b!important}
body[data-theme="light"] .stApp{background:#f4f6f8!important;color:#17212b!important}
body[data-theme="light"] [data-testid="stHeader"]{background:rgba(244,246,248,.96)!important}
body[data-theme="light"] p{color:#596875}
body[data-theme="light"] .section,body[data-theme="light"] .panel-title{color:#17212b!important}
body[data-theme="light"] .section small,body[data-theme="light"] .panel-note{color:#657482!important}
body[data-theme="light"] .metric{background:#fff!important;border-color:#dce3e9!important;box-shadow:0 5px 18px rgba(25,42,58,.045)}
body[data-theme="light"] .metric-label{color:#647382!important}
body[data-theme="light"] .metric-value{color:#17212b!important}
body[data-theme="light"] .metric-note{color:#647382!important}
body[data-theme="light"] .hero{background:linear-gradient(115deg,#eaf0f4,#f1f5ec)!important;border-color:#dce5d5!important}
body[data-theme="light"] .hero-head{color:#17212b!important}
body[data-theme="light"] .hero-copy{color:#586875!important}
body[data-theme="light"] .hero-tag,body[data-theme="light"] .eyebrow{color:#527d12!important}
body[data-theme="light"] [data-testid="stSidebar"]{background:#111a24!important}
body[data-theme="light"] [data-testid="stSidebar"] *{color:#e8edf1}
body[data-theme="light"] [data-testid="stSidebar"] label{color:#c4ced6!important}
body[data-theme="light"] [data-testid="stSidebar"] [data-testid="stDateInput"] input,
body[data-theme="light"] [data-testid="stSidebar"] [data-baseweb="select"]>div{background:#fff!important;color:#17212b!important;-webkit-text-fill-color:#17212b!important;border-color:#cbd5df!important}
body[data-theme="light"] [data-testid="stSidebar"] [data-testid="stDateInput"] button{background:#fff!important;color:#17212b!important}
body[data-theme="light"] [data-testid="stSidebar"] [data-testid="stDateInput"] button svg{fill:#17212b!important}
body[data-theme="dark"] [data-testid="stSidebar"] [data-testid="stDateInput"] input{background:#18222d!important;color:#f2f5f7!important;-webkit-text-fill-color:#f2f5f7!important}
body[data-theme="dark"] [data-testid="stSidebar"] [data-testid="stDateInput"] button{background:#18222d!important;color:#f2f5f7!important}
body[data-theme="dark"] .page-title{color:#fff!important}
/* Calendar popover always uses a high-contrast light surface in either app theme. */
[data-baseweb="popover"],[data-baseweb="calendar"]{background:#fff!important;color:#17212b!important}
[data-baseweb="popover"] *,[data-baseweb="calendar"] *{color:#17212b!important}
[data-baseweb="calendar"] button:hover{background:#e8f0db!important}
[data-baseweb="calendar"] [aria-selected="true"]{background:#527d12!important;color:#fff!important}
/* Inputs and menus: readable selected values, placeholders and dropdown options. */
[data-baseweb="select"]>div,[data-baseweb="input"]>div{border-radius:9px!important}
[data-baseweb="menu"],[role="listbox"]{background:#fff!important;color:#17212b!important}
[data-baseweb="menu"] *,[role="listbox"] *{color:#17212b!important}
/* Hide Streamlit's Edit / Manage controls where they are injected into the app toolbar. */
[data-testid="stToolbar"] button[title*="Edit"],
[data-testid="stToolbar"] button[aria-label*="Edit"],
[data-testid="stToolbar"] button[title*="Manage"],
[data-testid="stToolbar"] button[aria-label*="Manage"],
button[title="Edit"],button[title="Manage"]{display:none!important}
/* Consistent focus and keyboard states. */
button:focus-visible,input:focus-visible,[role="radio"]:focus-visible{outline:2px solid #8fbf39!important;outline-offset:2px!important}


/* === AUTOVISTA contrast repair (Streamlit/BaseWeb + Plotly) === */
:root{color-scheme:dark}
.stApp,[data-testid="stAppViewContainer"]{background:#0b0f14!important;color:#f3f6f8!important}
[data-testid="stSidebar"]{background:#0e141c!important}
[data-testid="stSidebar"] *{color:#e8edf1}
[data-testid="stSidebar"] .brand-title{color:#ffffff!important}
[data-testid="stSidebar"] .side-label{color:#91a2b2!important}
/* Date input: readable value, placeholder, icon and focus in dark mode */
[data-testid="stSidebar"] [data-testid="stDateInput"] input{
 background:#18222d!important;color:#f4f7fa!important;
 -webkit-text-fill-color:#f4f7fa!important;border:1px solid #526273!important;
 caret-color:#c8f169!important
}
[data-testid="stSidebar"] [data-testid="stDateInput"] input::placeholder{
 color:#aebbc7!important;-webkit-text-fill-color:#aebbc7!important;opacity:1!important
}
[data-testid="stSidebar"] [data-testid="stDateInput"] button,
[data-testid="stSidebar"] [data-testid="stDateInput"] button svg{
 background:#18222d!important;color:#f4f7fa!important;fill:#f4f7fa!important
}
/* Multi-select: remove default red chips and low-contrast white field */
[data-testid="stSidebar"] [data-baseweb="select"]>div{
 background:#18222d!important;border:1px solid #526273!important;color:#f4f7fa!important
}
[data-testid="stSidebar"] [data-baseweb="select"] input{
 color:#f4f7fa!important;-webkit-text-fill-color:#f4f7fa!important
}
[data-testid="stSidebar"] [data-baseweb="tag"]{
 background:#c8f169!important;color:#11170b!important;border:0!important
}
[data-testid="stSidebar"] [data-baseweb="tag"] *,
[data-testid="stSidebar"] [data-baseweb="tag"] svg{
 color:#11170b!important;fill:#11170b!important
}
[data-testid="stSidebar"] [data-baseweb="select"] [aria-label="Clear all"],
[data-testid="stSidebar"] [data-baseweb="select"] svg{color:#dce5ec!important;fill:#dce5ec!important}
/* Calendar popup: light surface with dark readable date labels */
[data-baseweb="popover"],[data-baseweb="calendar"]{background:#ffffff!important;color:#17212b!important}
[data-baseweb="calendar"] *{color:#17212b!important}
[data-baseweb="calendar"] button{background:#ffffff!important}
[data-baseweb="calendar"] button:hover{background:#edf5df!important}
[data-baseweb="calendar"] [aria-selected="true"],
[data-baseweb="calendar"] [aria-selected="true"] *{background:#527d12!important;color:#ffffff!important}
/* Page title / headings and helper text must remain readable */
.page-title,h1,h2,h3,.section,.panel-title{color:#f3f6f8!important}
.page-desc,.panel-note,.section small,.metric-note{color:#a8b4bf!important}
.brand-title{color:#ffffff!important}
/* Buttons and upload controls */
.stButton button,.stDownloadButton button,
[data-testid="stFileUploader"] button{
 background:#c8f169!important;color:#10150b!important;border:1px solid #c8f169!important
}
.stButton button:hover,.stDownloadButton button:hover{background:#b5e653!important;color:#10150b!important}
/* Ensure chart container does not dim its SVG labels */
[data-testid="stPlotlyChart"]{opacity:1!important}

</style>
""",unsafe_allow_html=True)

def load_data():
    for p in [Path("data/automotive_sales.csv"),Path("automotive_sales.csv")]:
        if p.exists(): return pd.read_csv(p),p.as_posix()
    return None,None

def inr(v): return f"₹{v/100000:,.2f} L"

def heading(title,note=""):
    st.markdown(f'<div class="section">{title}<small>{note}</small></div>',unsafe_allow_html=True)

df_default,default_source=load_data()
with st.sidebar:
    st.markdown('<div class="brand"><div class="brand-icon">◈</div><div><div class="brand-title">AUTOVISTA</div><div class="brand-sub">MOBILITY INTELLIGENCE</div></div></div>',unsafe_allow_html=True)
    st.markdown('<div class="side-label">NAVIGATION</div>',unsafe_allow_html=True)
    page=st.radio("Navigation",["Overview","Vehicle Insights","Data Explorer"],label_visibility="collapsed")
    st.markdown('<div class="side-label">DATA SOURCE</div>',unsafe_allow_html=True)
    upload=st.file_uploader("Import CSV dataset",type=["csv"])
    if upload:
        try: df=pd.read_csv(upload); source=upload.name
        except Exception as e: st.error(f"CSV error: {e}"); st.stop()
    elif df_default is not None: df=df_default.copy(); source=default_source
    else: df=None; source="No dataset"

if df is None:
    st.markdown('<div class="hero"><div class="hero-tag">AUTOMOTIVE DATA PLATFORM</div><div class="hero-head">See the road ahead.</div><p class="hero-copy">Import a vehicle sales dataset to explore demand, pricing and market performance.</p></div>',unsafe_allow_html=True)
    st.info("Place data/automotive_sales.csv in the repository or upload a CSV in the sidebar.")
    st.stop()

df.columns=[str(c).strip() for c in df.columns]
required={"order_date","order_id","city","category","product","quantity","unit_price","discount_rate","brand","model_year","fuel_type","transmission","engine_cc","horsepower","mileage_kmpl","exterior_color","seating_capacity","variant","segment"}
missing=required-set(df.columns)
if missing: st.error("Missing columns: "+", ".join(sorted(missing))); st.stop()

data=df.copy()
data["order_date"]=pd.to_datetime(data["order_date"],errors="coerce")
for c in ["quantity","unit_price","discount_rate","model_year","engine_cc","horsepower","mileage_kmpl","seating_capacity"]:
    data[c]=pd.to_numeric(data[c],errors="coerce").fillna(0)
data["gross_sales"]=data["quantity"]*data["unit_price"]
data["net_sales"]=data["gross_sales"]*(1-data["discount_rate"].clip(0,1))
data["month"]=data["order_date"].dt.to_period("M").astype(str)

with st.sidebar:
    st.markdown('<div class="side-label">FILTERS</div>',unsafe_allow_html=True)
    dates=data["order_date"].dropna()
    date_range=st.date_input("Sales period",value=(dates.min().date(),dates.max().date()),min_value=dates.min().date(),max_value=dates.max().date()) if not dates.empty else None
    brands=sorted(data.brand.dropna().unique())
    bodies=sorted(data.category.dropna().unique())
    cities=sorted(data.city.dropna().unique())
    fuels=sorted(data.fuel_type.dropna().unique())
    fbrands=st.multiselect("Brand",brands,default=brands)
    fbodies=st.multiselect("Body style",bodies,default=bodies)
    fcities=st.multiselect("City",cities,default=cities)
    ffuels=st.multiselect("Fuel",fuels,default=fuels)
    st.markdown(f'<div style="margin-top:18px;color:#8a98a5;font-size:.7rem">{len(data):,} rows · {source}</div>',unsafe_allow_html=True)

filtered=data.copy()
if date_range and isinstance(date_range,tuple) and len(date_range)==2:
    filtered=filtered[filtered.order_date.dt.date.between(date_range[0],date_range[1])]
filtered=filtered[filtered.brand.isin(fbrands)&filtered.category.isin(fbodies)&filtered.city.isin(fcities)&filtered.fuel_type.isin(ffuels)]
if filtered.empty: st.warning("No records match the selected filters. Adjust the filters."); st.stop()

st.markdown(f'<div class="header-row"><div><div class="eyebrow">AUTOMOTIVE MARKET · INDIA</div><div class="page-title">Market overview</div><p class="page-desc">A focused view of vehicle sales, demand and customer preferences.</p></div><div class="status-pill">● DATA CONNECTED</div></div>',unsafe_allow_html=True)
st.markdown('<div class="hero"><div class="hero-tag">AUTOVISTA / INTELLIGENCE BRIEF</div><div class="hero-head">Numbers that move the industry.</div><p class="hero-copy">Turn automotive transactions into clear signals — track revenue, compare manufacturers and understand the market mix.</p></div>',unsafe_allow_html=True)

if page=="Overview":
    heading("Performance snapshot",f"{len(filtered):,} records in current view")
    metrics=[
        ("NET REVENUE",inr(filtered.net_sales.sum()),"After discounts"),
        ("VEHICLES SOLD",f'{filtered.quantity.sum():,.0f}',"Units recorded"),
        ("UNIQUE ORDERS",f'{filtered.order_id.nunique():,}',"Distinct order IDs"),
        ("AVERAGE PRICE",inr(filtered.unit_price.mean()),"Average listed price"),
    ]
    cols=st.columns(4)
    for c,(label,value,note) in zip(cols,metrics):
        c.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',unsafe_allow_html=True)
    a,b=st.columns([1.45,1])
    with a:
        st.markdown('<div class="panel-title">Revenue trajectory</div><div class="panel-note">Monthly net revenue · INR</div>',unsafe_allow_html=True)
        monthly=filtered.dropna(subset=["order_date"]).groupby("month",as_index=False).net_sales.sum()
        fig=px.area(monthly,x="month",y="net_sales",template="plotly_dark",labels={"month":"Month","net_sales":"Net revenue"})
        fig.update_traces(line_color="#c8f169",fillcolor="rgba(200,241,105,.12)",hovertemplate="%{x}<br>₹%{y:,.0f}<extra></extra>")
        fig.update_layout(height=330,margin=dict(l=8,r=8,t=15,b=8),paper_bgcolor="#121922",plot_bgcolor="#121922",font_color="#aab5bf",yaxis=dict(gridcolor="#263341"),xaxis=dict(gridcolor="#121922"))

        fig.update_layout(
            font=dict(family="DM Sans, sans-serif",size=12,color="#e8edf1"),
            xaxis=dict(tickfont=dict(color="#c3ced8"),title_font=dict(color="#e8edf1"),gridcolor="#33414f",zerolinecolor="#33414f"),
            yaxis=dict(tickfont=dict(color="#c3ced8"),title_font=dict(color="#e8edf1"),gridcolor="#33414f",zerolinecolor="#33414f"),
            legend=dict(font=dict(color="#e8edf1")),
            hoverlabel=dict(bgcolor="#18222d",font_color="#ffffff",bordercolor="#526273")
        )
        st.plotly_chart(fig,use_container_width=True)
    with b:
        st.markdown('<div class="panel-title">Vehicle mix</div><div class="panel-note">Share by body style</div>',unsafe_allow_html=True)
        body=filtered.groupby("category",as_index=False).quantity.sum()
        fig=px.pie(body,names="category",values="quantity",hole=.68,template="plotly_dark",color_discrete_sequence=["#c8f169","#6d91a5","#d7a65a","#8b80c8","#cf7c85"])
        fig.update_layout(height=330,margin=dict(l=8,r=8,t=15,b=8),paper_bgcolor="#121922",plot_bgcolor="#121922",font_color="#aab5bf",legend_title_text="")
        fig.update_traces(textposition="inside",textinfo="percent")
        st.plotly_chart(fig,use_container_width=True)
    a,b=st.columns(2)
    with a:
        st.markdown('<div class="panel-title">Manufacturer leaderboard</div><div class="panel-note">Top 10 by net revenue</div>',unsafe_allow_html=True)
        brand=filtered.groupby("brand",as_index=False).net_sales.sum().nlargest(10,"net_sales").sort_values("net_sales")
        fig=px.bar(brand,x="net_sales",y="brand",orientation="h",template="plotly_dark",labels={"net_sales":"Revenue (₹)","brand":""})
        fig.update_traces(marker_color="#c8f169")
        fig.update_layout(height=350,margin=dict(l=8,r=8,t=12,b=8),paper_bgcolor="#121922",plot_bgcolor="#121922",font_color="#aab5bf",xaxis=dict(gridcolor="#263341"))
        st.plotly_chart(fig,use_container_width=True)
    with b:
        st.markdown('<div class="panel-title">Powertrain preference</div><div class="panel-note">Vehicle units by fuel type</div>',unsafe_allow_html=True)
        fuel=filtered.groupby("fuel_type",as_index=False).quantity.sum()
        fig=px.bar(fuel,x="fuel_type",y="quantity",template="plotly_dark",labels={"fuel_type":"Fuel","quantity":"Units"})
        fig.update_traces(marker_color="#6d91a5")
        fig.update_layout(height=350,margin=dict(l=8,r=8,t=12,b=8),paper_bgcolor="#121922",plot_bgcolor="#121922",font_color="#aab5bf",yaxis=dict(gridcolor="#263341"))
        st.plotly_chart(fig,use_container_width=True)

elif page=="Vehicle Insights":
    st.markdown('<div class="page-title">Vehicle intelligence</div><p class="page-desc">Compare specifications, price positioning and model performance.</p>',unsafe_allow_html=True)
    a,b=st.columns(2)
    with a:
        st.markdown('<div class="panel-title">Average price by body style</div>',unsafe_allow_html=True)
        spec=filtered.groupby("category",as_index=False).unit_price.mean().sort_values("unit_price",ascending=False)
        fig=px.bar(spec,x="category",y="unit_price",template="plotly_dark",color="category",labels={"unit_price":"Average price (₹)","category":"Body style"})
        fig.update_layout(showlegend=False,height=330,margin=dict(l=8,r=8,t=15,b=8),paper_bgcolor="#121922",plot_bgcolor="#121922",font_color="#aab5bf",yaxis=dict(gridcolor="#263341"))
        st.plotly_chart(fig,use_container_width=True)
    with b:
        st.markdown('<div class="panel-title">Engine size vs efficiency</div>',unsafe_allow_html=True)
        fig=px.scatter(filtered,x="engine_cc",y="mileage_kmpl",color="fuel_type",size="horsepower",hover_name="product",template="plotly_dark",labels={"engine_cc":"Engine (cc)","mileage_kmpl":"Mileage (km/l)","fuel_type":"Fuel"})
        fig.update_layout(height=330,margin=dict(l=8,r=8,t=15,b=8),paper_bgcolor="#121922",plot_bgcolor="#121922",font_color="#aab5bf")
        st.plotly_chart(fig,use_container_width=True)
    heading("Model performance","Top 15 by vehicle volume")
    summary=filtered.groupby(["brand","product","segment"],as_index=False).agg(units=("quantity","sum"),revenue=("net_sales","sum"),avg_price=("unit_price","mean")).sort_values("units",ascending=False).head(15)
    st.dataframe(summary,use_container_width=True,hide_index=True)
    heading("Specification catalogue","Distinct model / variant combinations")
    cols=["brand","product","segment","category","model_year","variant","fuel_type","transmission","engine_cc","horsepower","mileage_kmpl","exterior_color","seating_capacity","unit_price"]
    st.dataframe(filtered[cols].drop_duplicates().sort_values(["brand","product"]),use_container_width=True,hide_index=True)

else:
    st.markdown('<div class="page-title">Data explorer</div><p class="page-desc">Inspect the underlying records and export your filtered analysis.</p>',unsafe_allow_html=True)
    heading("Transaction register",f"{len(filtered):,} rows")
    cols=["order_date","order_id","brand","product","category","segment","model_year","variant","fuel_type","transmission","engine_cc","horsepower","mileage_kmpl","exterior_color","seating_capacity","city","quantity","unit_price","discount_rate","net_sales"]
    st.dataframe(filtered[cols],use_container_width=True,hide_index=True)
    x,y=st.columns(2)
    x.download_button("Export filtered records",filtered.to_csv(index=False).encode("utf-8"),"autovista_filtered.csv","text/csv",use_container_width=True)
    y.download_button("Export full dataset",data.to_csv(index=False).encode("utf-8"),"autovista_full_dataset.csv","text/csv",use_container_width=True)

st.markdown('<div style="border-top:1px solid #263341;margin-top:28px;padding-top:13px;color:#657482;font-size:.68rem">AUTOVISTA · MOBILITY INTELLIGENCE &nbsp; / &nbsp; BUILT WITH PYTHON · PANDAS · PLOTLY · STREAMLIT<br>Portfolio demo uses synthetic sales data. Vehicle specifications are illustrative and not official manufacturer claims.</div>',unsafe_allow_html=True)
