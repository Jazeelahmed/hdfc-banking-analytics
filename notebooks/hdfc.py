"""Domain D - Channels and spend. Run: streamlit run dashboard/app.py"""
import base64
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

NAVY, RED, BLUE = "#004C8F", "#ED232A", "#2A7DE1"
HERE = Path(__file__).resolve().parent
DB = next((p for p in (HERE.parent / "data/raw/hdfc.db", HERE / "data/raw/hdfc.db",
                       HERE / "hdfc.db") if p.exists()), None)

st.set_page_config(page_title="HDFC | Channels and spend", page_icon="🏦", layout="wide")

st.markdown(f"""<style>
.stApp{{background:linear-gradient(-45deg,#eef4fb,#ffffff,#dceafa,#fdeeee);
 background-size:400% 400%;animation:flow 14s ease infinite;color:#14213d}}
@keyframes flow{{0%,100%{{background-position:0% 50%}}50%{{background-position:100% 50%}}}}
[data-testid="stHeader"]{{background:transparent}}
[data-testid="stSidebar"]{{background:{NAVY}}}
[data-testid="stSidebar"] h2,[data-testid="stSidebar"] p,[data-testid="stSidebar"] label{{color:#fff}}
[data-testid="stSidebar"] details{{background:rgba(255,255,255,.1)}}
.hero{{background:{NAVY};border-left:10px solid {RED};border-radius:8px;padding:22px 28px;
 animation:slide .8s ease-out}}
.hero h1{{color:#fff;margin:0;padding:0}} .hero p{{color:#dbe8f6;margin:6px 0 0}}
[data-testid="stMetric"]{{background:#fff;border-top:4px solid {RED};border-radius:8px;
 padding:14px;animation:rise .9s ease-out}}
[data-testid="stMetric"] *{{color:{NAVY}}}
[data-testid="stPlotlyChart"]{{background:#fff;border-radius:8px;animation:rise 1s ease-out}}
@keyframes slide{{from{{opacity:0;transform:translateX(-40px)}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(25px)}}}}
.bgv{{position:fixed;inset:0;width:100vw;height:100vh;object-fit:cover;opacity:.15;
 pointer-events:none;z-index:0}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>""", unsafe_allow_html=True)

# Optional: put a small video named bg.mp4 beside app.py
video = HERE / "bg.mp4"
if video.exists():
    data = base64.b64encode(video.read_bytes()).decode()
    st.markdown(f'<video class="bgv" autoplay muted loop playsinline>'
                f'<source src="data:video/mp4;base64,{data}" type="video/mp4"></video>',
                unsafe_allow_html=True)


# Building photo with glass cards: keep bg.jpg beside this file
photo = HERE / "bg.jpg"
if photo.exists():
    img = base64.b64encode(photo.read_bytes()).decode()
    st.markdown(f"""<style>
    .stApp{{background:linear-gradient(rgba(3,20,45,.45),rgba(3,20,45,.55)),
      url(data:image/jpeg;base64,{img}) center/cover fixed;animation:none}}
    .hero{{background:rgba(0,76,143,.65);backdrop-filter:blur(10px)}}
    [data-testid="stMetric"],[data-testid="stPlotlyChart"]{{
      background:rgba(255,255,255,.78)!important;backdrop-filter:blur(12px);
      border:1px solid rgba(255,255,255,.8);border-radius:14px}}
    [data-testid="stPlotlyChart"] .main-svg{{background:transparent!important}}
    [data-testid="stPlotlyChart"] rect.bg{{fill-opacity:0!important}}
    [data-testid="stSidebar"]{{background:rgba(0,56,110,.82);backdrop-filter:blur(12px)}}
    [data-testid="stCaptionContainer"] p,[data-testid="stHeading"] h3{{color:#fff}}
    </style>""", unsafe_allow_html=True)
else:
    st.warning(f"bg.jpg kittiyilla: {photo}")


@st.cache_resource(show_spinner="Loading 11 lakh transactions...")
def load():
    small = HERE / "data.csv.gz"
    if small.exists():
        return pd.read_csv(small, dtype={c: "category" for c in
            ["month", "direction", "channel", "category", "segment"]})
    con = sqlite3.connect(DB)
    df = pd.read_sql("""SELECT substr(t.txn_date,1,7) AS month, t.amount_inr AS amount,
        t.direction, t.channel, t.merchant_category AS category, c.segment,
        t.txn_date < a.open_date AS before_open
        FROM transactions t JOIN accounts a ON a.account_id=t.account_id
        JOIN customers c ON c.customer_id=a.customer_id""", con)
    con.close()
    for col in ["month", "direction", "channel", "category", "segment"]:
        df[col] = df[col].astype("category")
    return df


if DB is None and not (HERE / "data.csv.gz").exists():
    st.error("hdfc.db kittiyilla. data/raw/hdfc.db il vekkuka.")
    st.stop()

df = load()
debit = df[df.direction == "Debit"]
months = sorted(df.month.dropna().unique())
channels = sorted(df.channel.dropna().unique())
segments = sorted(df.segment.dropna().unique())
categories = sorted(debit.category.dropna().unique())


def filters(title, key, base, fields):
    """One sidebar panel per chart. An empty box means 'all'."""
    out = base
    with st.sidebar.expander(title):
        for col, label, options in fields:
            picked = st.multiselect(label, options, key=f"{key}_{col}", placeholder="All")
            if picked:
                out = out[out[col].isin(picked)]
        st.caption(f"{len(out):,} transactions selected")
    return out


def show(fig, data):
    if data.empty:
        st.info("Ee filter-il data illa. Filter maattuka.")
        return
    fig.update_layout(template="plotly_white", font_color="#14213d", title_font_color=NAVY,
                      margin=dict(l=10, r=10, t=50, b=10))
    st.plotly_chart(fig, use_container_width=True, theme=None, key=f"chart_{hash(fig.to_json())}")


M = ("month", "Month", months)
C = ("channel", "Channel", channels)
S = ("segment", "Segment", segments)
K = ("category", "Category", categories)

st.sidebar.header("Chart filters")
f1 = filters("1. Channel share", "a", df, [M, S])
f2 = filters("2. Monthly transactions", "b", df, [C, S])
f3 = filters("3. Segment spend", "c", debit, [M, C, K])
f4 = filters("4. Debit size", "d", debit, [M, C, S])
f5 = filters("5. Spend category", "e", debit, [M, C, S])
with st.sidebar.expander("6. One channel", expanded=True):
    one = st.selectbox("Channel", channels,
                       index=channels.index("UPI") if "UPI" in channels else 0)
    f6_months = st.multiselect("Month", months, key="f_m", placeholder="All")

st.markdown('<div class="hero"><h1>HDFC Bank: Channels and spend</h1>'
            '<p>For the Head of Digital Channels. Where should channel effort go?</p></div>',
            unsafe_allow_html=True)
st.caption(f"Synthetic classroom data, not real HDFC Bank data. {int(df.before_open.sum()):,} "
           "transactions are dated before the account opened; they are included here.")

top = df.channel.value_counts(normalize=True)
k = st.columns(4)
k[0].metric("Transactions", f"{len(df):,}")
k[1].metric(f"{top.index[0]} share", f"{top.iloc[0]:.2%}")
k[2].metric("Average debit", f"₹{debit.amount.mean():,.2f}")
k[3].metric("Typical (median) debit", f"₹{debit.amount.median():,.0f}")
st.caption("KPI cards show the full data; sidebar filters change the charts.")

st.markdown("""<style>
.stTabs [role="tab"]{background:rgba(255,255,255,.85);border-radius:8px 8px 0 0;padding:0 24px}
.stTabs [role="tab"] p{color:#004C8F;font-weight:700}
</style>""", unsafe_allow_html=True)
channels_tab, spends_tab = st.tabs(["Channels", "Spends"])

with channels_tab:
    left, right = st.columns(2)
    with left:
        g = f1.channel.value_counts().loc[lambda s: s > 0].rename_axis("channel").reset_index(name="n")
        g["share"] = g.n / g.n.sum()
        show(px.bar(g, x="share", y="channel", orientation="h", text_auto=".2%",
                    title="Share of transactions by channel", color_discrete_sequence=[NAVY])
             .update_yaxes(categoryorder="total ascending").update_xaxes(tickformat=".0%"), g)
    with right:
        g = f2.groupby("month", observed=True).size().reset_index(name="transactions")
        g["month"] = g.month.astype(str)
        show(px.line(g, x="month", y="transactions", markers=True,
                     title="Transactions per month", color_discrete_sequence=[RED])
             .update_xaxes(type="category"), g)
        st.caption("All data: 140,225 in 2024-10 to 113,998 in 2025-06. The data does not say why.")
    st.subheader(f"Channel close-up: {one}")
    base = df[df.month.isin(f6_months)] if f6_months else df
    ch = base[base.channel == one]
    a, b, c = st.columns(3)
    a.metric("Transactions", f"{len(ch):,}")
    b.metric("Share of all transactions", f"{len(ch) / max(len(base), 1):.2%}")
    c.metric("Average amount", f"₹{ch.amount.mean():,.2f}" if len(ch) else "-")
    g = ch.groupby("month", observed=True).size().reset_index(name="transactions")
    g["month"] = g.month.astype(str)
    show(px.bar(g, x="month", y="transactions", text_auto=",", title=f"{one}: transactions per month",
                color_discrete_sequence=[RED]).update_xaxes(type="category"), g)

    # Animated race: press play
    g = df.groupby(["month", "channel"], observed=True).size().reset_index(name="transactions")
    g["month"], g["channel"] = g.month.astype(str), g.channel.astype(str)
    st.subheader("Channels month by month (press play)")
    show(px.bar(g, x="transactions", y="channel", orientation="h", animation_frame="month",
                range_x=[0, g.transactions.max() * 1.1], height=480,
                category_orders={"channel": top.index.astype(str).tolist()},
                color_discrete_sequence=[NAVY]), g)

with spends_tab:
    left, right = st.columns(2)
    with left:
        g = f3.groupby("segment", observed=True).amount.mean().reset_index()
        show(px.bar(g, x="segment", y="amount", text_auto=",.0f",
                    title="Average amount per debit (₹)", color_discrete_sequence=[BLUE])
             .update_xaxes(categoryorder="total descending"), g)
        st.caption("Step 4 test 6 reported that the NRI vs salaried gap is not chance.")
    with right:
        if not f4.empty:
            mean, med = f4.amount.mean(), f4.amount.median()
            cap = f4.amount.quantile(0.95)
            counts = pd.cut(f4.amount[f4.amount <= cap], 30).value_counts(sort=False)
            g = pd.DataFrame({"amount": [i.mid for i in counts.index], "debits": counts.values})
            fig = px.bar(g, x="amount", y="debits", color_discrete_sequence=[NAVY],
                         title="Debit sizes (largest 5% hidden)")
            fig.add_vline(x=med, line_color=BLUE, annotation_text=f"Median ₹{med:,.0f}")
            fig.add_vline(x=mean, line_color=RED, line_dash="dash",
                          annotation_text=f"Average ₹{mean:,.0f}", annotation_position="bottom right")
            show(fig, f4)
            st.caption("A few large debits pull the average above the median.")
        else:
            show(None, f4)

    g = f5.groupby("category", observed=True).amount.sum().reset_index()
    g["share"] = g.amount / g.amount.sum()
    show(px.bar(g.sort_values("share"), x="share", y="category", orientation="h", text_auto=".2%",
                title="Share of debit spend by category", height=560, color="share",
                color_continuous_scale=["#9CC3EC", NAVY])
         .update_xaxes(tickformat=".0%").update_layout(coloraxis_showscale=False), g)