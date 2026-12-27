from base64 import b64encode
from html import escape
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from owl_chat import show_chat

st.set_page_config(page_title="Zippto Night Owl | Executive Dashboard",
                   page_icon="🦉", layout="wide")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dashboard" / "data"
FILES = [DATA / "daily.parquet", DATA / "calendar.parquet",
         ROOT / "outputs/experiment/05_experiment_group_summary.csv", DATA / "repeat_rates.parquet"]


@st.cache_data
def load_data(versions):
    assignments = pd.read_csv(FILES[2]).set_index("experiment_group").assigned_users
    return (pd.read_parquet(FILES[0]), pd.read_parquet(FILES[1]),
            assignments / assignments.sum(), pd.read_parquet(FILES[3]))


if not all(path.exists() for path in FILES):
    st.error("Dashboard data missing. Run python src/prepare_dashboard_data.py from the project root.")
    st.stop()

orders, calendar, shares, rates = load_data(tuple(p.stat().st_mtime_ns for p in FILES))
chat_data = orders, calendar, shares, rates
weeks = {"All weeks": None}
for number, dates in orders.groupby("experiment_week").order_date:
    weeks[f"Week {number} · {dates.min():%d %b} – {dates.max():%d %b}"] = number

art = b64encode(Path(__file__).with_name("night_delivery.svg").read_bytes()).decode()
st.html("""
<style>
[data-testid="stMainBlockContainer"] {padding:3.9rem clamp(1rem,3vw,3.4rem) 3rem;max-width:96%}
[data-testid="stSidebar"] {background:#101d36;color:white}
[data-testid="stSidebar"] label p,[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {color:#d6e1f2}
[data-testid="stSidebar"] [data-baseweb="select"]>div {background:#203250;color:white;border:1px solid #3b4c68}
[data-testid="stSidebar"] [data-baseweb="select"] svg {fill:#c5d5ef}
.brand {font-size:27px;font-weight:800;letter-spacing:-1px;color:white;padding-bottom:16px;border-bottom:1px solid #334560}
.brand span,.eyebrow {color:#68e0cd;font-size:11px;letter-spacing:2px;font-weight:700}
.hero {position:relative;overflow:hidden;background:linear-gradient(110deg,#10203e,#203969 73%,#31518b);border-radius:18px;padding:23px 28px;color:white}
.hero::before {content:"";position:absolute;inset:0 0 0 auto;width:32%;background:url(data:image/svg+xml;base64,ART_DATA) right bottom/contain no-repeat}
.hero strong {display:block;font-size:clamp(28px,3vw,42px);line-height:1.2;letter-spacing:-1.4px;margin:5px 0}
.scope {font-size:14px;color:#d8e6ff}
.hero section {position:relative;max-width:70%}
[data-testid="stMetric"] {background:white;border-radius:14px;border:1px solid #dfe6ef;box-shadow:0 3px 8px #13234506;padding:15px 18px}
[data-testid="stMetricValue"] {font-size:clamp(18px,2vw,32px);font-weight:700;letter-spacing:-.7px;font-variant-numeric:tabular-nums}
[data-testid="stMetricLabel"] p {color:#50627c;font-weight:600}
[data-testid="stMetricValue"],[data-testid="stMetricValue"] * {color:#10203e!important}
[data-testid="stMetricLabel"] * {color:#405576!important}
.st-key-volume_panel,.st-key-market_panel {background:#fff;border-radius:16px;color:#142744}
.st-key-volume_panel p,.st-key-market_panel p {color:#405576!important}
.st-key-volume_panel strong,.st-key-market_panel strong {color:#10203e;font-size:18px}
.result {font-size:15px;padding:12px 17px;border-radius:10px;border-left:4px solid var(--ink);background:var(--wash);color:#223452}
.result b {color:var(--ink)}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius:16px}
@media(max-width:850px){.hero::before{display:none}.hero section{max-width:100%}.hero{padding:18px}}
</style>
""".replace("ART_DATA", art))

with st.sidebar:
    st.html('<div class="brand">🦉 &nbsp;Zippto &nbsp; <span>NIGHT OWL</span></div>')
    city = st.selectbox("City", ["All Cities", *sorted(orders.city_clean.unique())])
    band = st.selectbox("Hour band", ["Night", "Day", "All hours"])
    week = weeks[st.selectbox("Week", list(weeks))]
    groups = {"All groups": None, "Control": "control", "Free delivery": "free_delivery"}
    group = groups[st.selectbox("Experiment group", list(groups))]


if week is not None:
    orders = orders.loc[orders.experiment_week == week]
    calendar = calendar.loc[calendar.experiment_week == week]
if group:
    orders = orders.loc[orders.experiment_group == group]

# Keep every eligible store-night, including nights without orders.
keys = ["city_clean", "store_id", "hour_band"]
fixed = calendar.assign(hour_band="Night").groupby(keys).night_store_cost.sum() * (shares[group] if group else 1)
summary = orders.groupby(keys).agg(
    total_orders=("order_count", "sum"), total_gmv=("gmv", "sum"),
    before_fixed=("cm_before_fixed", "sum")
)
summary = summary.join(fixed.rename("total_fixed_cost"), how="outer").fillna(0).reset_index()
summary["total_contribution_margin"] = summary.before_fixed - summary.total_fixed_cost
summary["avg_order_value"] = summary.total_gmv / summary.total_orders.replace(0, float("nan"))
summary["cm_per_order"] = summary.total_contribution_margin / summary.total_orders.replace(0, float("nan"))

if band != "All hours":
    summary = summary.loc[summary.hour_band == band]
    orders = orders.loc[orders.hour_band == band]
filtered = summary
if city != "All Cities":
    filtered = summary.loc[summary.city_clean == city]
    orders = orders.loc[orders.city_clean == city]

store = st.sidebar.selectbox("Store", ["All stores", *sorted(filtered.store_id.unique())])
if store != "All stores":
    filtered = filtered.loc[filtered.store_id == store]
    orders = orders.loc[orders.store_id == store]

st.sidebar.caption("Night orders are placed from midnight to just before 4 AM IST.")
market = city if store == "All stores" else f"{filtered.city_clean.iloc[0]} · {store}"
cohort = next(label for label, value in groups.items() if value == group)
st.html(f"""
<div class="hero">

<section><div class="eyebrow">OPERATIONS FILTERS &nbsp; / &nbsp; {calendar.order_date.min():%d %b} – {calendar.order_date.max():%d %b %Y}</div>
<strong>Night Owl</strong><div class="scope">{escape(market)} &nbsp;·&nbsp; {band} &nbsp;·&nbsp; {cohort}</div></section></div>
""")
def render_chart(fig, left=10):
    fig.update_layout(height=245, margin=dict(t=16, b=30, l=left, r=20),
                      font=dict(color="#263e60", size=14), showlegend=False,
                      paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
                      hoverlabel=dict(bgcolor="#10203e", font_color="white"))
    fig.update_xaxes(title=None, automargin=True)
    fig.update_yaxes(title=None, automargin=True)
    st.plotly_chart(fig, theme=None, width="stretch", config={"displayModeBar": False})

def show_operations():
    if orders.empty:
        st.info(f"No delivered orders. Fixed cost for this selection is ₹{filtered.total_fixed_cost.sum():,.2f}.")
        return

    count = orders.order_count.sum()
    gmv = orders.gmv.sum()
    cm = filtered.total_contribution_margin.sum()
    scope_city = city if store == "All stores" else "All Cities"
    repeat = rates.loc[
        (rates.city_clean == scope_city) & (rates.store_id == store)
        & (rates.experiment_week == (week or 0)) & (rates.hour_band == band)
        & (rates.experiment_group == (group or "All groups")), "repeat_rate"
    ].item()
    metrics = [
        ("Orders", f"{count:,}"), ("GMV", f"₹{gmv:,.2f}"),
        ("Average order value", f"₹{gmv/count:,.2f}"),
        ("Contribution per order", f"{'−' if cm < 0 else ''}₹{abs(cm/count):,.2f}"),
        ("Repeat rate", f"{repeat:.2%}"), ("On-time delivery", f"{orders.on_time.sum()/count:.2%}")
    ]
    icons = dict(zip((label for label, _ in metrics), ["📦", "💳", "🛒", "📊", "🔁", "⏱️"]))
    for row in (metrics[:3], metrics[3:]):
        for col, (label, value) in zip(st.columns(3), row):
            col.metric(f"{icons[label]}  {label}", value, border=True, help="Customers with two or more orders divided by active customers in this selection." if label == "Repeat rate" else None)
    ink, wash = ("#a13736", "#fff0ed") if cm < 0 else ("#08695d", "#e2f7f2")
    st.html(f'<div class="result" style="--ink:{ink};--wash:{wash}">Total contribution &nbsp; <b>{"−" if cm < 0 else ""}₹{abs(cm):,.2f}</b> &nbsp; · &nbsp; Includes ₹{filtered.total_fixed_cost.sum():,.0f} in night store costs.</div>')
    if group and band != "Day":
        st.info(f"This group receives {shares[group]:.2%} of shared night store costs based on assigned users. This accounting allocation is separate from the M4 incremental effect.")

    def margins(summary_for_chart, key):
        totals = summary_for_chart.groupby(key, as_index=False)[["total_contribution_margin", "total_orders"]].sum()
        totals["cm_per_order"] = totals.total_contribution_margin / totals.total_orders.replace(0, float("nan"))
        return totals

    left, right = st.columns(2)
    with left.container(border=True, key="volume_panel"):
        st.markdown("**🛵 Delivered orders**")
        st.caption("Daily volume" if week else "Weekly volume · week starting")
        freq = "D" if week else "W-MON"
        days = pd.date_range(calendar.order_date.min(), calendar.order_date.max(), freq=freq)
        dates = orders.order_date if week else orders.order_date.dt.to_period("W").dt.start_time
        volume = orders.groupby(dates).order_count.sum().reindex(days, fill_value=0)
        trend = px.line(x=days, y=volume.values, markers=True)
        trend.update_traces(line=dict(color="#087f78", width=3), marker_size=7,
                            fill="tozeroy", fillcolor="rgba(11,159,145,.11)",
                            hovertemplate="%{x|%d %b} · %{y:,} orders<extra></extra>")
        trend.update_xaxes(tickmode="array", tickvals=days, tickformat="%d %b", showgrid=False, tickangle=-35)
        trend.update_yaxes(rangemode="tozero", gridcolor="#dee7ef", tickformat=",d")
        render_chart(trend)

    with right.container(border=True, key="market_panel"):
        st.markdown("**🏙️ City benchmark**")
        st.caption("Contribution per order (₹) · all cities, same period and group")
        chart = margins(summary, "city_clean").sort_values("cm_per_order")
        focus = city if store == "All stores" else filtered.city_clean.iloc[0]
        fig = px.bar(chart, y="city_clean", x="cm_per_order", orientation="h")
        selected_color, comparison_color = "#cf720d", "#415c99"
        fig.update_traces(marker_color=[selected_color if c == focus else comparison_color for c in chart.city_clean],
                          texttemplate="%{x:.2f}", textposition="outside", cliponaxis=False,
                          hovertemplate="%{y} · ₹%{x:.2f}<extra></extra>")
        extent = max(1, chart.cm_per_order.abs().max())
        fig.update_xaxes(range=[min(0, chart.cm_per_order.min())-.26*extent,
                                max(0, chart.cm_per_order.max())+.26*extent],
                         showticklabels=False, zerolinecolor="#879ab8", showgrid=False)
        fig.update_layout(bargap=.45)
        render_chart(fig)
        selected_label = "Selected city" if focus == "All Cities" else f"Selected city · {escape(focus)}"
        st.html(f"""
        <div style="display:flex;justify-content:center;flex-wrap:wrap;gap:4px 18px;font-size:13px;color:#263e60">
          <span><span style="color:{selected_color}">■</span> {selected_label}</span>
          <span><span style="color:{comparison_color}">■</span> Other cities</span>
        </div>
        """)

    st.subheader("🏪 Store performance")
    st.caption("Ranked by contribution per order. Select a store in the sidebar to inspect its six KPIs. The city benchmark stays market-wide.")
    detail = filtered.drop(columns="before_fixed").sort_values("cm_per_order", ascending=False)
    st.dataframe(detail.round(2), hide_index=True, width="stretch", column_config={
        "city_clean": "City", "store_id": "Store", "hour_band": "Band",
        "total_orders": "Orders", "total_gmv": "GMV (₹)", "avg_order_value": "AOV (₹)",
        "total_fixed_cost": "Fixed cost (₹)", "total_contribution_margin": "Contribution (₹)",
        "cm_per_order": "CM/order (₹)"
    })



def show_experiment():
    folder = ROOT / "outputs" / "experiment"
    effects = pd.read_csv(folder / "06_treatment_effects.csv").set_index("metric")
    weekly = pd.read_csv(folder / "09_weekly_treatment_effects.csv").sort_values("experiment_week")
    change = pd.read_csv(folder / "10_novelty_analysis.csv").set_index("metric").loc["mean_weekly_orders"]
    n = pd.read_csv(FILES[2]).assigned_users.sum()

    st.subheader("Free Delivery Experiment Insights")
    st.caption(f"Full trial · {n:,} assigned customers · 28 Sep – 22 Nov 2026 · All cities. Sidebar filters apply only to Operations.")
    st.markdown("**Free delivery increased night orders but reduced contribution per assigned customer.**")
    labels = {
        "Night orders per assigned user": "Orders per assigned user",
        "CM before fixed per assigned user": "Contribution per assigned user",
        "Night AOV (INR)": "Average order value",
    }
    for col, (key, label) in zip(st.columns(3), labels.items()):
        row = effects.loc[key]
        col.metric(label, f"{row.relative_lift_pct:+.2f}%", border=True)
    st.caption("Relative change vs control. Contribution excludes shared store costs. The change in average order value was inconclusive.")

    st.markdown("**How long did the lift last?**")
    fig = px.line(weekly, x="experiment_week", y="relative_lift_pct", markers=True)
    fig.update_traces(line=dict(color="#087f78", width=3), marker_size=9,
                      hovertemplate="Week %{x} · %{y:+.2f}% order lift<extra></extra>")
    fig.update_xaxes(dtick=1, tickprefix="Week ", showgrid=False)
    fig.update_yaxes(ticksuffix="%", gridcolor="#dce4ef", zerolinecolor="#526882")
    fig.add_vline(x=4.5, line_dash="dot", line_color="#8194ae")
    render_chart(fig)
    st.write(f"Order lift fell from {weekly.relative_lift_pct.iloc[0]:+.2f}% in week 1 "
             f"to {weekly.relative_lift_pct.iloc[-1]:+.2f}% in week 8. "
             f"Average extra weekly orders per assigned user fell from {change.early_treatment_effect:.4f} "
             f"in weeks 1–4 to {change.late_treatment_effect:.4f} in weeks 5–8 "
             f"(p {('< 0.001' if change.p_value < .001 else f'= {change.p_value:.3f}')}).")
    st.caption("The waiver remained active throughout the trial. Retention after withdrawal is unknown.")

    st.markdown("**Treatment effects and uncertainty**")
    labels.update({"Conversion (%)": "Conversion (%)", "CM before fixed per order": "Contribution per order"})
    rows = []
    for key, label in labels.items():
        r = effects.loc[key]
        unit = "pp" if key == "Conversion (%)" else "orders" if key.startswith("Night orders") else "₹"
        rows.append({"Outcome": label, "Unit of change": unit,
                     "Control": round(r.control, 4), "Free delivery": round(r.free_delivery, 4),
                     "Change": f"{r.absolute_effect:+.4f}",
                     "95% CI": f"{r.ci_95_lower:+.4f} to {r.ci_95_upper:+.4f}",
                     "p-value": r.p_value_display,
                     "Significant at 5%": "Yes" if r.significant_at_5pct else "No"})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption("Changes and confidence intervals use absolute differences (free delivery minus control). "
               "pp = percentage points. Tests are two-sided and unadjusted for multiple outcomes.")


operations, experiment_tab, chat_tab = st.tabs(["Operations", "Free Delivery Experiment", "Ask the Data"])
with operations:
    show_operations()
with experiment_tab:
    show_experiment()
with chat_tab:
    show_chat(chat_data, (city, band, week, group, store), ROOT)
