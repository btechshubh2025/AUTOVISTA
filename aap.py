from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
import base64
import hashlib

import pandas as pd
import plotly.express as px
import streamlit as st
from PIL import Image, ImageDraw

# ---------------------------------------------------------------------------
# Brand: palette, logo and favicon
# ---------------------------------------------------------------------------
BG = "#07090D"
SURFACE = "#11151C"
SURFACE2 = "#181D27"
TEXT = "#F5F1E8"
MUTED = "#B4AFA0"
LINE = "#2A2F3A"
ACCENT = "#D4AF6A"
GRID = "#232935"
PLOT = "plotly_dark"
PALETTE = ["#D4AF6A", "#7FA6C9", "#C9855A", "#A79BD8", "#C97C8A", "#6FB7A0", "#8B93A1"]

LOGO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
    '<defs>'
    '<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="8" y1="8" x2="56" y2="56">'
    '<stop offset="0" stop-color="#F3DDA6"/><stop offset=".55" stop-color="#D4AF6A"/>'
    '<stop offset="1" stop-color="#A8823A"/></linearGradient>'
    '<linearGradient id="b" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#1D2330"/><stop offset="1" stop-color="#0A0D12"/></linearGradient>'
    '</defs>'
    '<rect x="1.5" y="1.5" width="61" height="61" rx="16" fill="url(#b)" stroke="url(#g)" stroke-width="1.6"/>'
    '<path d="M16 51 L32 13 L48 51" fill="none" stroke="url(#g)" stroke-width="5" '
    'stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M22.5 39 H41.5" stroke="url(#g)" stroke-width="3.2" stroke-linecap="round"/>'
    '<path d="M32 44 V50" stroke="#F3DDA6" stroke-width="2.4" stroke-linecap="round"/>'
    '</svg>'
)
LOGO_URI = "data:image/svg+xml;base64," + base64.b64encode(LOGO_SVG.encode()).decode()


def make_favicon(size=256):
    """Draw the AutoVista mark as a PNG so the browser tab shows the real logo."""
    big = size * 4  # draw large, then shrink for smooth edges
    s = big / 64
    gold = (226, 190, 120, 255)
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, big - 1, big - 1), radius=int(16 * s), fill=(13, 16, 22, 255),
                        outline=gold, width=max(2, int(1.6 * s)))
    w = int(5 * s)
    pts = [(16 * s, 51 * s), (32 * s, 13 * s), (48 * s, 51 * s)]
    d.line(pts, fill=gold, width=w, joint="curve")
    for x, y in pts:
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=gold)
    d.line([(22.5 * s, 39 * s), (41.5 * s, 39 * s)], fill=gold, width=int(3.2 * s))
    d.line([(32 * s, 44 * s), (32 * s, 50 * s)], fill=(243, 221, 166, 255), width=int(2.4 * s))
    return img.resize((size, size), Image.LANCZOS)


st.set_page_config(
    page_title="AutoVista | Mobility Intelligence",
    page_icon=make_favicon(),
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Styling (dark champagne-gold). Fonts are applied only to text elements so the
# Material icon font keeps working (that is what keeps arrows/collapse icons right).
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{--bg:#07090D;--surface:#11151C;--surface2:#181D27;--text:#F5F1E8;--muted:#B4AFA0;--line:#2A2F3A;
--gold:#D4AF6A;--gold-hi:#F1D9A0;--gold-lo:#A8823A;--ink:#14100A}

html,body,.stApp{font-family:'DM Sans',sans-serif}
.stMarkdown,.stMarkdown p,.stMarkdown li,[data-testid="stWidgetLabel"] p,[data-testid="stCaptionContainer"],
.stTabs [data-baseweb="tab"] p,button p,input,textarea{font-family:'DM Sans',sans-serif}
h1,h2,h3,h4{font-family:'Space Grotesk',sans-serif!important;color:var(--text)!important}
/* Keep icon fonts intact */
[data-testid="stIconMaterial"],.material-icons,.material-symbols-rounded,[class*="material-symbols"]{
  font-family:'Material Symbols Rounded','Material Icons'!important}

.stApp{background:radial-gradient(1100px 560px at 88% -8%,rgba(212,175,106,.12),transparent 60%),
  radial-gradient(900px 480px at -8% 108%,rgba(212,175,106,.09),transparent 55%),var(--bg)!important;color:var(--text)}
[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:transparent!important}
[data-testid="stHeader"]{background:transparent!important}
.block-container{max-width:1600px;padding:1.2rem 2.4rem 3rem}
.stMarkdown p{color:var(--text)}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *{color:var(--muted)!important}
hr{border-color:var(--line)}
a{color:var(--gold)!important}
::-webkit-scrollbar{width:10px;height:10px}::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:#2F3644;border-radius:8px}::-webkit-scrollbar-thumb:hover{background:var(--gold)}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0C0F15,#090B10)!important;border-right:1px solid var(--line)}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p{color:var(--muted)!important;font-size:.78rem;font-weight:600;letter-spacing:.3px}
[data-testid="stSidebar"] [data-testid="stForm"]{border:0!important;padding:0!important;background:transparent!important}
[data-testid="stExpander"]{background:rgba(24,29,39,.55);border:1px solid var(--line)!important;border-radius:12px}
[data-testid="stExpander"] summary p{color:var(--text)!important;font-weight:600}
[data-testid="stFileUploaderDropzone"]{background:var(--surface2)!important;border:1px dashed #4A5160!important;border-radius:12px}
[data-testid="stFileUploaderDropzone"] *{color:var(--muted)!important}

/* ---------- Inputs ---------- */
.stApp [data-baseweb="select"]>div,.stApp [data-baseweb="input"],.stApp [data-baseweb="base-input"],.stApp textarea{
  background:var(--surface2)!important;border-color:#3A4150!important;border-radius:10px!important;color:var(--text)!important}
.stApp [data-baseweb="select"] input,.stApp [data-baseweb="base-input"] input{
  background:transparent!important;color:var(--text)!important;-webkit-text-fill-color:var(--text)!important}
.stApp [data-baseweb="select"] svg{fill:var(--muted)}
.stApp [data-baseweb="select"]>div:focus-within,.stApp [data-baseweb="input"]:focus-within{
  border-color:var(--gold)!important;box-shadow:0 0 0 1px var(--gold)!important}
[data-baseweb="tag"]{background:var(--gold)!important;border-radius:8px!important}
[data-baseweb="tag"] span,[data-baseweb="tag"] svg{color:var(--ink)!important;fill:var(--ink)!important;font-weight:600}
[data-testid="stTickBarMin"],[data-testid="stTickBarMax"]{color:var(--muted)!important}
/* dropdown menus and calendar */
[data-baseweb="popover"]>div{background:var(--surface2)!important;border:1px solid var(--line);border-radius:12px}
[data-baseweb="popover"] ul,[data-baseweb="popover"] [data-baseweb="menu"]{background:var(--surface2)!important}
[data-baseweb="popover"] li,[data-baseweb="popover"] [role="option"]{background:transparent!important;color:var(--text)!important}
[data-baseweb="popover"] li:hover,[data-baseweb="popover"] [role="option"]:hover,
[data-baseweb="popover"] [role="option"][aria-selected="true"]{background:rgba(212,175,106,.16)!important}
[data-baseweb="calendar"]{background:var(--surface2)!important}
[data-baseweb="calendar"] *{color:var(--text)!important}
[data-baseweb="calendar"] [aria-selected="true"],[data-baseweb="calendar"] [aria-selected="true"] *{
  background:var(--gold)!important;color:var(--ink)!important}

/* ---------- Buttons ---------- */
button[kind="primary"],button[kind="primaryFormSubmit"],
button[data-testid="stBaseButton-primary"],button[data-testid="stBaseButton-primaryFormSubmit"]{
  background:linear-gradient(135deg,var(--gold-hi),var(--gold) 60%,#B08D45)!important;border:0!important;
  border-radius:10px!important;min-height:44px;transition:filter .2s,transform .2s,box-shadow .2s}
button[kind="primary"] *,button[kind="primaryFormSubmit"] *,
button[data-testid="stBaseButton-primary"] *,button[data-testid="stBaseButton-primaryFormSubmit"] *{
  color:var(--ink)!important;font-weight:700!important}
button[kind="primary"]:hover,button[kind="primaryFormSubmit"]:hover,
button[data-testid="stBaseButton-primary"]:hover,button[data-testid="stBaseButton-primaryFormSubmit"]:hover{
  filter:brightness(1.07);transform:translateY(-1px);box-shadow:0 8px 22px rgba(212,175,106,.30)}
button[kind="secondary"],button[kind="secondaryFormSubmit"],
button[data-testid="stBaseButton-secondary"],button[data-testid="stBaseButton-secondaryFormSubmit"]{
  background:transparent!important;border:1px solid var(--gold)!important;border-radius:10px!important;min-height:44px}
button[kind="secondary"] *,button[kind="secondaryFormSubmit"] *,
button[data-testid="stBaseButton-secondary"] *,button[data-testid="stBaseButton-secondaryFormSubmit"] *{
  color:var(--gold)!important;font-weight:600!important}
button[kind="secondary"]:hover,button[kind="secondaryFormSubmit"]:hover,
button[data-testid="stBaseButton-secondary"]:hover,button[data-testid="stBaseButton-secondaryFormSubmit"]:hover{
  background:rgba(212,175,106,.12)!important}

/* ---------- Tabs (navigation) ---------- */
.stTabs [data-baseweb="tab-list"]{gap:6px;border-bottom:1px solid var(--line);margin-bottom:6px}
.stTabs button[data-baseweb="tab"]{padding:12px 20px;background:transparent!important;border-radius:10px 10px 0 0}
.stTabs button[data-baseweb="tab"] p{font-size:.95rem;font-weight:600;color:var(--muted)!important}
.stTabs button[data-baseweb="tab"]:hover p{color:var(--text)!important}
.stTabs button[data-baseweb="tab"][aria-selected="true"] p{color:var(--gold)!important}
.stTabs [data-baseweb="tab-highlight"]{background:var(--gold)!important;height:3px;border-radius:3px}
.stTabs [data-baseweb="tab-border"]{background:transparent!important}

/* ---------- Brand + page furniture ---------- */
.av-brand{display:flex;align-items:center;gap:12px;padding:6px 2px 20px}
.av-brand img{width:46px;height:46px;filter:drop-shadow(0 6px 14px rgba(212,175,106,.25))}
.av-wordmark{font-family:'Space Grotesk',sans-serif;font-weight:700;letter-spacing:3px;color:var(--text);line-height:1.05}
.av-wordmark span{color:var(--gold)}
.av-tag{font-size:.6rem;letter-spacing:2.4px;color:var(--muted);margin-top:3px}
.av-topbar{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;
  padding:6px 0 18px;margin-bottom:4px;border-bottom:1px solid var(--line)}
.av-topbar .av-brand{padding:0}
.av-topbar .av-brand img{width:58px;height:58px}
.av-topbar .av-wordmark{font-size:1.75rem}
.av-chips{display:flex;gap:10px;flex-wrap:wrap}
.av-chip{background:rgba(212,175,106,.10);border:1px solid rgba(212,175,106,.35);color:var(--text);
  padding:7px 14px;border-radius:999px;font-size:.78rem;font-weight:500}
.av-chip b{color:var(--gold)}
.av-kicker{font-size:.67rem;letter-spacing:3px;text-transform:uppercase;color:var(--gold);font-weight:800}
.av-hero{position:relative;overflow:hidden;background:linear-gradient(125deg,#181D27 0%,#11151C 62%,#2A2418 100%);
  border:1px solid var(--line);border-radius:20px;padding:26px 30px;margin:20px 0 8px;box-shadow:0 12px 32px rgba(0,0,0,.28)}
.av-hero::before{content:"";position:absolute;inset:0 0 auto 0;height:2px;background:linear-gradient(90deg,transparent,var(--gold),transparent)}
.av-hero::after{content:"";position:absolute;right:-80px;top:-80px;width:260px;height:260px;border-radius:50%;
  background:radial-gradient(circle,rgba(212,175,106,.14),transparent 70%)}
.av-hero-title{font-family:'Space Grotesk',sans-serif;font-size:1.8rem;font-weight:700;color:var(--text);margin:8px 0 6px}
.av-hero-copy{font-size:.88rem;color:var(--muted);margin:0;max-width:780px}
.av-section{position:relative;padding-left:14px;font-family:'Space Grotesk',sans-serif;font-size:1.12rem;
  font-weight:700;color:var(--text);margin:26px 0 4px}
.av-section::before{content:"";position:absolute;left:0;top:.2em;bottom:.2em;width:3px;border-radius:3px;
  background:linear-gradient(180deg,var(--gold),transparent)}
.av-section-note{font-size:.76rem;color:var(--muted);margin:0 0 12px 14px}
.av-kpi{position:relative;overflow:hidden;background:var(--surface);border:1px solid var(--line);border-radius:16px;
  padding:18px 20px;min-height:118px;box-shadow:0 8px 26px rgba(0,0,0,.28);transition:transform .2s,border-color .2s}
.av-kpi::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:linear-gradient(180deg,var(--gold),transparent)}
.av-kpi:hover{transform:translateY(-2px);border-color:var(--gold)}
.av-kpi-label{font-size:.64rem;letter-spacing:1.4px;color:var(--muted);font-weight:800}
.av-kpi-value{font-family:'Space Grotesk',sans-serif;font-size:1.7rem;font-weight:700;color:var(--text);margin-top:10px}
.av-kpi-note{font-size:.7rem;color:var(--muted);margin-top:4px}
.av-panel-title{font-family:'Space Grotesk',sans-serif;font-size:.98rem;font-weight:700;color:var(--text);margin:2px 0}
.av-panel-note{font-size:.72rem;color:var(--muted);margin-bottom:4px}
[class*="st-key-avp-"]{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:16px 18px 10px;
  box-shadow:0 8px 26px rgba(0,0,0,.28);transition:border-color .2s}
[class*="st-key-avp-"]:hover{border-color:rgba(212,175,106,.55)}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
[data-testid="stAlert"]{border-radius:12px}
footer{visibility:hidden}
@media(max-width:850px){.block-container{padding:1rem 1rem 2rem}.av-hero{padding:18px}.av-topbar .av-wordmark{font-size:1.35rem}}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def wide(fn, *args, **kwargs):
    """Stretch a widget/chart to full width on both new and old Streamlit versions."""
    try:
        return fn(*args, width="stretch", **kwargs)
    except Exception:
        return fn(*args, use_container_width=True, **kwargs)


@st.cache_data(show_spinner=False)
def load_data():
    for path in [Path("data/automotive_sales.csv"), Path("automotive_sales.csv")]:
        if path.exists():
            return pd.read_csv(path), path.as_posix()
    return None, None


@st.cache_data(show_spinner=False)
def read_uploaded_csv(file_bytes):
    return pd.read_csv(BytesIO(file_bytes))


def money(value):
    return f"₹{value / 100000:,.2f} L"


def section(title, note=""):
    st.markdown(f'<div class="av-section">{title}</div><div class="av-section-note">{note}</div>',
                unsafe_allow_html=True)


_panel_count = {"n": 0}


@contextmanager
def panel(title, note=""):
    """A real card: the title and the chart live inside the same container."""
    _panel_count["n"] += 1
    try:
        box = st.container(key=f"avp-{_panel_count['n']}")
    except TypeError:  # very old Streamlit without container keys
        box = st.container(border=True)
    with box:
        st.markdown(f'<div class="av-panel-title">{title}</div><div class="av-panel-note">{note}</div>',
                    unsafe_allow_html=True)
        yield


def chart_layout(fig, height=350, showlegend=None):
    fig.update_layout(
        template=PLOT, height=height, autosize=True,
        paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font=dict(family="DM Sans", size=12, color=TEXT),
        margin=dict(l=12, r=12, t=18, b=12),
        hoverlabel=dict(bgcolor=SURFACE2, font_color=TEXT, bordercolor=LINE),
        xaxis=dict(tickfont=dict(color=MUTED), title_font=dict(color=TEXT), gridcolor=GRID, zerolinecolor=GRID),
        yaxis=dict(tickfont=dict(color=MUTED), title_font=dict(color=TEXT), gridcolor=GRID, zerolinecolor=GRID),
        legend=dict(font=dict(color=TEXT), bgcolor="rgba(0,0,0,0)"),
    )
    if showlegend is not None:
        fig.update_layout(showlegend=showlegend)
    return fig


def show_chart(fig):
    try:
        import inspect
        if "width" in inspect.signature(st.plotly_chart).parameters:
            return st.plotly_chart(fig, width="stretch")
    except Exception:
        pass
    return st.plotly_chart(fig, use_container_width=True)


def show_table(data, height=390):
    wide(st.dataframe, data, hide_index=True, height=height)


def brand_block():
    st.markdown(
        f'<div class="av-brand"><img src="{LOGO_URI}" alt="AutoVista"/>'
        '<div><div class="av-wordmark" style="font-size:1.2rem">AUTO<span>VISTA</span></div>'
        '<div class="av-tag">MOBILITY INTELLIGENCE</div></div></div>',
        unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Data source (sidebar)
# ---------------------------------------------------------------------------
default_df, default_source = load_data()
with st.sidebar:
    brand_block()
    st.markdown('<div class="av-kicker" style="margin-bottom:8px">DATA SOURCE</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("Import vehicle sales CSV", type=["csv"])
    if uploaded:
        try:
            raw, source = read_uploaded_csv(uploaded.getvalue()), uploaded.name
        except Exception as exc:
            st.error(f"Could not read CSV: {exc}")
            st.stop()
    elif default_df is not None:
        raw, source = default_df.copy(), default_source
    else:
        raw, source = None, "No dataset"

if raw is None:
    st.markdown(f'<div class="av-topbar"><div class="av-brand"><img src="{LOGO_URI}" alt="AutoVista"/>'
                '<div><div class="av-wordmark">AUTO<span>VISTA</span></div>'
                '<div class="av-tag">MOBILITY INTELLIGENCE</div></div></div></div>', unsafe_allow_html=True)
    st.info("Add data/automotive_sales.csv to the repository or upload a CSV in the sidebar.")
    st.stop()

raw.columns = [str(c).strip() for c in raw.columns]
required = {"order_date", "order_id", "city", "category", "product", "quantity", "unit_price", "discount_rate",
            "brand", "model_year", "fuel_type", "transmission", "engine_cc", "horsepower", "mileage_kmpl",
            "exterior_color", "seating_capacity", "variant", "segment"}
missing = required - set(raw.columns)
if missing:
    st.error("Dataset is missing required columns: " + ", ".join(sorted(missing)))
    st.stop()


@st.cache_data(show_spinner=False)
def prepare_dataset(raw_frame):
    data = raw_frame.copy()
    data.columns = [str(c).strip() for c in data.columns]
    data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce")
    for col in ["quantity", "unit_price", "discount_rate", "model_year", "engine_cc", "horsepower",
                "mileage_kmpl", "seating_capacity"]:
        data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0)
    data["gross_sales"] = data["quantity"] * data["unit_price"]
    data["net_sales"] = data["gross_sales"] * (1 - data["discount_rate"].clip(0, 1))
    data["month"] = data["order_date"].dt.to_period("M").astype(str)
    return data


df = prepare_dataset(raw)

# ---------------------------------------------------------------------------
# Filters (sidebar form with Apply + Reset)
# ---------------------------------------------------------------------------
dates = df["order_date"].dropna()
brands = sorted(df.brand.dropna().astype(str).unique())
bodies = sorted(df.category.dropna().astype(str).unique())
cities = sorted(df.city.dropna().astype(str).unique())
fuels = sorted(df.fuel_type.dropna().astype(str).unique())
transmissions = sorted(df.transmission.dropna().astype(str).unique())
segments = sorted(df.segment.dropna().astype(str).unique())
variants = sorted(df.variant.dropna().astype(str).unique())
colors = sorted(df.exterior_color.dropna().astype(str).unique())
years = sorted(df.model_year.dropna().astype(int).unique().tolist())
seats = sorted(df.seating_capacity.dropna().astype(int).unique().tolist())

price_min, price_max = float(df.unit_price.min()), float(df.unit_price.max())
engine_min, engine_max = float(df.engine_cc.min()), float(df.engine_cc.max())
mileage_min, mileage_max = float(df.mileage_kmpl.min()), float(df.mileage_kmpl.max())
hp_min, hp_max = float(df.horsepower.min()), float(df.horsepower.max())
qty_min, qty_max = float(df.quantity.min()), float(df.quantity.max())
disc_min, disc_max = float(df.discount_rate.min()) * 100, float(df.discount_rate.max()) * 100
date_min = dates.min().date() if not dates.empty else None
date_max = dates.max().date() if not dates.empty else None

# Keys are tied to the dataset, so uploading a new CSV starts from clean filters.
sig = hashlib.md5(f"{source}|{len(df)}|{','.join(df.columns)}".encode()).hexdigest()[:8]


def K(name):
    return f"flt_{sig}_{name}"


defaults = {
    "date": (date_min, date_max) if date_min else None,
    "brand": brands, "body": bodies, "city": cities, "fuel": fuels,
    "trans": transmissions, "segment": segments, "variant": variants,
    "color": colors, "year": years, "seat": seats,
    "price": (price_min, price_max), "engine": (engine_min, engine_max),
    "mileage": (mileage_min, mileage_max), "hp": (hp_min, hp_max),
    "qty": (qty_min, qty_max), "disc": (disc_min, disc_max), "query": "",
}
for _name, _val in defaults.items():
    if _val is not None:
        st.session_state.setdefault(K(_name), list(_val) if isinstance(_val, list) else _val)


def reset_filters():
    for name, val in defaults.items():
        if val is not None:
            st.session_state[K(name)] = list(val) if isinstance(val, list) else val


def range_slider(label, name, lo, hi, step, fmt="%.0f"):
    if lo >= hi:
        return (lo, hi)
    return st.slider(label, min_value=lo, max_value=hi, step=step, format=fmt, key=K(name))


with st.sidebar:
    st.markdown('<div class="av-kicker" style="margin:22px 0 8px">REPORT FILTERS</div>', unsafe_allow_html=True)
    with st.form("autovista_filters"):
        if date_min:
            date_range = st.date_input("Sales period", min_value=date_min, max_value=date_max,
                                       format="DD/MM/YYYY", key=K("date"))
        else:
            date_range = None
        fbrands = st.multiselect("Manufacturer", brands, key=K("brand"))
        fbodies = st.multiselect("Body style", bodies, key=K("body"))
        fcities = st.multiselect("City", cities, key=K("city"))
        ffuels = st.multiselect("Powertrain / fuel", fuels, key=K("fuel"))
        with st.expander("More vehicle filters"):
            ftransmissions = st.multiselect("Transmission", transmissions, key=K("trans"))
            fsegments = st.multiselect("Customer segment", segments, key=K("segment"))
            fvariants = st.multiselect("Variant", variants, key=K("variant"))
            fcolors = st.multiselect("Exterior colour", colors, key=K("color"))
            fyears = st.multiselect("Model year", years, key=K("year"))
            fseats = st.multiselect("Seating capacity", seats, key=K("seat"))
        with st.expander("Price, performance & discount"):
            price_range = range_slider("Listed price (₹)", "price", price_min, price_max,
                                       max(1.0, (price_max - price_min) / 100))
            engine_range = range_slider("Engine displacement (cc)", "engine", engine_min, engine_max,
                                        max(1.0, (engine_max - engine_min) / 100))
            mileage_range = range_slider("Mileage (km/l)", "mileage", mileage_min, mileage_max,
                                         max(0.1, (mileage_max - mileage_min) / 100), "%.1f")
            horsepower_range = range_slider("Power (HP)", "hp", hp_min, hp_max,
                                            max(1.0, (hp_max - hp_min) / 100))
            quantity_range = range_slider("Units per transaction", "qty", qty_min, qty_max, 1.0)
            discount_range = range_slider("Discount (%)", "disc", disc_min, disc_max, 1.0)
        query = st.text_input("Search order / model / brand / city", key=K("query"),
                              placeholder="e.g. CAR00012, Nexon, Honda, Jaipur")
        b1, b2 = st.columns([2, 1])
        wide(b1.form_submit_button, "Apply filters", type="primary")
        wide(b2.form_submit_button, "Reset", on_click=reset_filters)
    st.markdown(f'<div style="font-size:.7rem;color:{MUTED};margin-top:12px">{len(df):,} source records · {source}</div>',
                unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Apply filters. An empty selection means "all", so the report can never blank out.
# ---------------------------------------------------------------------------
filtered = df.copy()
active = []


def apply_multi(frame, column, selected, all_values, label):
    if selected and len(selected) < len(all_values):
        active.append(label)
        return frame[frame[column].isin(selected)]
    return frame


def apply_range(frame, column, rng, lo, hi, label, scale=1.0):
    if rng[0] > lo or rng[1] < hi:
        active.append(label)
        return frame[frame[column].between(rng[0] / scale, rng[1] / scale)]
    return frame


if isinstance(date_range, (tuple, list)) and len(date_range) == 2 and all(date_range):
    if date_range[0] > date_min or date_range[1] < date_max:
        active.append("Sales period")
        filtered = filtered[filtered.order_date.dt.date.between(date_range[0], date_range[1])]

filtered = apply_multi(filtered, "brand", fbrands, brands, "Manufacturer")
filtered = apply_multi(filtered, "category", fbodies, bodies, "Body style")
filtered = apply_multi(filtered, "city", fcities, cities, "City")
filtered = apply_multi(filtered, "fuel_type", ffuels, fuels, "Powertrain")
filtered = apply_multi(filtered, "transmission", ftransmissions, transmissions, "Transmission")
filtered = apply_multi(filtered, "segment", fsegments, segments, "Segment")
filtered = apply_multi(filtered, "variant", fvariants, variants, "Variant")
filtered = apply_multi(filtered, "exterior_color", fcolors, colors, "Colour")
filtered = apply_multi(filtered, "model_year", fyears, years, "Model year")
filtered = apply_multi(filtered, "seating_capacity", fseats, seats, "Seating")
filtered = apply_range(filtered, "unit_price", price_range, price_min, price_max, "Price")
filtered = apply_range(filtered, "engine_cc", engine_range, engine_min, engine_max, "Engine")
filtered = apply_range(filtered, "mileage_kmpl", mileage_range, mileage_min, mileage_max, "Mileage")
filtered = apply_range(filtered, "horsepower", horsepower_range, hp_min, hp_max, "Power")
filtered = apply_range(filtered, "quantity", quantity_range, qty_min, qty_max, "Units")
filtered = apply_range(filtered, "discount_rate", discount_range, disc_min, disc_max, "Discount", scale=100.0)

if query.strip():
    active.append("Search")
    term = query.strip().lower()
    searchable = filtered[["order_id", "product", "brand", "city", "variant"]].astype(str).apply(
        lambda col: col.str.lower().str.contains(term, na=False, regex=False))
    filtered = filtered[searchable.any(axis=1)]

if filtered.empty:
    st.warning("No records match these filters. Showing the full dataset until you broaden or reset the filters.")
    filtered = df.copy()
    active = []

# ---------------------------------------------------------------------------
# Header, hero and KPIs
# ---------------------------------------------------------------------------
n_active = len(active)
filter_text = f"<b>{n_active}</b> filter{'s' if n_active != 1 else ''} active" if n_active else "<b>All</b> data · no filters"
st.markdown(
    f'<div class="av-topbar"><div class="av-brand"><img src="{LOGO_URI}" alt="AutoVista"/>'
    '<div><div class="av-wordmark">AUTO<span>VISTA</span></div><div class="av-tag">MOBILITY INTELLIGENCE</div></div></div>'
    f'<div class="av-chips"><span class="av-chip"><b>{len(filtered):,}</b> of {len(df):,} records</span>'
    f'<span class="av-chip">{filter_text}</span></div></div>',
    unsafe_allow_html=True)
st.markdown(
    '<div class="av-hero"><div class="av-kicker">INDIA AUTOMOTIVE MARKET · EXECUTIVE REPORT</div>'
    '<div class="av-hero-title">Understand what is driving the road ahead.</div>'
    f'<p class="av-hero-copy">Explore sales performance, compare manufacturers and uncover vehicle preferences from '
    f'{len(filtered):,} filtered records. Use the filters in the sidebar and the tabs below to refine and navigate the report.</p></div>',
    unsafe_allow_html=True)

section("Executive performance", "Core commercial indicators for the selected market and date range")
kpis = [
    ("NET REVENUE", money(filtered.net_sales.sum()), "After applied discounts"),
    ("VEHICLES SOLD", f"{filtered.quantity.sum():,.0f}", "Units recorded"),
    ("UNIQUE ORDERS", f"{filtered.order_id.nunique():,}", "Distinct transactions"),
    ("AVERAGE LIST PRICE", money(filtered.unit_price.mean()), "Average listed vehicle price"),
]
for col, (label, value, note) in zip(st.columns(4), kpis):
    col.markdown(f'<div class="av-kpi"><div class="av-kpi-label">{label}</div>'
                 f'<div class="av-kpi-value">{value}</div><div class="av-kpi-note">{note}</div></div>',
                 unsafe_allow_html=True)

st.write("")
tab_sales, tab_vehicle, tab_models, tab_data = st.tabs(
    ["Sales performance", "Vehicle intelligence", "Models & catalogue", "Data explorer"])

# ---------------------------------------------------------------------------
# Tab 1: Sales performance
# ---------------------------------------------------------------------------
with tab_sales:
    section("Sales performance", "Revenue trends and the shape of the vehicle market")
    left, right = st.columns([1.45, 1])
    with left:
        with panel("Revenue trajectory", "Monthly net revenue · INR"):
            monthly = filtered.dropna(subset=["order_date"]).groupby("month", as_index=False).net_sales.sum()
            fig = px.area(monthly, x="month", y="net_sales", template=PLOT,
                          labels={"month": "Month", "net_sales": "Net revenue"}, color_discrete_sequence=[ACCENT])
            fig.update_traces(line_color=ACCENT, fillcolor="rgba(212,175,106,.16)",
                              hovertemplate="%{x}<br>₹%{y:,.0f}<extra></extra>")
            chart_layout(fig, 360)
            show_chart(fig)
    with right:
        with panel("Vehicle mix", "Units by body style"):
            body = filtered.groupby("category", as_index=False).quantity.sum()
            fig = px.pie(body, names="category", values="quantity", hole=.66, template=PLOT,
                         color_discrete_sequence=PALETTE)
            fig.update_traces(
                textposition="inside", textinfo="percent",
                textfont=dict(color="#14100A", size=12),
                marker=dict(line=dict(color=SURFACE, width=3)),
                hovertemplate="<b>%{label}</b><br>%{value:,.0f} vehicles<br>%{percent}<extra></extra>")
            fig.update_layout(
                annotations=[dict(text=f"<b>{filtered.quantity.sum():,.0f}</b><br><span style='font-size:11px'>UNITS</span>",
                                  x=0.5, y=0.5, showarrow=False, font=dict(color=TEXT, size=19))],
                legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center", font=dict(color=TEXT, size=11)))
            chart_layout(fig, 360)
            show_chart(fig)
    st.write("")
    left, right = st.columns(2)
    with left:
        with panel("Manufacturer leaderboard", "Top 10 manufacturers by net revenue"):
            brand = (filtered.groupby("brand", as_index=False).net_sales.sum()
                     .nlargest(10, "net_sales").sort_values("net_sales"))
            fig = px.bar(brand, x="net_sales", y="brand", orientation="h", template=PLOT,
                         labels={"net_sales": "Net revenue (₹)", "brand": ""}, color_discrete_sequence=[ACCENT])
            chart_layout(fig, 370)
            show_chart(fig)
    with right:
        with panel("Powertrain preference", "Vehicle units by fuel type"):
            fuel = filtered.groupby("fuel_type", as_index=False).quantity.sum()
            fig = px.bar(fuel, x="fuel_type", y="quantity", template=PLOT,
                         labels={"fuel_type": "Powertrain", "quantity": "Units"},
                         color="fuel_type", color_discrete_sequence=PALETTE)
            chart_layout(fig, 370, showlegend=False)
            show_chart(fig)

# ---------------------------------------------------------------------------
# Tab 2: Vehicle intelligence
# ---------------------------------------------------------------------------
with tab_vehicle:
    section("Vehicle intelligence", "Compare price positioning, engineering specifications and popular models")
    left, right = st.columns(2)
    with left:
        with panel("Average price by body style", "Listed price comparison · INR"):
            spec = (filtered.groupby("category", as_index=False).unit_price.mean()
                    .sort_values("unit_price", ascending=False))
            fig = px.bar(spec, x="category", y="unit_price", template=PLOT, color="category",
                         labels={"unit_price": "Average price (₹)", "category": "Body style"},
                         color_discrete_sequence=PALETTE)
            chart_layout(fig, 380, showlegend=False)
            show_chart(fig)
    with right:
        with panel("Engine size vs efficiency", "Engine displacement and mileage by powertrain"):
            fig = px.scatter(filtered, x="engine_cc", y="mileage_kmpl", color="fuel_type", size="horsepower",
                             hover_name="product", template=PLOT,
                             labels={"engine_cc": "Engine (cc)", "mileage_kmpl": "Mileage (km/l)",
                                     "fuel_type": "Powertrain"},
                             color_discrete_sequence=PALETTE)
            chart_layout(fig, 380)
            show_chart(fig)

# ---------------------------------------------------------------------------
# Tab 3: Models & catalogue
# ---------------------------------------------------------------------------
with tab_models:
    section("Manufacturer & model performance", "Top 15 model combinations by vehicle volume")
    model_summary = (filtered.groupby(["brand", "product", "segment"], as_index=False)
                     .agg(units=("quantity", "sum"), net_revenue=("net_sales", "sum"),
                          average_price=("unit_price", "mean"))
                     .sort_values("units", ascending=False).head(15))
    show_table(model_summary, height=390)
    section("Vehicle specification catalogue", "Distinct model and variant combinations in the selected dataset")
    spec_cols = ["brand", "product", "segment", "category", "model_year", "variant", "fuel_type", "transmission",
                 "engine_cc", "horsepower", "mileage_kmpl", "exterior_color", "seating_capacity", "unit_price"]
    show_table(filtered[spec_cols].drop_duplicates().sort_values(["brand", "product"]), height=430)

# ---------------------------------------------------------------------------
# Tab 4: Data explorer
# ---------------------------------------------------------------------------
with tab_data:
    section("Transaction data explorer", f"{len(filtered):,} filtered transactions · inspect and export the underlying data")
    transaction_cols = ["order_date", "order_id", "brand", "product", "category", "segment", "model_year", "variant",
                        "fuel_type", "transmission", "engine_cc", "horsepower", "mileage_kmpl", "exterior_color",
                        "seating_capacity", "city", "quantity", "unit_price", "discount_rate", "net_sales"]
    show_table(filtered[transaction_cols], height=470)
    d1, d2 = st.columns(2)
    wide(d1.download_button, "Download filtered transactions", filtered.to_csv(index=False).encode("utf-8"),
         "autovista_filtered.csv", "text/csv", type="primary")
    wide(d2.download_button, "Download complete dataset", df.to_csv(index=False).encode("utf-8"),
         "autovista_full_dataset.csv", "text/csv", type="primary")

st.markdown(
    f'<div style="border-top:1px solid {LINE};margin-top:34px;padding-top:16px;color:{MUTED};font-size:.7rem">'
    'AUTOVISTA · MOBILITY INTELLIGENCE &nbsp; / &nbsp; PYTHON · PANDAS · PLOTLY · STREAMLIT<br>'
    'Portfolio demonstration uses synthetic sales data. Vehicle specifications are illustrative, '
    'not official manufacturer claims.</div>', unsafe_allow_html=True)
