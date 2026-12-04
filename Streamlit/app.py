"""
Uber Rides Analytics — Streamlit version of the Tableau workbook (Final_Uber_1.twbx)
Run:  streamlit run app.py
"""
import base64
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Uber Rides Analytics",
    page_icon="🚖",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "uber_rides.csv.gz"
ASSETS = ROOT / "assets"

# ───────────────────────────── Theme ─────────────────────────────
BG = "#06122b"
CARD = "#0b1f44"
TEXT = "#eaf1ff"
MUTED = "#8fa6c8"
GRID = "rgba(143,166,200,0.12)"
BLUE = "#3d8bfd"
SKY = "#75a1c7"
ORANGE = "#f28e2b"
CREAM = "#f5de98"
RED = "#e15759"
TEAL = "#76b7b2"

STATUS_ORDER = ["Completed", "Cancelled by Driver", "Cancelled by Customer", "No Driver Found", "Incomplete"]
STATUS_COLORS = {
    "Completed": BLUE,
    "Cancelled by Driver": ORANGE,
    "Cancelled by Customer": CREAM,
    "No Driver Found": RED,
    "Incomplete": TEAL,
}
VEHICLE_COLORS = [BLUE, ORANGE, SKY, CREAM, TEAL, "#a07cf0", RED]
SEQ_SCALE = [[0, "#0d2a5c"], [0.35, "#1f5fbf"], [0.65, "#5aa9ff"], [0.85, "#f5c062"], [1, ORANGE]]

WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
WD_SHORT = [d[:3] for d in WEEKDAYS]
HOUR_RANGES = ["12 AM - 3 AM", "4 AM - 7 AM", "8 AM - 11 AM", "12 PM - 3 PM", "4 PM - 7 PM", "8 PM - 11 PM"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
VALUE_RANGES = ["Low (≤234)", "Medium (235-414)", "High (415-689)", "Very High (>689)"]
DIST_RANGES = [f"{i}-{i + 5} km" for i in range(0, 50, 5)]
CUST_REASON_SHORT = {
    "Wrong Address": "Wrong address",
    "Change of plans": "Change of plans",
    "Driver is not moving towards pickup location": "Driver not moving",
    "Driver asked to cancel": "Driver asked",
    "AC is not working": "AC not working",
}
PLOT_CONFIG = {"displayModeBar": False, "responsive": True}


def hour_label(h: int) -> str:
    return f"{12 if h % 12 == 0 else h % 12} {'AM' if h < 12 else 'PM'}"


# ───────────────────────────── Data ─────────────────────────────
@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA, parse_dates=["ride_date"], low_memory=False)
    df["payment_method"] = df["payment_method"].fillna("Not Applicable").replace("null", "Not Applicable")
    df["weekday"] = pd.Categorical(df["ride_date"].dt.day_name(), WEEKDAYS, ordered=True)
    df["month"] = pd.Categorical(df["ride_date"].dt.strftime("%b"), MONTHS, ordered=True)
    df["day"] = df["ride_date"].dt.day
    df["hour_range"] = pd.Categorical(
        pd.cut(df["ride_hour"], [-1, 3, 7, 11, 15, 19, 23], labels=HOUR_RANGES).astype(str),
        HOUR_RANGES, ordered=True,
    )
    df["rush"] = np.where(df["ride_hour"].between(8, 11) | df["ride_hour"].between(16, 19), "Rush Hour", "Non-Rush Hour")
    df["completed"] = (df["booking_status"] == "Completed").astype(int)
    df["failed"] = 1 - df["completed"]
    df["cancelled"] = df["booking_status"].isin(["Cancelled by Customer", "Cancelled by Driver"]).astype(int)
    df["value_range"] = pd.cut(df["booking_value"], [-np.inf, 234, 414, 689, np.inf], labels=VALUE_RANGES)
    df["dist_range"] = pd.cut(df["ride_distance"], list(range(0, 50, 5)) + [np.inf], right=False, labels=DIST_RANGES)
    df["vtat_band"] = pd.cut(df["avg_vtat"], [-np.inf, 5, 8, 12], labels=["0-5 min", "5-8 min", "8-12 min"])
    df["cust_reason"] = df["customer_cancel_reason"].map(CUST_REASON_SHORT)
    return df


# ───────────────────────────── Styling ─────────────────────────────
def inject_css():
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
    overflow: hidden !important; height: 100vh !important;
}}
.stApp {{
    background: radial-gradient(1200px 600px at 85% -10%, rgba(61,139,253,.22), transparent 60%),
                radial-gradient(900px 500px at -10% 110%, rgba(242,142,43,.10), transparent 60%), {BG};
    font-family: 'Inter', sans-serif; color: {TEXT};
}}
header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], footer, [data-testid="stSidebarCollapsedControl"] {{ display: none !important; }}
.block-container {{ padding: 10px 18px 0 18px !important; max-width: 100% !important; }}
[data-testid="stVerticalBlock"] {{ gap: 10px !important; }}
[data-testid="stHorizontalBlock"] {{ gap: 10px !important; flex-wrap: nowrap !important; }}
/* ---------- header ---------- */
.brand {{ display:flex; align-items:center; gap:12px; height:44px; }}
.brand .logo {{ width:38px; height:38px; border-radius:10px; display:grid; place-items:center;
    background: linear-gradient(135deg, {BLUE}, #1b4fa8); font-weight:800; color:white; font-size:15px;
    box-shadow: 0 4px 18px rgba(61,139,253,.45); }}
.brand .t1 {{ font-size:17px; font-weight:800; letter-spacing:.2px; color:{TEXT}; line-height:1.05; }}
.brand .t2 {{ font-size:11px; color:{MUTED}; letter-spacing:.4px; }}
.brand .t1 span {{ color:{ORANGE}; }}
[data-testid="stButtonGroup"] {{ justify-content:center; }}
[data-testid="stButtonGroup"] button {{
    background: rgba(11,31,68,.75) !important; border: 1px solid rgba(117,161,199,.22) !important;
    color: {MUTED} !important; font-weight:600 !important; font-size:13px !important; padding: 6px 16px !important;
}}
[data-testid="stButtonGroup"] button[kind="segmented_controlActive"], [data-testid="stButtonGroup"] button[aria-checked="true"] {{
    background: linear-gradient(135deg, {BLUE}, #1d5bd6) !important; color: white !important;
    border-color: transparent !important; box-shadow: 0 4px 14px rgba(61,139,253,.35);
}}
[data-testid="stPopover"] > div > button, [data-testid="stPopoverButton"] {{
    background: rgba(242,142,43,.12) !important; border: 1px solid rgba(242,142,43,.55) !important;
    color: {CREAM} !important; font-weight:600 !important; height:40px;
}}
/* ---------- KPI cards ---------- */
.kpis {{ display:flex; gap:10px; height:86px; }}
.kpi {{ flex:1; position:relative; overflow:hidden; border-radius:14px; padding:8px 16px;
    background: linear-gradient(160deg, rgba(20,48,99,.95), rgba(9,25,57,.95));
    border:1px solid rgba(117,161,199,.18); box-shadow: 0 6px 22px rgba(0,0,0,.25);
    display:flex; flex-direction:column; justify-content:center; }}
.kpi::before {{ content:""; position:absolute; left:0; top:0; bottom:0; width:4px; background: var(--c); }}
.kpi::after {{ content:""; position:absolute; right:-30px; top:-30px; width:90px; height:90px; border-radius:50%;
    background: var(--c); opacity:.08; }}
.kpi .lbl {{ font-size:11px; color:{MUTED}; text-transform:uppercase; letter-spacing:.9px; font-weight:600; white-space:nowrap; }}
.kpi .val {{ font-size:25px; font-weight:800; color:{TEXT}; line-height:1.3; margin:1px 0; white-space:nowrap;
    overflow:hidden; text-overflow:ellipsis; }}
.kpi .sub {{ font-size:11px; color:{MUTED}; white-space:nowrap; }}
.kpi .sub b {{ color: var(--c); font-weight:700; }}
/* ---------- chart cards ---------- */
[data-testid="stPlotlyChart"] {{
    background: linear-gradient(165deg, rgba(16,40,86,.92), rgba(8,22,52,.92));
    border:1px solid rgba(117,161,199,.16); border-radius:14px; padding:4px 6px;
    height: var(--chart-h) !important; box-sizing: border-box !important; overflow: hidden; box-shadow: 0 6px 22px rgba(0,0,0,.22);
}}
[data-testid="stPlotlyChart"] > div, [data-testid="stPlotlyChart"] .js-plotly-plot,
[data-testid="stPlotlyChart"] .plot-container, [data-testid="stPlotlyChart"] .svg-container {{
    height: 100% !important; width: 100% !important;
}}
[data-testid="stElementContainer"]:has([data-testid="stPlotlyChart"]),
[data-testid="stFullScreenFrame"]:has([data-testid="stPlotlyChart"]) {{
    height: auto !important; min-height: 0 !important; flex: 0 0 auto !important; overflow: visible !important;
}}
:root {{ --chart-h: calc((100vh - 10px - 44px - 10px - 86px - 10px - 10px - 20px) / 2); }}
/* ---------- intro ---------- */
.intro {{ display:flex; flex-direction:column; align-items:center; gap:10px; }}
.intro img.hero {{ max-height: calc(100vh - 140px); max-width: 100%; border-radius:18px;
    box-shadow: 0 20px 60px rgba(0,0,0,.55), 0 0 0 1px rgba(117,161,199,.2); }}
.intro .bar {{ display:flex; align-items:center; gap:14px; color:{MUTED}; font-size:14px; }}
.intro .bar img {{ height:44px; background:white; border-radius:8px; padding:3px; }}
.intro .bar b {{ color:{TEXT}; }}
</style>
""",
        unsafe_allow_html=True,
    )


def fmt_num(v: float) -> str:
    if v >= 1e6:
        return f"{v / 1e6:.2f}M"
    if v >= 1e3:
        return f"{v / 1e3:.1f}K"
    return f"{v:,.0f}"


def kpi_row(items):
    """items: list of (label, value, sub_html, color)"""
    cards = "".join(
        f'<div class="kpi" style="--c:{c}"><div class="lbl">{l}</div><div class="val" title="{v}">{v}</div>'
        f'<div class="sub">{s}</div></div>'
        for l, v, s, c in items
    )
    st.html(f'<div class="kpis">{cards}</div>')


def style(fig: go.Figure, title: str, h: int, legend: bool = False) -> go.Figure:
    fig.update_layout(
        height=None, autosize=True,
        title=dict(text=f"<b>{title}</b>", x=0.015, y=0.975, yanchor="top", font=dict(size=13.5, color=TEXT)),
        margin=dict(l=10, r=12, t=40, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=11, color=MUTED),
        hoverlabel=dict(bgcolor="#0b1f44", bordercolor=ORANGE, font=dict(color="white", family="Inter")),
        showlegend=legend,
        legend=dict(font=dict(size=10, color=MUTED), bgcolor="rgba(0,0,0,0)"),
        bargap=0.32,
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, tickfont=dict(size=10.5), title=None)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, tickfont=dict(size=10.5), title=None)
    return fig


def show(fig):
    st.plotly_chart(fig, use_container_width=True, config=PLOT_CONFIG)


def donut(labels, values, colors, title, h, center_top, center_bottom, legend=True):
    fig = go.Figure(
        go.Pie(
            labels=labels, values=values, hole=0.64, sort=False, direction="clockwise",
            marker=dict(colors=colors, line=dict(color=CARD, width=2)),
            texttemplate=[("%{percent:.1%}" if v / max(sum(values), 1) >= 0.045 else "") for v in values],
            textfont=dict(size=10.5, color=["#06122b" if c in (CREAM, SKY, TEAL) else "white" for c in colors]),
            insidetextorientation="horizontal",
            hovertemplate="<b>%{label}</b><br>%{value:,} bookings<br>%{percent}<extra></extra>",
        )
    )
    style(fig, title, h, legend=legend)
    fig.update_layout(
        legend=dict(orientation="v", x=1.0, xanchor="left", y=0.5, yanchor="middle", font=dict(size=10.5)),
        margin=dict(l=10, r=10, t=40, b=10),
        annotations=[dict(text=f"<b style='font-size:19px;color:{TEXT}'>{center_top}</b><br>"
                               f"<span style='font-size:10.5px'>{center_bottom}</span>",
                          x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False, font=dict(color=MUTED))],
    )
    return fig


# ───────────────────────────── Pages ─────────────────────────────
def img_b64(p: Path) -> str:
    return base64.b64encode(p.read_bytes()).decode()


@st.cache_data(show_spinner=False)
def intro_assets():
    return img_b64(ASSETS / "intro.png"), img_b64(ASSETS / "logo.png")


def page_intro():
    hero, logo = intro_assets()
    st.html(
        f"""<div class="intro">
            <img class="hero" src="data:image/png;base64,{hero}"/>
            <div class="bar"><img src="data:image/png;base64,{logo}"/>
              <span>Digital Egypt Pioneers Initiative (DEPI) &nbsp;•&nbsp; Instructor: <b>Dr. Amal Mahmoud</b></span></div>
        </div>"""
    )


def page_overview(df, H):
    n = len(df)
    comp = df["completed"].sum()
    rev = df["booking_value"].sum()
    kpi_row([
        ("Total Bookings", fmt_num(n), "all booking records", BLUE),
        ("Completion Rate", f"{comp / n:.1%}", f"<b>{fmt_num(comp)}</b> completed rides", "#3ddc97"),
        ("Unsuccessful Rides", f"{1 - comp / n:.1%}", f"<b>{fmt_num(n - comp)}</b> not completed", RED),
        ("Total Revenue", f"₹{fmt_num(rev)}", "sum of booking value", ORANGE),
        ("Avg Booking Value", f"₹{df['booking_value'].mean():,.0f}", "per ride with a fare", CREAM),
    ])

    # Row 1 — status donut + trend
    c1, c2 = st.columns([1, 2.1])
    with c1:
        s = df["booking_status"].value_counts().reindex(STATUS_ORDER, fill_value=0)
        show(donut(s.index, s.values, [STATUS_COLORS[x] for x in s.index], "Booking Status Distribution",
                   H, fmt_num(n), "bookings"))
    with c2:
        fig = go.Figure()
        views = {
            "Hourly": ("ride_hour", list(range(24)), [hour_label(h) for h in range(24)]),
            "Daily": ("day", list(range(1, 32)), [str(d) for d in range(1, 32)]),
            "Weekday": ("weekday", WEEKDAYS, WD_SHORT),
            "Monthly": ("month", MONTHS, MONTHS),
        }
        for vi, (vname, (col, order, labels)) in enumerate(views.items()):
            g = df.groupby([col, "booking_status"], observed=False).size().unstack(fill_value=0).reindex(order, fill_value=0)
            for stt in STATUS_ORDER:
                y = g[stt] if stt in g else pd.Series(0, index=order)
                fig.add_trace(go.Scatter(
                    x=labels, y=y.values, name=stt, mode="lines+markers", visible=(vi == 0),
                    line=dict(color=STATUS_COLORS[stt], width=2.4, shape="spline", smoothing=0.6),
                    marker=dict(size=4), legendgroup=stt, showlegend=True,
                    hovertemplate=f"<b>{stt}</b><br>%{{x}}: %{{y:,}}<extra></extra>",
                ))
        k = len(STATUS_ORDER)
        buttons = [
            dict(label=v, method="update", args=[{"visible": [j // k == i for j in range(4 * k)]}])
            for i, v in enumerate(views)
        ]
        style(fig, "Booking Trends Over Time", H, legend=True)
        fig.update_layout(
            updatemenus=[dict(type="buttons", direction="right", buttons=buttons, x=1, xanchor="right", y=1.13,
                              yanchor="top", showactive=True, bgcolor=SKY, bordercolor="rgba(117,161,199,.5)",
                              font=dict(color="#06122b", size=10.5), pad=dict(r=2, t=0))],
            legend=dict(orientation="h", y=-0.13, x=0.5, xanchor="center", yanchor="top"),
            margin=dict(l=10, r=12, t=44, b=34), hovermode="x unified",
        )
        fig.update_yaxes(tickformat="~s")
        show(fig)

    # Row 2 — heatmap, payment, status by vehicle
    c1, c2, c3 = st.columns([1.25, 1, 1.25])
    with c1:
        g = df.groupby(["hour_range", "weekday"], observed=False).size().unstack(fill_value=0)
        fig = go.Figure(go.Heatmap(
            z=g.values, x=WD_SHORT, y=HOUR_RANGES, colorscale=SEQ_SCALE, xgap=3, ygap=3,
            texttemplate="%{z:,.0f}", textfont=dict(size=10, color="white"), showscale=False,
            hovertemplate="%{y} • %{x}<br><b>%{z:,} bookings</b><extra></extra>",
        ))
        style(fig, "Booking Demand by Hour & Weekday", H)
        fig.update_yaxes(autorange="reversed", showgrid=False)
        fig.update_xaxes(showgrid=False, side="bottom")
        show(fig)
    with c2:
        p = df.loc[df["payment_method"] != "Not Applicable", "payment_method"].value_counts()
        cols = [ORANGE if i == 0 else BLUE for i in range(len(p))]
        fig = go.Figure(go.Bar(
            x=p.index, y=p.values, marker=dict(color=cols, cornerradius=6),
            text=[f"{v / p.sum():.1%}" for v in p.values], textposition="outside", textfont=dict(color=TEXT, size=10.5),
            hovertemplate="<b>%{x}</b><br>%{y:,} bookings<extra></extra>", cliponaxis=False,
        ))
        style(fig, "Bookings by Payment Method", H)
        fig.update_yaxes(tickformat="~s", range=[0, p.max() * 1.18])
        show(fig)
    with c3:
        g = df.groupby(["vehicle_type", "booking_status"]).size().unstack(fill_value=0)
        g = g.loc[g.sum(axis=1).sort_values(ascending=False).index]
        share = g.div(g.sum(axis=1), axis=0)
        fig = go.Figure()
        for stt in STATUS_ORDER:
            fig.add_trace(go.Bar(
                x=g.index, y=g[stt], name=stt, marker=dict(color=STATUS_COLORS[stt]),
                customdata=share[stt], hovertemplate=f"<b>%{{x}}</b> • {stt}<br>%{{y:,}} (%{{customdata:.1%}})<extra></extra>",
            ))
        style(fig, "Booking Status by Vehicle Type", H)
        fig.update_layout(barmode="stack", bargap=0.28)
        fig.update_yaxes(tickformat="~s")
        show(fig)


def page_success(df, H):
    n = len(df)
    comp = df[df["completed"] == 1]
    kpi_row([
        ("Completed Bookings", fmt_num(len(comp)), f"out of <b>{fmt_num(n)}</b> bookings", BLUE),
        ("Completion Rate", f"{len(comp) / max(n, 1):.1%}", "completed ÷ total bookings", "#3ddc97"),
        ("Avg Booking Value", f"₹{comp['booking_value'].mean():,.0f}", "completed rides only", ORANGE),
        ("Avg Ride Distance", f"{comp['ride_distance'].mean():.1f} km", "completed rides only", CREAM),
    ])

    c1, c2 = st.columns([1, 1.25])
    with c1:
        g = df.groupby("vehicle_type").agg(b=("completed", "size"), r=("completed", "mean")).sort_values("b", ascending=False)
        fig = go.Figure(go.Treemap(
            labels=g.index, parents=[""] * len(g), values=g["b"], customdata=g["r"],
            marker=dict(colors=g["r"], colorscale=[[0, "#14397a"], [1, "#4ea3ff"]], line=dict(color=BG, width=3), pad=dict(t=2, l=2, r=2, b=2)),
            texttemplate="<b>%{label}</b><br>%{customdata:.1%}<br><span style='font-size:10px'>%{value:,} rides</span>",
            textfont=dict(color="white", size=13), tiling=dict(pad=3),
            hovertemplate="<b>%{label}</b><br>Success rate: %{customdata:.2%}<br>Bookings: %{value:,}<extra></extra>",
        ))
        style(fig, "Success Rate by Vehicle Type", H)
        fig.update_layout(margin=dict(l=8, r=8, t=40, b=8))
        show(fig)
    with c2:
        d = df[df["ride_distance"].notna()]
        g = d.groupby("dist_range", observed=False).agg(r=("completed", "mean"), b=("completed", "size")).dropna()
        fig = go.Figure(go.Scatter(
            x=g.index.astype(str), y=g["r"], mode="lines+markers+text", customdata=g["b"],
            line=dict(color=SKY, width=2, dash="dot"),
            marker=dict(size=np.interp(g["b"], (g["b"].min(), g["b"].max()), (12, 26)), color=g["r"],
                        colorscale=SEQ_SCALE, line=dict(color="white", width=1.5)),
            text=[f"{v:.1%}" for v in g["r"]], textposition="top center", textfont=dict(color=TEXT, size=10.5),
            hovertemplate="<b>%{x}</b><br>Success rate: %{y:.2%}<br>Rides: %{customdata:,}<extra></extra>", cliponaxis=False,
        ))
        style(fig, "Success Rate by Ride Distance <span style='font-size:10.5px;color:#8fa6c8'>(rides that started)</span>", H)
        pad = (g["r"].max() - g["r"].min()) * 0.6 + 0.004
        fig.update_yaxes(tickformat=".0%", range=[g["r"].min() - pad, min(g["r"].max() + pad, 1.07)], dtick=0.1 if pad > 0.05 else None)
        show(fig)

    c1, c2 = st.columns([1.25, 1])
    with c1:
        g = df.groupby(["hour_range", "weekday"], observed=False)["completed"].mean().unstack()
        fig = go.Figure(go.Heatmap(
            z=g.values, x=WD_SHORT, y=HOUR_RANGES, colorscale=SEQ_SCALE, xgap=3, ygap=3,
            texttemplate="%{z:.1%}", textfont=dict(size=10, color="white"),
            colorbar=dict(thickness=10, tickformat=".0%", outlinewidth=0, tickfont=dict(size=9.5, color=MUTED), len=0.9),
            hovertemplate="%{y} • %{x}<br><b>Success rate: %{z:.2%}</b><extra></extra>",
        ))
        style(fig, "Success Rate by Day & Hour", H)
        fig.update_yaxes(autorange="reversed", showgrid=False)
        fig.update_xaxes(showgrid=False)
        show(fig)
    with c2:
        g = df.groupby("value_range", observed=False)["completed"].agg(["mean", "size"])
        fig = go.Figure(go.Bar(
            x=g.index.astype(str), y=g["mean"], customdata=g["size"],
            marker=dict(color=[SKY, BLUE, ORANGE, CREAM], cornerradius=6),
            text=[f"{v:.1%}" for v in g["mean"]], textposition="outside", textfont=dict(color=TEXT, size=11),
            hovertemplate="<b>%{x}</b><br>Success rate: %{y:.2%}<br>Bookings: %{customdata:,}<extra></extra>", cliponaxis=False,
        ))
        style(fig, "Success Rate by Booking Value <span style='font-size:10.5px;color:#8fa6c8'>(rides with a fare, ₹)</span>", H)
        fig.update_yaxes(tickformat=".0%", range=[0, min(1.08, g["mean"].max() * 1.18)])
        show(fig)


def page_experience(df, H):
    n = len(df)
    kpi_row([
        ("No Driver Rate", f"{(df['booking_status'] == 'No Driver Found').mean():.1%}",
         f"<b>{fmt_num((df['booking_status'] == 'No Driver Found').sum())}</b> bookings", RED),
        ("Average VTAT", f"{df['avg_vtat'].mean():.1f} min", "vehicle time to arrive", BLUE),
        ("Unsuccessful Rate", f"{df['failed'].mean():.1%}", f"<b>{fmt_num(df['failed'].sum())}</b> not completed", ORANGE),
        ("Avg Ride Distance", f"{df['ride_distance'].mean():.1f} km", "rides with a trip", TEAL),
        ("Avg Booking Value", f"₹{df['booking_value'].mean():,.0f}", "per ride with a fare", CREAM),
    ])

    c1, c2 = st.columns([1.2, 1])
    with c1:
        g = df.groupby("vehicle_type")["ride_distance"].sum().sort_values(ascending=False)
        fig = go.Figure(go.Bar(
            x=g.index, y=g.values, marker=dict(color=[ORANGE] + [BLUE] * (len(g) - 1), cornerradius=6),
            text=[f"{fmt_num(v)} km" for v in g.values], textposition="outside", textfont=dict(color=TEXT, size=10.5),
            hovertemplate="<b>%{x}</b><br>%{y:,.0f} km<extra></extra>", cliponaxis=False,
        ))
        style(fig, "Total Ride Distance by Vehicle Type", H)
        fig.update_yaxes(tickformat="~s", range=[0, g.max() * 1.18])
        show(fig)
    with c2:
        g = df.groupby("booking_status")["avg_vtat"].mean().dropna().sort_values()
        fig = go.Figure(go.Bar(
            y=g.index, x=g.values, orientation="h",
            marker=dict(color=[STATUS_COLORS[s] for s in g.index], cornerradius=6),
            text=[f"{v:.1f} min" for v in g.values], textposition="outside", textfont=dict(color=TEXT, size=11),
            hovertemplate="<b>%{y}</b><br>Avg VTAT: %{x:.2f} min<extra></extra>", cliponaxis=False,
        ))
        style(fig, "Average VTAT by Booking Status", H)
        fig.update_xaxes(range=[0, g.max() * 1.22])
        show(fig)

    c1, c2 = st.columns([1, 1.2])
    with c1:
        v = df["vehicle_type"].value_counts()
        show(donut(v.index, v.values, VEHICLE_COLORS[: len(v)], "Bookings by Vehicle Type", H, fmt_num(n), "bookings"))
    with c2:
        g = df.groupby("vehicle_type")["booking_value"].mean().sort_values(ascending=False)
        fig = go.Figure(go.Bar(
            x=g.index, y=g.values,
            marker=dict(color=[ORANGE] + [BLUE] * (len(g) - 1), cornerradius=6),
            text=[f"₹{v:,.0f}" for v in g.values], textposition="outside", textfont=dict(color=TEXT, size=10.5),
            hovertemplate="<b>%{x}</b><br>Avg value: ₹%{y:,.1f}<extra></extra>", cliponaxis=False,
        ))
        style(fig, "Average Booking Value by Vehicle Type", H)
        fig.update_yaxes(range=[0, g.max() * 1.18], tickprefix="₹")
        show(fig)


def page_cancellation(df, H):
    n = len(df)
    cust = (df["booking_status"] == "Cancelled by Customer").sum()
    drv = (df["booking_status"] == "Cancelled by Driver").sum()
    reason = df.loc[df["booking_status"] == "Cancelled by Customer", "customer_cancel_reason"].mode()
    kpi_row([
        ("Customer Cancellation Rate", f"{cust / max(n, 1):.1%}", f"<b>{fmt_num(cust)}</b> bookings", CREAM),
        ("Driver Cancellation Rate", f"{drv / max(n, 1):.1%}", f"<b>{fmt_num(drv)}</b> bookings", ORANGE),
        ("Total Cancelled Bookings", fmt_num(cust + drv), f"<b>{(cust + drv) / max(n, 1):.1%}</b> of all bookings", RED),
        ("Top Customer Cancel Reason", reason.iloc[0] if len(reason) else "—", "most frequent reason", BLUE),
    ])

    c1, c2, c3 = st.columns([1.1, 1.15, 1])
    with c1:
        g = df[df["cancelled"] == 1]["vehicle_type"].value_counts()
        fig = go.Figure(go.Bar(
            x=g.index, y=g.values, marker=dict(color=[ORANGE] + [BLUE] * (len(g) - 1), cornerradius=6),
            text=[f"{v / g.sum():.1%}" for v in g.values], textposition="outside", textfont=dict(color=TEXT, size=10.5),
            hovertemplate="<b>%{x}</b><br>%{y:,} cancelled<extra></extra>", cliponaxis=False,
        ))
        style(fig, "Cancelled Bookings by Vehicle Type", H)
        fig.update_yaxes(tickformat="~s", range=[0, g.max() * 1.2])
        show(fig)
    with c2:
        g = df.groupby("pickup_location")["failed"].agg(["mean", "size"])
        g = g[g["size"] >= 30].sort_values("mean", ascending=False).head(10).iloc[::-1]
        lo = g["mean"].min() - (g["mean"].max() - g["mean"].min()) * 0.5 - 0.005
        fig = go.Figure()
        for loc, r in zip(g.index, g["mean"]):
            fig.add_shape(type="line", x0=lo, x1=r, y0=loc, y1=loc, line=dict(color="rgba(117,161,199,.35)", width=3))
        fig.add_trace(go.Scatter(
            x=g["mean"], y=g.index, mode="markers+text", customdata=g["size"],
            marker=dict(size=13, color=g["mean"], colorscale=[[0, BLUE], [1, RED]], line=dict(color="white", width=1.5)),
            text=[f"{v:.1%}" for v in g["mean"]], textposition="middle right", textfont=dict(color=TEXT, size=10.5),
            hovertemplate="<b>%{y}</b><br>Failure rate: %{x:.2%}<br>Bookings: %{customdata:,}<extra></extra>", cliponaxis=False,
        ))
        style(fig, "Top 10 Pickup Locations by Failure Rate", H)
        fig.update_xaxes(tickformat=".0%", range=[lo, g["mean"].max() + (g["mean"].max() - lo) * 0.22])
        fig.update_yaxes(showgrid=False, tickfont=dict(size=10))
        show(fig)
    with c3:
        g = df[df["booking_status"] == "Cancelled by Customer"]["cust_reason"].value_counts()
        show(donut(g.index, g.values, [CREAM, ORANGE, BLUE, SKY, TEAL][: len(g)], "Customer Cancellation Reasons",
                   H, fmt_num(g.sum()), "cancellations"))

    c1, c2 = st.columns([1, 2])
    with c1:
        g = df.groupby("vtat_band", observed=False)["booking_status"].apply(lambda s: (s == "Cancelled by Driver").mean())
        fig = go.Figure(go.Bar(
            x=g.index.astype(str), y=g.values, marker=dict(color=[SKY, BLUE, ORANGE], cornerradius=6),
            text=[f"{v:.1%}" for v in g.values], textposition="outside", textfont=dict(color=TEXT, size=11),
            hovertemplate="<b>VTAT %{x}</b><br>Driver cancel rate: %{y:.2%}<extra></extra>", cliponaxis=False,
        ))
        style(fig, "Driver Cancel Rate by VTAT Band", H)
        fig.update_yaxes(tickformat=".0%", range=[0, (g.max() if g.notna().any() else 0.1) * 1.22])
        show(fig)
    with c2:
        g = df.groupby("ride_hour")["cancelled"].mean().reindex(range(24))
        mx = g.idxmax() if g.notna().any() else 0
        fig = go.Figure(go.Scatter(
            x=[hour_label(h) for h in g.index], y=g.values, mode="lines+markers",
            line=dict(color=ORANGE, width=2.6, shape="spline", smoothing=0.6), marker=dict(size=5, color=ORANGE),
            fill="tozeroy", fillcolor="rgba(242,142,43,.12)",
            hovertemplate="<b>%{x}</b><br>Cancellation rate: %{y:.2%}<extra></extra>",
        ))
        if g.notna().any():
            fig.add_annotation(x=hour_label(mx), y=g[mx], text=f"Peak {g[mx]:.1%}", showarrow=True, arrowhead=0,
                               ay=-26, font=dict(color=CREAM, size=10.5), arrowcolor=CREAM)
        style(fig, "Cancellation Rate by Hour of Day", H)
        lo, hi = np.nanmin(g.values), np.nanmax(g.values)
        fig.update_yaxes(tickformat=".0%", range=[max(0, lo - (hi - lo) * 0.8), hi + (hi - lo) * 0.6 + 0.002])
        show(fig)


# ───────────────────────────── Filters ─────────────────────────────
def filters_ui(df):
    defaults = {
        "f_date": (df["ride_date"].min().date(), df["ride_date"].max().date()),
        "f_vehicle": [], "f_payment": [], "f_status": [], "f_rush": "All",
    }
    for k, v in defaults.items():
        st.session_state.setdefault(k, v)
    active = sum(bool(st.session_state[k]) for k in ["f_vehicle", "f_payment", "f_status"]) \
        + (st.session_state["f_rush"] != "All") + (tuple(st.session_state["f_date"]) != defaults["f_date"])
    with st.popover(f"⚙ Filters{f' · {active}' if active else ''}", use_container_width=True):
        st.date_input("Date range", key="f_date", min_value=defaults["f_date"][0], max_value=defaults["f_date"][1])
        st.multiselect("Vehicle type", sorted(df["vehicle_type"].dropna().unique()), key="f_vehicle", placeholder="All vehicles")
        st.multiselect("Payment method", sorted(df["payment_method"].dropna().unique()), key="f_payment", placeholder="All methods")
        st.multiselect("Booking status", STATUS_ORDER, key="f_status", placeholder="All statuses")
        st.radio("Time of day", ["All", "Rush Hour", "Non-Rush Hour"], key="f_rush", horizontal=True)

        def _reset():
            for k, v in defaults.items():
                st.session_state[k] = v

        st.button("Reset filters", on_click=_reset, use_container_width=True, type="primary")

    f = df
    d = st.session_state["f_date"]
    if isinstance(d, (list, tuple)) and len(d) == 2:
        f = f[(f["ride_date"] >= pd.Timestamp(d[0])) & (f["ride_date"] <= pd.Timestamp(d[1]))]
    if st.session_state["f_vehicle"]:
        f = f[f["vehicle_type"].isin(st.session_state["f_vehicle"])]
    if st.session_state["f_payment"]:
        f = f[f["payment_method"].isin(st.session_state["f_payment"])]
    if st.session_state["f_status"]:
        f = f[f["booking_status"].isin(st.session_state["f_status"])]
    if st.session_state["f_rush"] != "All":
        f = f[f["rush"] == st.session_state["f_rush"]]
    return f


# ───────────────────────────── App ─────────────────────────────
PAGES = {
    "Intro": page_intro,
    "Overview": page_overview,
    "Success Analysis": page_success,
    "Experience & Pricing": page_experience,
    "Cancellation Analysis": page_cancellation,
}


def main():
    inject_css()
    df = load_data()

    h1, h2, h3 = st.columns([1.15, 3.2, 0.75], vertical_alignment="center")
    with h1:
        st.html('<div class="brand"><div class="logo">U</div><div><div class="t1">Uber Rides <span>Analytics</span></div>'
                '<div class="t2">NCR · 2024 · 150K bookings</div></div></div>')
    with h2:
        page = st.segmented_control("page", list(PAGES), key="page", label_visibility="collapsed",
                                    default="Overview") or "Overview"
    with h3:
        fdf = filters_ui(df) if page != "Intro" else df

    if page == "Intro":
        page_intro()
        return
    if fdf.empty:
        st.warning("No bookings match the selected filters — use **Reset filters**.")
        return

    # Chart heights come from CSS (--chart-h): the layout fills the window live (F11 / resize included)
    PAGES[page](fdf, None)


main()
