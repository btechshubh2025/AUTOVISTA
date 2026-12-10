from pathlib import Path
import pandas as pd
from io import BytesIO
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="AutoVista | Mobility Intelligence", page_icon="◈", layout="wide", initial_sidebar_state="expanded")

# Detect the active Streamlit theme so app text and charts follow Light / Dark settings.
try:
    THEME = (st.get_option("theme.base") or "dark").lower()
except Exception:
    THEME = "dark"
DARK = THEME != "light"
BG = "#07090D" if DARK else "#F7F4EE"
SURFACE = "#11151C" if DARK else "#FFFFFF"
SURFACE2 = "#181D27" if DARK else "#F0EBE0"
TEXT = "#F5F1E8" if DARK else "#14110C"
MUTED = "#B4AFA0" if DARK else "#5C5648"
LINE = "#2A2F3A" if DARK else "#DDD5C4"
ACCENT = "#D4AF6A" if DARK else "#8A6A22"
ACCENT_SOFT = "rgba(212,175,106,.12)" if DARK else "rgba(138,106,34,.10)"
PLOT = "plotly_dark" if DARK else "plotly_white"
GRID = "#232935" if DARK else "#E6E0D2"
PALETTE = ["#D4AF6A", "#7FA6C9", "#C9855A", "#A79BD8", "#C97C8A", "#6FB7A0", "#8B93A1"]

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{{--av-bg:{BG};--av-surface:{SURFACE};--av-surface2:{SURFACE2};--av-text:{TEXT};--av-muted:{MUTED};--av-line:{LINE};--av-accent:{ACCENT};}}
html,body,[class*="css"]{{font-family:'DM Sans',sans-serif}}
.stApp,[data-testid="stAppViewContainer"]{{background:var(--av-bg)!important;color:var(--av-text)!important}}
[data-testid="stHeader"]{{background:var(--av-bg)!important}}
.block-container{{max-width:1600px;padding:1.7rem 2.5rem 3rem}}
h1,h2,h3,h4,p,label,span,small,div{{}}
h1,h2,h3{{color:var(--av-text)!important;font-family:'Space Grotesk',sans-serif}}
p,.stCaption{{color:var(--av-muted)}}
[data-testid="stSidebar"]{{background:{'#0C0F15' if DARK else '#FFFFFF'}!important;border-right:1px solid {LINE};box-shadow:{'5px 0 24px rgba(0,0,0,.12)' if DARK else '3px 0 18px rgba(20,35,50,.05)'}}}
[data-testid="stSidebar"] *{{color:{TEXT}}}
[data-testid="stSidebar"] label,[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{{color:{TEXT}!important}}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{{color:{MUTED}!important}}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *{{color:{MUTED}!important}}
[data-testid="stSidebar"] [data-baseweb="select"]>div,
[data-testid="stSidebar"] [data-testid="stDateInput"] input{{
  background:#FFFFFF!important;
  color:#17212B!important;
  -webkit-text-fill-color:#17212B!important;
  caret-color:#17212B!important;
  opacity:1!important;
  border:1px solid {'#4A5160' if DARK else '#CBD5DF'}!important;
  border-radius:10px!important;
}}
[data-testid="stSidebar"] [data-testid="stDateInput"] input::placeholder{{
  color:#667583!important;
  -webkit-text-fill-color:#667583!important;
  opacity:1!important;
}}
[data-testid="stSidebar"] [data-testid="stDateInput"] button{{
  background:#FFFFFF!important;
  color:#17212B!important;
  border:0!important;
}}
[data-testid="stSidebar"] [data-testid="stDateInput"] button svg{{
  fill:#17212B!important;
  color:#17212B!important;
  stroke:#17212B!important;
}}
[data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"],
[data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"] *{{
  color:#17212B!important;
  -webkit-text-fill-color:#17212B!important;
  opacity:1!important;
}}
[data-testid="stSidebar"] [data-testid="stDateInput"] [role="button"]{{
  color:#17212B!important;
}}
[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button,
[data-testid="stSidebar"] [data-testid="stForm"] button[kind="primaryFormSubmit"],
[data-testid="stSidebar"] button[kind="primaryFormSubmit"]{{background:{ACCENT}!important;color:{'#14100A' if DARK else '#FFFFFF'}!important;-webkit-text-fill-color:{'#14100A' if DARK else '#FFFFFF'}!important;border:1px solid {ACCENT}!important;border-radius:10px!important;font-weight:800!important;min-height:44px!important;opacity:1!important;visibility:visible!important;box-shadow:0 4px 14px rgba(0,0,0,.14)!important}}
[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button *,
[data-testid="stSidebar"] button[kind="primaryFormSubmit"] *{{color:{'#14100A' if DARK else '#FFFFFF'}!important;-webkit-text-fill-color:{'#14100A' if DARK else '#FFFFFF'}!important;visibility:visible!important;opacity:1!important}}
[data-testid="stSidebar"] [data-testid="stForm"]{{overflow:visible!important}}

[data-testid="stSidebar"] [data-testid="stFileUploader"] section{{background:{'#161B24' if DARK else '#FFFFFF'}!important;border:1px dashed {'#4A5160' if DARK else '#B8C5D0'}!important;border-radius:12px}}
[data-testid="stSidebar"] [data-testid="stFileUploader"] button{{background:{ACCENT}!important;color:{'#14100A' if DARK else '#FFFFFF'}!important;border:0!important}}
/* Date range: force legible text in the input and calendar in both app themes */
[data-testid="stSidebar"] [data-testid="stDateInput"],
[data-testid="stSidebar"] [data-testid="stDateInput"] *,
[data-testid="stSidebar"] [data-testid="stDateInput"] input,
[data-testid="stSidebar"] [data-testid="stDateInput"] input *{{
  color:#17212B!important;
  -webkit-text-fill-color:#17212B!important;
  caret-color:#17212B!important;
  opacity:1!important;
}}
[data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"],
[data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"] > div{{
  background:#FFFFFF!important;
  border-color:#AEBBC6!important;
}}
[data-testid="stSidebar"] [data-testid="stDateInput"] [aria-selected="true"],
[data-testid="stSidebar"] [data-testid="stDateInput"] [aria-selected="true"] *{{
  background:#D4AF6A!important;
  color:#17212B!important;
  -webkit-text-fill-color:#17212B!important;
}}
[data-baseweb="popover"] [data-baseweb="calendar"],
[data-baseweb="popover"] [data-baseweb="calendar"] *{{
  color:#17212B!important;
  -webkit-text-fill-color:#17212B!important;
}}
[data-baseweb="popover"] [data-baseweb="calendar"]{{background:#FFFFFF!important}}

[data-baseweb="popover"],[data-baseweb="calendar"]{{background:#fff!important;color:#17212B!important}}
[data-baseweb="calendar"] *{{color:#17212B!important}}
[data-baseweb="calendar"] [aria-selected="true"],[data-baseweb="calendar"] [aria-selected="true"] *{{background:#8A6A22!important;color:#fff!important}}
[data-baseweb="menu"],[role="listbox"]{{background:#fff!important;color:#17212B!important}}
[data-baseweb="menu"] *,[role="listbox"] *{{color:#17212B!important}}
[data-baseweb="tag"]{{background:{ACCENT}!important;color:#14100A!important}}
[data-baseweb="tag"] *{{color:#14100A!important}}
.av-brand{{display:flex;align-items:center;gap:12px;padding:7px 2px 25px}}
.av-mark{{width:43px;height:43px;border-radius:14px;background:{ACCENT};color:#111!important;display:grid;place-items:center;font-size:25px;font-weight:800}}
.av-brand-name{{font-family:'Space Grotesk';font-size:1.18rem;font-weight:700;letter-spacing:1.5px;color:{TEXT}}}
.av-brand-sub{{font-size:.58rem;letter-spacing:1.8px;color:{MUTED}}}
.av-kicker{{font-size:.67rem;letter-spacing:2px;text-transform:uppercase;color:{ACCENT};font-weight:800}}
.av-title{{font-family:'Space Grotesk';font-size:2.15rem;line-height:1.15;font-weight:700;color:var(--av-text);margin:6px 0}}
.av-subtitle{{color:var(--av-muted);font-size:.91rem}}
.av-hero{{background:linear-gradient(115deg,{SURFACE2},{SURFACE});border:1px solid var(--av-line);border-radius:18px;padding:24px 27px;margin:22px 0 25px}}
.av-hero-tag{{font-size:.64rem;letter-spacing:1.8px;color:{ACCENT};font-weight:800}}
.av-hero-title{{font-family:'Space Grotesk';font-size:1.65rem;font-weight:700;color:var(--av-text);margin:6px 0}}
.av-hero-copy{{font-size:.85rem;color:var(--av-muted);margin:0;max-width:760px}}
.av-section{{font-family:'Space Grotesk';font-size:1.12rem;font-weight:700;color:var(--av-text);margin:27px 0 4px}}
.av-section-note{{font-size:.75rem;color:var(--av-muted);margin-bottom:12px}}
.av-kpi{{background:var(--av-surface);border:1px solid var(--av-line);border-radius:15px;padding:17px 18px;min-height:118px;box-shadow:0 7px 24px rgba(0,0,0,.045)}}
.av-kpi-label{{font-size:.64rem;letter-spacing:1.25px;color:var(--av-muted);font-weight:800}}
.av-kpi-value{{font-family:'Space Grotesk';font-size:1.65rem;font-weight:700;color:var(--av-text);margin-top:10px}}
.av-kpi-note{{font-size:.7rem;color:var(--av-muted);margin-top:4px}}
.av-panel{{background:var(--av-surface);border:1px solid var(--av-line);border-radius:15px;padding:13px 14px 5px;margin-bottom:15px}}
.av-panel-title{{font-family:'Space Grotesk';font-size:.95rem;font-weight:700;color:var(--av-text);margin:3px 0}}
.av-panel-note{{font-size:.72rem;color:var(--av-muted);margin-bottom:5px}}
div[data-testid="stDataFrame"]{{border:1px solid var(--av-line);border-radius:12px;overflow:hidden}}
.stButton button,.stDownloadButton button{{background:{ACCENT}!important;color:{'#14100A' if DARK else '#FFFFFF'}!important;border:1px solid {ACCENT}!important;border-radius:9px!important;font-weight:700!important}}
.stButton button:hover,.stDownloadButton button:hover{{filter:brightness(.94);box-shadow:0 5px 18px rgba(212,175,106,.28)}}
.stButton button *, .stDownloadButton button *{{color:{'#14100A' if DARK else '#FFFFFF'}!important;-webkit-text-fill-color:{'#14100A' if DARK else '#FFFFFF'}!important}}
[data-testid="stDataFrame"] [role="columnheader"]{{font-weight:700!important}}
[data-testid="stDataFrame"] [role="gridcell"]{{font-size:12px!important}}
hr{{border-color:var(--av-line)}}
footer{{visibility:hidden}}
/* Keep Streamlit header controls available so the sidebar can always be reopened. */
[data-testid="stToolbar"]{{visibility:visible!important;display:flex!important}}
[data-testid="stSidebarCollapsedControl"]{{visibility:visible!important;display:flex!important;z-index:100001!important}}
[data-testid="stSidebar"]{{visibility:visible!important}}
@media(max-width:850px){{.block-container{{padding:1rem 1rem 2rem}}.av-title{{font-size:1.65rem}}.av-hero{{padding:18px}}}}

/* FINAL DATE PICKER OVERRIDES — keep after all theme rules */
[data-testid="stSidebar"] [data-testid="stDateInput"] input,
[data-testid="stSidebar"] [data-testid="stDateInput"] input:focus,
[data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"],
[data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"] > div,
[data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"] > div *,
[data-testid="stSidebar"] [data-testid="stDateInput"] [contenteditable="true"] {{
  background-color:#FFFFFF!important;
  color:#111827!important;
  -webkit-text-fill-color:#111827!important;
  caret-color:#111827!important;
  opacity:1!important;
  text-shadow:none!important;
}}
[data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"] {{
  border:1px solid #AEBBC6!important;
  border-radius:10px!important;
}}
[data-testid="stSidebar"] [data-testid="stDateInput"] button,
[data-testid="stSidebar"] [data-testid="stDateInput"] button *,
[data-testid="stSidebar"] [data-testid="stDateInput"] svg {{
  background-color:#FFFFFF!important;
  color:#111827!important;
  fill:#111827!important;
  stroke:#111827!important;
  -webkit-text-fill-color:#111827!important;
  opacity:1!important;
}}
[data-baseweb="popover"] [data-baseweb="calendar"],
[data-baseweb="popover"] [data-baseweb="calendar"] * {{
  color:#111827!important;
  -webkit-text-fill-color:#111827!important;
}}
[data-baseweb="popover"] [data-baseweb="calendar"] {{
  background:#FFFFFF!important;
}}
[data-baseweb="popover"] [data-baseweb="calendar"] [aria-selected="true"],
[data-baseweb="popover"] [data-baseweb="calendar"] [aria-selected="true"] * {{
  background:#D4AF6A!important;
  color:#111827!important;
  -webkit-text-fill-color:#111827!important;
}}

/* Global high-contrast premium sales dashboard controls */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
  background:var(--av-bg)!important;
  color:var(--av-text)!important;
}}
[data-testid="stSidebar"] {{
  background:{'#0C0F15' if DARK else '#EFEAE0'}!important;
  border-right:1px solid {LINE}!important;
}}
[data-testid="stSidebar"] * {{
  color:{TEXT}!important;
}}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
  color:{TEXT}!important;
  font-weight:600!important;
}}
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea,
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-baseweb="input"] > div {{
  background:{'#181D27' if DARK else '#FFFFFF'}!important;
  color:{'#F8FAFC' if DARK else '#14110C'}!important;
  -webkit-text-fill-color:{'#F8FAFC' if DARK else '#14110C'}!important;
  border:1px solid {LINE}!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] span,
[data-testid="stSidebar"] [data-baseweb="select"] input {{
  color:{'#F8FAFC' if DARK else '#14110C'}!important;
  -webkit-text-fill-color:{'#F8FAFC' if DARK else '#14110C'}!important;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] {{
  background:{SURFACE}!important;
  border:1px solid {LINE}!important;
  border-radius:12px!important;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] summary {{
  color:{TEXT}!important;
  font-weight:700!important;
}}
[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button {{
  background:{ACCENT}!important;
  color:#14100A!important;
  -webkit-text-fill-color:#14100A!important;
  border:1px solid {ACCENT}!important;
  font-weight:800!important;
  border-radius:10px!important;
  min-height:46px!important;
  box-shadow:0 5px 16px rgba(0,0,0,.16)!important;
}}
[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button * {{
  color:#14100A!important;
  -webkit-text-fill-color:#14100A!important;
}}
[data-testid="stDataFrame"], [data-testid="stTable"] {{
  border:1px solid {LINE}!important;
  border-radius:12px!important;
  overflow:hidden!important;
}}
[data-testid="stDownloadButton"] button,
[data-testid="stButton"] button {{
  border:1px solid {LINE}!important;
  border-radius:10px!important;
  font-weight:700!important;
}}
[data-testid="stMarkdownContainer"] p,
[data-testid="stCaptionContainer"] *,
[data-testid="stMetricLabel"] *,
[data-testid="stMetricValue"] {{
  color:{TEXT if DARK else '#14110C'}!important;
}}
[data-testid="stCaptionContainer"] * {{
  color:{MUTED}!important;
}}
[data-testid="stAlert"] * {{
  color:{TEXT}!important;
}}
.av-hero {{
  background:linear-gradient(125deg,{SURFACE2} 0%,{SURFACE} 65%,{'#2A2418' if DARK else '#EADFC6'} 100%)!important;
  border:1px solid {LINE}!important;
  box-shadow:0 12px 32px rgba(0,0,0,.18)!important;
}}
.av-kpi,.av-panel {{
  box-shadow:0 8px 26px rgba(0,0,0,{'0.22' if DARK else '0.07'})!important;
}}

/* Premium multiselect styling: remove default red chips and dark input slivers */
[data-testid="stSidebar"] [data-baseweb="select"] > div {{
  background:{'#161B24' if DARK else '#FFFFFF'}!important;
  border:1px solid {('#3A4150' if DARK else '#C7D3DE')}!important;
  border-radius:11px!important;
  min-height:46px!important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.035)!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="tag"] {{
  background:{'#D4AF6A' if DARK else '#F3E7C8'}!important;
  border:1px solid {('#D4AF6A' if DARK else '#D9C28A')}!important;
  border-radius:8px!important;
  margin:3px 4px 3px 0!important;
  box-shadow:none!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="tag"] *,
[data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="tag"] span {{
  color:{'#17212B' if DARK else '#5A430F'}!important;
  -webkit-text-fill-color:{'#17212B' if DARK else '#5A430F'}!important;
  font-weight:650!important;
  opacity:1!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="tag"] svg {{
  color:{'#4A3A12' if DARK else '#6B5116'}!important;
  fill:{'#4A3A12' if DARK else '#6B5116'}!important;
  stroke:{'#4A3A12' if DARK else '#6B5116'}!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] input {{
  background:transparent!important;
  color:{'#F8FAFC' if DARK else '#14110C'}!important;
  -webkit-text-fill-color:{'#F8FAFC' if DARK else '#14110C'}!important;
  box-shadow:none!important;
  min-width:24px!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"] {{
  background:transparent!important;
  color:{'#F8FAFC' if DARK else '#14110C'}!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] svg {{
  color:{'#D8D2C2' if DARK else '#5C5648'}!important;
  fill:{'#D8D2C2' if DARK else '#5C5648'}!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] [aria-label*="Clear"],
[data-testid="stSidebar"] [data-baseweb="select"] [aria-label*="clear"] {{
  color:{'#D8D2C2' if DARK else '#5C5648'}!important;
}}
[data-baseweb="popover"] [role="listbox"],
[data-baseweb="popover"] [role="option"] {{
  background:{'#161B24' if DARK else '#FFFFFF'}!important;
  color:{'#F8FAFC' if DARK else '#14110C'}!important;
}}
[data-baseweb="popover"] [role="option"]:hover {{
  background:{'#252B38' if DARK else '#F6EFDD'}!important;
}}
[data-baseweb="popover"] [role="option"] * {{
  color:{'#F8FAFC' if DARK else '#14110C'}!important;
}}

/* Final unified multiselect surface: prevent white outer + dark inner blocks */
[data-testid="stSidebar"] [data-baseweb="select"] {{
  background:transparent!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] > div {{
  background:{'#161B24' if DARK else '#FFFFFF'}!important;
  border:1px solid {('#4A5160' if DARK else '#C7D3DE')}!important;
  border-radius:11px!important;
  min-height:46px!important;
  box-shadow:none!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] > div > div,
[data-testid="stSidebar"] [data-baseweb="select"] > div > div > div,
[data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"],
[data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="input"] {{
  background:transparent!important;
  border-color:transparent!important;
  box-shadow:none!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] input {{
  background:transparent!important;
  color:{'#F8FAFC' if DARK else '#14110C'}!important;
  -webkit-text-fill-color:{'#F8FAFC' if DARK else '#14110C'}!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="tag"] {{
  background:{'#D4AF6A' if DARK else '#F3E7C8'}!important;
  border:1px solid {('#D4AF6A' if DARK else '#D9C28A')}!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="tag"] *,
[data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="tag"] span {{
  color:{'#17212B' if DARK else '#5A430F'}!important;
  -webkit-text-fill-color:{'#17212B' if DARK else '#5A430F'}!important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] svg {{
  color:{'#D8D2C2' if DARK else '#5C5648'}!important;
  fill:{'#D8D2C2' if DARK else '#5C5648'}!important;
}}

/* HARD OVERRIDE: no dark/black inner rectangles inside sidebar filters */
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] {{
  background:transparent!important;
}}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] > div {{
  background-color:{'#161B24' if DARK else '#FFFFFF'}!important;
  background-image:none!important;
  border:1px solid {('#4A5160' if DARK else '#C7D3DE')}!important;
  border-radius:11px!important;
  box-shadow:none!important;
}}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] > div * {{
  background-color:transparent!important;
  background-image:none!important;
  box-shadow:none!important;
}}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] input,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] [role="combobox"],
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="input"] {{
  background:transparent!important;
  color:{'#F8FAFC' if DARK else '#14110C'}!important;
  -webkit-text-fill-color:{'#F8FAFC' if DARK else '#14110C'}!important;
  border:0!important;
  outline:0!important;
}}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"],
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] * {{
  background:{'#D4AF6A' if DARK else '#F3E7C8'}!important;
  color:{'#17212B' if DARK else '#5A430F'}!important;
  -webkit-text-fill-color:{'#17212B' if DARK else '#5A430F'}!important;
  border-radius:8px!important;
}}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] svg {{
  background:transparent!important;
  color:{'#D8D2C2' if DARK else '#5C5648'}!important;
  fill:{'#D8D2C2' if DARK else '#5C5648'}!important;
}}

/* ===== PREMIUM LAYER: champagne-gold on obsidian ===== */
.stApp{{background:radial-gradient(1200px 600px at 85% -10%,{ACCENT_SOFT},transparent 60%),radial-gradient(900px 500px at -10% 110%,{ACCENT_SOFT},transparent 55%),var(--av-bg)!important}}
::-webkit-scrollbar{{width:10px;height:10px}}::-webkit-scrollbar-track{{background:transparent}}
::-webkit-scrollbar-thumb{{background:{LINE};border-radius:8px}}::-webkit-scrollbar-thumb:hover{{background:{ACCENT}}}
.av-mark{{background:linear-gradient(135deg,#F1D9A0 0%,{ACCENT} 55%,#A8823A 100%)!important;color:#14100A!important;box-shadow:0 6px 18px rgba(212,175,106,.28)}}
.av-brand-name{{letter-spacing:3px!important}}
.av-kicker,.av-hero-tag{{letter-spacing:3px!important}}
.av-title{{background:linear-gradient(90deg,{TEXT} 30%,{ACCENT} 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}}
.av-hero{{position:relative;overflow:hidden;border-radius:20px!important}}
.av-hero::before{{content:"";position:absolute;inset:0 0 auto 0;height:2px;background:linear-gradient(90deg,transparent,{ACCENT},transparent)}}
.av-hero::after{{content:"";position:absolute;right:-80px;top:-80px;width:260px;height:260px;border-radius:50%;background:radial-gradient(circle,{ACCENT_SOFT},transparent 70%)}}
.av-section{{position:relative;padding-left:14px}}
.av-section::before{{content:"";position:absolute;left:0;top:.18em;bottom:.18em;width:3px;border-radius:3px;background:linear-gradient(180deg,{ACCENT},transparent)}}
.av-kpi,.av-panel{{transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease;border-radius:16px!important}}
.av-kpi{{position:relative;overflow:hidden}}
.av-kpi::before{{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:linear-gradient(180deg,{ACCENT},transparent)}}
.av-kpi:hover,.av-panel:hover{{transform:translateY(-2px);border-color:{ACCENT}!important;box-shadow:0 14px 36px rgba(0,0,0,.30),0 0 0 1px rgba(212,175,106,.18)!important}}
.av-kpi-value{{letter-spacing:.3px}}
.stButton button,.stDownloadButton button,[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button{{background:linear-gradient(135deg,#F1D9A0 0%,{ACCENT} 60%,#B08D45 100%)!important;border:0!important;letter-spacing:.4px;transition:filter .2s ease,transform .2s ease,box-shadow .2s ease}}
.stButton button:hover,.stDownloadButton button:hover,[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button:hover{{filter:brightness(1.06)!important;transform:translateY(-1px);box-shadow:0 8px 22px rgba(212,175,106,.30)!important}}
[data-testid="stSidebar"]{{background:linear-gradient(180deg,{'#0C0F15' if DARK else '#EFEAE0'},{'#090B10' if DARK else '#E9E3D6'})!important}}
[data-testid="stSidebar"] [data-baseweb="select"] > div:focus-within,[data-testid="stSidebar"] input:focus{{border-color:{ACCENT}!important;box-shadow:0 0 0 1px {ACCENT}!important}}
div[data-testid="stDataFrame"]{{box-shadow:0 8px 26px rgba(0,0,0,.18)}}
[data-testid="stTabs"] [data-baseweb="tab"]{{color:{MUTED}!important;font-weight:600}}
[data-testid="stTabs"] [aria-selected="true"]{{color:{ACCENT}!important}}
[data-testid="stTabs"] [data-baseweb="tab-highlight"]{{background-color:{ACCENT}!important}}
a{{color:{ACCENT}!important}}
</style>
""", unsafe_allow_html=True)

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
    return f"₹{value/100000:,.2f} L"

def section(title, note=""):
    st.markdown(f'<div class="av-section">{title}</div><div class="av-section-note">{note}</div>', unsafe_allow_html=True)

def chart_layout(fig, height=350, showlegend=None):
    fig.update_layout(
        template=PLOT, height=height, autosize=True,
        paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font=dict(family="DM Sans", size=12, color=TEXT),
        margin=dict(l=12,r=12,t=18,b=12),
        hoverlabel=dict(bgcolor=SURFACE2,font_color=TEXT,bordercolor=LINE),
        xaxis=dict(tickfont=dict(color=MUTED),title_font=dict(color=TEXT),gridcolor=GRID,zerolinecolor=GRID),
        yaxis=dict(tickfont=dict(color=MUTED),title_font=dict(color=TEXT),gridcolor=GRID,zerolinecolor=GRID),
        legend=dict(font=dict(color=TEXT),bgcolor="rgba(0,0,0,0)"),
    )
    if showlegend is not None:
        fig.update_layout(showlegend=showlegend)
    return fig

def show_table(data, height=390):
    """Use Streamlit's native, virtualized grid for faster large-table rendering."""
    st.dataframe(data, use_container_width=True, hide_index=True, height=height)

# Sidebar: data source and filters only. All report sections are on one scrollable page.
default_df, default_source = load_data()
with st.sidebar:
    st.markdown('<div class="av-brand"><div class="av-mark">◈</div><div><div class="av-brand-name">AUTOVISTA</div><div class="av-brand-sub">MOBILITY INTELLIGENCE</div></div></div>', unsafe_allow_html=True)
    st.markdown('<div class="av-kicker" style="color:#B4AFA0;margin-bottom:9px">DATA SOURCE</div>', unsafe_allow_html=True)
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
    st.markdown('<div class="av-kicker">AUTOMOTIVE MARKET INTELLIGENCE</div><div class="av-title">AutoVista</div><p class="av-subtitle">Import a vehicle sales CSV to explore revenue, demand and product mix.</p>', unsafe_allow_html=True)
    st.info("Add data/automotive_sales.csv to the repository or upload a CSV in the sidebar.")
    st.stop()

raw.columns = [str(c).strip() for c in raw.columns]
required = {"order_date","order_id","city","category","product","quantity","unit_price","discount_rate","brand","model_year","fuel_type","transmission","engine_cc","horsepower","mileage_kmpl","exterior_color","seating_capacity","variant","segment"}
missing = required - set(raw.columns)
if missing:
    st.error("Dataset is missing required columns: " + ", ".join(sorted(missing)))
    st.stop()

@st.cache_data(show_spinner=False)
def prepare_dataset(raw_frame):
    data = raw_frame.copy()
    data.columns = [str(c).strip() for c in data.columns]
    data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce")
    for col in ["quantity","unit_price","discount_rate","model_year","engine_cc","horsepower","mileage_kmpl","seating_capacity"]:
        data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0)
    data["gross_sales"] = data["quantity"] * data["unit_price"]
    data["net_sales"] = data["gross_sales"] * (1 - data["discount_rate"].clip(0,1))
    data["month"] = data["order_date"].dt.to_period("M").astype(str)
    return data

df = prepare_dataset(raw)
with st.sidebar:
    st.markdown('<div class="av-kicker" style="color:#B4AFA0;margin:20px 0 9px">REPORT FILTERS</div>', unsafe_allow_html=True)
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
    if not dates.empty:
        date_default = (dates.min().date(), dates.max().date())
    else:
        date_default = None
    with st.form("autovista_filters"):
        st.caption("Apply multiple dimensions together to reduce unnecessary reruns.")
        date_range = st.date_input("Sales period", value=date_default, min_value=dates.min().date() if not dates.empty else None, max_value=dates.max().date() if not dates.empty else None, format="DD/MM/YYYY")
        fbrands = st.multiselect("Manufacturer", brands, default=brands)
        fbodies = st.multiselect("Body style", bodies, default=bodies)
        fcities = st.multiselect("City", cities, default=cities)
        ffuels = st.multiselect("Powertrain / fuel", fuels, default=fuels)
        ftransmissions = st.multiselect("Transmission", transmissions, default=transmissions)
        fsegments = st.multiselect("Customer segment", segments, default=segments)
        fvariants = st.multiselect("Variant", variants, default=variants)
        fcolors = st.multiselect("Exterior colour", colors, default=colors)
        fyears = st.multiselect("Model year", years, default=years)
        price_min, price_max = float(df.unit_price.min()), float(df.unit_price.max())
        price_range = st.slider("Listed price (₹)", min_value=price_min, max_value=price_max, value=(price_min, price_max), step=max(1.0, (price_max-price_min)/100)) if price_min < price_max else (price_min, price_max)
        engine_min, engine_max = float(df.engine_cc.min()), float(df.engine_cc.max())
        engine_range = st.slider("Engine displacement (cc)", min_value=engine_min, max_value=engine_max, value=(engine_min, engine_max), step=max(1.0, (engine_max-engine_min)/100)) if engine_min < engine_max else (engine_min, engine_max)
        mileage_min, mileage_max = float(df.mileage_kmpl.min()), float(df.mileage_kmpl.max())
        mileage_range = st.slider("Mileage (km/l)", min_value=mileage_min, max_value=mileage_max, value=(mileage_min, mileage_max), step=max(.1, (mileage_max-mileage_min)/100)) if mileage_min < mileage_max else (mileage_min, mileage_max)
        hp_min, hp_max = float(df.horsepower.min()), float(df.horsepower.max())
        horsepower_range = st.slider("Power (HP)", min_value=hp_min, max_value=hp_max, value=(hp_min, hp_max), step=max(1.0, (hp_max-hp_min)/100)) if hp_min < hp_max else (hp_min, hp_max)
        qty_min, qty_max = float(df.quantity.min()), float(df.quantity.max())
        quantity_range = st.slider("Units per transaction", min_value=qty_min, max_value=qty_max, value=(qty_min, qty_max), step=1.0) if qty_min < qty_max else (qty_min, qty_max)
        discount_min, discount_max = float(df.discount_rate.min()), float(df.discount_rate.max())
        discount_range = st.slider("Discount (%)", min_value=discount_min*100, max_value=discount_max*100, value=(discount_min*100, discount_max*100), step=1.0) if discount_min < discount_max else (discount_min*100, discount_max*100)
        seats = sorted(df.seating_capacity.dropna().astype(int).unique().tolist())
        fseats = st.multiselect("Seating capacity", seats, default=seats)
        query = st.text_input("Search order / model / brand / city", placeholder="e.g. CAR00012, Nexon, Honda, Jaipur")
        apply_filters = st.form_submit_button("Apply all filters", use_container_width=True)
    
    
    st.markdown(f'<div style="font-size:.7rem;color:#B4AFA0;margin-top:12px">{len(df):,} source records · {source}</div>', unsafe_allow_html=True)

# Apply only dimensions that the user has narrowed. Empty selections mean "all",
# so a first load or a cleared multiselect can never blank the report.
filtered = df.copy()

if isinstance(date_range, (tuple, list)) and len(date_range) == 2 and all(date_range):
    if date_range[0] > dates.min().date() or date_range[1] < dates.max().date():
        filtered = filtered[filtered.order_date.dt.date.between(date_range[0], date_range[1])]

def apply_multi_filter(frame, column, selected, all_values):
    if selected and len(selected) < len(all_values):
        return frame[frame[column].isin(selected)]
    return frame

filtered = apply_multi_filter(filtered, "brand", fbrands, brands)
filtered = apply_multi_filter(filtered, "category", fbodies, bodies)
filtered = apply_multi_filter(filtered, "city", fcities, cities)
filtered = apply_multi_filter(filtered, "fuel_type", ffuels, fuels)
filtered = apply_multi_filter(filtered, "transmission", ftransmissions, transmissions)
filtered = apply_multi_filter(filtered, "segment", fsegments, segments)
filtered = apply_multi_filter(filtered, "variant", fvariants, variants)
filtered = apply_multi_filter(filtered, "exterior_color", fcolors, colors)
filtered = apply_multi_filter(filtered, "model_year", fyears, years)
filtered = apply_multi_filter(filtered, "seating_capacity", fseats, seats)

if price_range[0] > price_min or price_range[1] < price_max:
    filtered = filtered[filtered.unit_price.between(price_range[0], price_range[1])]
if engine_range[0] > engine_min or engine_range[1] < engine_max:
    filtered = filtered[filtered.engine_cc.between(engine_range[0], engine_range[1])]
if mileage_range[0] > mileage_min or mileage_range[1] < mileage_max:
    filtered = filtered[filtered.mileage_kmpl.between(mileage_range[0], mileage_range[1])]
if horsepower_range[0] > hp_min or horsepower_range[1] < hp_max:
    filtered = filtered[filtered.horsepower.between(horsepower_range[0], horsepower_range[1])]
if quantity_range[0] > qty_min or quantity_range[1] < qty_max:
    filtered = filtered[filtered.quantity.between(quantity_range[0], quantity_range[1])]
if discount_range[0] > discount_min * 100 or discount_range[1] < discount_max * 100:
    filtered = filtered[filtered.discount_rate.between(discount_range[0] / 100, discount_range[1] / 100)]

if query.strip():
    term = query.strip().lower()
    searchable = filtered[["order_id", "product", "brand", "city", "variant"]].astype(str).apply(
        lambda col: col.str.lower().str.contains(term, na=False)
    )
    filtered = filtered[searchable.any(axis=1)]

# Keep the complete report visible even when a combination returns zero rows.
no_results = filtered.empty
if no_results:
    st.warning("No records match these filters. Showing the full dataset until you broaden or reset the filters.")
    filtered = df.copy()

# Persistent page identity and one continuous, scrollable report.
st.markdown('<div class="av-kicker">AUTOMOTIVE MARKET INTELLIGENCE</div><div class="av-title">AutoVista</div><div class="av-subtitle">Mobility Intelligence · Vehicle sales, manufacturer performance and product analytics</div>', unsafe_allow_html=True)

# Single-page executive report: Overview, insights and data are vertically scrollable.
st.markdown('<div class="av-kicker">INDIA AUTOMOTIVE MARKET · EXECUTIVE REPORT</div><div class="av-title">Mobility, in focus.</div><div class="av-subtitle">A connected view of vehicle revenue, manufacturer performance, product intelligence and transaction-level data.</div>', unsafe_allow_html=True)
st.markdown(f'<div class="av-hero"><div class="av-hero-tag">AUTOVISTA / MARKET BRIEF</div><div class="av-hero-title">Understand what is driving the road ahead.</div><p class="av-hero-copy">Explore sales performance, compare manufacturers and uncover vehicle preferences from {len(filtered):,} filtered records. Use the controls in the sidebar to refine the entire report.</p></div>', unsafe_allow_html=True)

section("Executive performance", "Core commercial indicators for the selected market and date range")
kpis = [
    ("NET REVENUE", money(filtered.net_sales.sum()), "After applied discounts"),
    ("VEHICLES SOLD", f"{filtered.quantity.sum():,.0f}", "Units recorded"),
    ("UNIQUE ORDERS", f"{filtered.order_id.nunique():,}", "Distinct transactions"),
    ("AVERAGE LIST PRICE", money(filtered.unit_price.mean()), "Average listed vehicle price"),
]
cols = st.columns(4)
for col, (label, value, note) in zip(cols, kpis):
    col.markdown(f'<div class="av-kpi"><div class="av-kpi-label">{label}</div><div class="av-kpi-value">{value}</div><div class="av-kpi-note">{note}</div></div>', unsafe_allow_html=True)

section("Sales performance", "Revenue trends and the shape of the vehicle market")
left, right = st.columns([1.45,1])
with left:
    st.markdown('<div class="av-panel"><div class="av-panel-title">Revenue trajectory</div><div class="av-panel-note">Monthly net revenue · INR</div>', unsafe_allow_html=True)
    monthly = filtered.dropna(subset=["order_date"]).groupby("month",as_index=False).net_sales.sum()
    fig = px.area(monthly,x="month",y="net_sales",template=PLOT,labels={"month":"Month","net_sales":"Net revenue"},color_discrete_sequence=[ACCENT])
    fig.update_traces(line_color=ACCENT,fillcolor="rgba(212,175,106,.16)" if DARK else "rgba(138,106,34,.12)",hovertemplate="%{x}<br>₹%{y:,.0f}<extra></extra>")
    chart_layout(fig,360)
    st.plotly_chart(fig,use_container_width=True)
    st.markdown('</div>',unsafe_allow_html=True)
with right:
    st.markdown('<div class="av-panel"><div class="av-panel-title">Vehicle mix</div><div class="av-panel-note">Units by body style</div>', unsafe_allow_html=True)
    body = filtered.groupby("category",as_index=False).quantity.sum()
    fig = px.pie(body,names="category",values="quantity",hole=.66,template=PLOT,color_discrete_sequence=PALETTE)
    fig.update_traces(
        textposition="inside", textinfo="percent",
        textfont=dict(color="#17212B" if not DARK else "#14100A", size=12),
        marker=dict(line=dict(color=SURFACE, width=3)),
        hovertemplate="<b>%{label}</b><br>%{value:,.0f} vehicles<br>%{percent}<extra></extra>",
    )
    fig.update_layout(
        annotations=[dict(text=f"<b>{filtered.quantity.sum():,.0f}</b><br><span style='font-size:11px'>UNITS</span>",
                           x=0.5,y=0.5,showarrow=False,font=dict(color=TEXT,size=19))],
        legend=dict(orientation="h",y=-0.08,x=0.5,xanchor="center",font=dict(color=TEXT,size=11)),
    )
    chart_layout(fig,360)
    st.plotly_chart(fig,use_container_width=True)
    st.markdown('</div>',unsafe_allow_html=True)

left,right = st.columns(2)
with left:
    st.markdown('<div class="av-panel"><div class="av-panel-title">Manufacturer leaderboard</div><div class="av-panel-note">Top 10 manufacturers by net revenue</div>',unsafe_allow_html=True)
    brand = filtered.groupby("brand",as_index=False).net_sales.sum().nlargest(10,"net_sales").sort_values("net_sales")
    fig = px.bar(brand,x="net_sales",y="brand",orientation="h",template=PLOT,labels={"net_sales":"Net revenue (₹)","brand":""},color_discrete_sequence=[ACCENT])
    chart_layout(fig,370)
    st.plotly_chart(fig,use_container_width=True)
    st.markdown('</div>',unsafe_allow_html=True)
with right:
    st.markdown('<div class="av-panel"><div class="av-panel-title">Powertrain preference</div><div class="av-panel-note">Vehicle units by fuel type</div>',unsafe_allow_html=True)
    fuel = filtered.groupby("fuel_type",as_index=False).quantity.sum()
    fig = px.bar(fuel,x="fuel_type",y="quantity",template=PLOT,labels={"fuel_type":"Powertrain","quantity":"Units"},color="fuel_type",color_discrete_sequence=PALETTE)
    chart_layout(fig,370,showlegend=False)
    st.plotly_chart(fig,use_container_width=True)
    st.markdown('</div>',unsafe_allow_html=True)

section("Vehicle intelligence", "Compare price positioning, engineering specifications and popular models")
left,right = st.columns(2)
with left:
    st.markdown('<div class="av-panel"><div class="av-panel-title">Average price by body style</div><div class="av-panel-note">Listed price comparison · INR</div>',unsafe_allow_html=True)
    spec = filtered.groupby("category",as_index=False).unit_price.mean().sort_values("unit_price",ascending=False)
    fig = px.bar(spec,x="category",y="unit_price",template=PLOT,color="category",labels={"unit_price":"Average price (₹)","category":"Body style"},color_discrete_sequence=PALETTE)
    chart_layout(fig,350,showlegend=False)
    st.plotly_chart(fig,use_container_width=True)
    st.markdown('</div>',unsafe_allow_html=True)
with right:
    st.markdown('<div class="av-panel"><div class="av-panel-title">Engine size vs efficiency</div><div class="av-panel-note">Engine displacement and mileage by powertrain</div>',unsafe_allow_html=True)
    fig = px.scatter(filtered,x="engine_cc",y="mileage_kmpl",color="fuel_type",size="horsepower",hover_name="product",template=PLOT,labels={"engine_cc":"Engine (cc)","mileage_kmpl":"Mileage (km/l)","fuel_type":"Powertrain"},color_discrete_sequence=PALETTE)
    chart_layout(fig,350)
    st.plotly_chart(fig,use_container_width=True)
    st.markdown('</div>',unsafe_allow_html=True)

section("Manufacturer & model performance", "Top 15 model combinations by vehicle volume")
model_summary = filtered.groupby(["brand","product","segment"],as_index=False).agg(units=("quantity","sum"),net_revenue=("net_sales","sum"),average_price=("unit_price","mean")).sort_values("units",ascending=False).head(15)
show_table(model_summary, height=390)

section("Vehicle specification catalogue", "Distinct model and variant combinations in the selected dataset")
spec_cols = ["brand","product","segment","category","model_year","variant","fuel_type","transmission","engine_cc","horsepower","mileage_kmpl","exterior_color","seating_capacity","unit_price"]
show_table(filtered[spec_cols].drop_duplicates().sort_values(["brand","product"]), height=430)

section("Transaction data explorer", f"{len(filtered):,} filtered transactions · inspect and export the underlying data")
transaction_cols = ["order_date","order_id","brand","product","category","segment","model_year","variant","fuel_type","transmission","engine_cc","horsepower","mileage_kmpl","exterior_color","seating_capacity","city","quantity","unit_price","discount_rate","net_sales"]
show_table(filtered[transaction_cols], height=470)
d1,d2 = st.columns(2)
d1.download_button("Download filtered transactions",filtered.to_csv(index=False).encode("utf-8"),"autovista_filtered.csv","text/csv",use_container_width=True)
d2.download_button("Download complete dataset",df.to_csv(index=False).encode("utf-8"),"autovista_full_dataset.csv","text/csv",use_container_width=True)

st.markdown(f'<div style="border-top:1px solid {LINE};margin-top:34px;padding-top:16px;color:{MUTED};font-size:.7rem">AUTOVISTA · MOBILITY INTELLIGENCE &nbsp; / &nbsp; PYTHON · PANDAS · PLOTLY · STREAMLIT<br>Portfolio demonstration uses synthetic sales data. Vehicle specifications are illustrative, not official manufacturer claims.</div>',unsafe_allow_html=True)
