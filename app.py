import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="핀테크 마케팅 대시보드",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Theme / CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

:root {
  --bg:       #07090F;
  --surface:  #0D1117;
  --surface2: #131923;
  --border:   #1C2333;
  --cyan:     #00D2FF;
  --gold:     #FFB800;
  --green:    #00E096;
  --red:      #FF4D6D;
  --muted:    #8892A4;
  --text:     #E4EAF2;
}

html, body, [class*="css"] {
  background-color: var(--bg) !important;
  color: var(--text) !important;
  font-family: 'DM Sans', sans-serif;
}

/* Sidebar */
[data-testid="stSidebar"] {
  background: var(--surface) !important;
  border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * { color: var(--text) !important; }

/* Hide default Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 2.5rem 4rem !important; max-width: 1600px; }

/* KPI cards */
.kpi-grid { display: grid; grid-template-columns: repeat(4,1fr); gap: 1rem; margin-bottom: 2rem; }
.kpi-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 1.4rem 1.6rem;
  position: relative;
  overflow: hidden;
}
.kpi-card::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0;
  height: 2px;
}
.kpi-card.cyan::before  { background: var(--cyan); }
.kpi-card.gold::before  { background: var(--gold); }
.kpi-card.green::before { background: var(--green); }
.kpi-card.red::before   { background: var(--red); }
.kpi-label { font-size: 0.72rem; letter-spacing: 0.1em; text-transform: uppercase; color: var(--muted); margin-bottom: 0.5rem; }
.kpi-value { font-family: 'Syne', sans-serif; font-size: 2rem; font-weight: 800; line-height: 1; }
.kpi-card.cyan  .kpi-value { color: var(--cyan); }
.kpi-card.gold  .kpi-value { color: var(--gold); }
.kpi-card.green .kpi-value { color: var(--green); }
.kpi-card.red   .kpi-value { color: var(--red); }
.kpi-sub { font-size: 0.75rem; color: var(--muted); margin-top: 0.4rem; }

/* Section headers */
.section-header {
  display: flex; align-items: baseline; gap: 0.8rem;
  font-family: 'Syne', sans-serif; font-size: 1.1rem; font-weight: 700;
  color: var(--text); margin: 2.5rem 0 1rem;
  padding-bottom: 0.6rem; border-bottom: 1px solid var(--border);
}
.section-num {
  font-size: 0.7rem; font-weight: 600; letter-spacing: 0.1em;
  color: var(--cyan); background: rgba(0,210,255,0.1);
  padding: 2px 8px; border-radius: 20px;
}

/* Insight cards */
.insight-card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 12px; padding: 1.2rem 1.4rem; margin-bottom: 0.8rem;
}
.insight-title { font-family: 'Syne',sans-serif; font-weight: 700; font-size: 0.9rem; color: var(--cyan); margin-bottom: 0.4rem; }
.insight-stat  { font-size: 1.1rem; font-weight: 600; color: var(--gold); }
.insight-body  { font-size: 0.82rem; color: var(--muted); line-height: 1.55; margin-top: 0.3rem; }
.insight-action { font-size: 0.78rem; color: var(--green); margin-top: 0.5rem; }

/* Plotly chart bg */
.js-plotly-plot .plotly .bg { fill: transparent !important; }

/* Metric delta override */
[data-testid="stMetricDelta"] { display: none; }

/* Table styling */
.stDataFrame { border: 1px solid var(--border) !important; border-radius: 10px; overflow: hidden; }

/* Selectbox / slider */
[data-baseweb="select"] * { background: var(--surface2) !important; color: var(--text) !important; border-color: var(--border) !important; }
[data-testid="stSlider"] .st-bp { background: var(--cyan) !important; }
</style>
""", unsafe_allow_html=True)

# ── Plotly theme ─────────────────────────────────────────────────────────────
PLOT_BG  = "#07090F"
PAPER_BG = "#07090F"
GRID_CLR = "#1C2333"
TEXT_CLR = "#8892A4"
CYAN  = "#00D2FF"
GOLD  = "#FFB800"
GREEN = "#00E096"
RED   = "#FF4D6D"
PURPLE= "#A78BFA"
PALETTE = [CYAN, GOLD, GREEN, RED, PURPLE, "#F97316"]

def plotly_layout(fig, height=380, title=""):
    fig.update_layout(
        height=height, title=title,
        plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG,
        font=dict(family="DM Sans", color=TEXT_CLR, size=12),
        title_font=dict(family="Syne", color="#E4EAF2", size=14),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=GRID_CLR, font_color="#8892A4"),
        margin=dict(l=12, r=12, t=40 if title else 20, b=12),
        xaxis=dict(gridcolor=GRID_CLR, zerolinecolor=GRID_CLR, tickfont_color=TEXT_CLR),
        yaxis=dict(gridcolor=GRID_CLR, zerolinecolor=GRID_CLR, tickfont_color=TEXT_CLR),
    )
    return fig

# ── Data loading ─────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="데이터 로딩 중…")
def load_data():
    data_path = os.path.join(os.path.dirname(__file__), "data", "핀테크_데이터_분석_0425_vf_이예린.xlsx")
    df = pd.read_excel(data_path, sheet_name="원본")
    df.columns = [
        "date", "channel", "campaign_id", "campaign_objective",
        "ad_group", "creative_format",
        "impression", "click", "cost", "install", "run",
        "signup", "account_open", "first_trade", "repeat_use",
        "auto_transfer", "referral", "month",
    ]
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["month"] = df["month"].astype(int)
    return df

df_raw = load_data()

# ── Sidebar filters ──────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='font-family:Syne,sans-serif;font-size:1.3rem;font-weight:800;
    color:#00D2FF;padding:0.5rem 0 1.5rem'>💳 Fintech Ads</div>
    """, unsafe_allow_html=True)

    channels = st.multiselect(
        "채널", df_raw["channel"].unique().tolist(),
        default=df_raw["channel"].unique().tolist()
    )
    objectives = st.multiselect(
        "캠페인 목적", df_raw["campaign_objective"].unique().tolist(),
        default=df_raw["campaign_objective"].unique().tolist()
    )
    month_range = st.slider("월 범위", 1, 12, (1, 12))

    st.markdown("---")
    st.markdown(f"<div style='font-size:0.75rem;color:#8892A4'>총 {len(df_raw):,}행 | 2025년 1~12월</div>", unsafe_allow_html=True)

# ── Filter ───────────────────────────────────────────────────────────────────
df = df_raw[
    df_raw["channel"].isin(channels) &
    df_raw["campaign_objective"].isin(objectives) &
    df_raw["month"].between(month_range[0], month_range[1])
].copy()

if df.empty:
    st.warning("선택한 조건에 해당하는 데이터가 없습니다.")
    st.stop()

# ── Page header ──────────────────────────────────────────────────────────────
st.markdown("""
<div style='padding:0 0 0.5rem'>
  <div style='font-family:Syne,sans-serif;font-size:2.2rem;font-weight:800;
  letter-spacing:-0.03em;line-height:1.1;color:#E4EAF2'>
    마케팅 퍼포먼스<br>
    <span style='color:#00D2FF'>대시보드</span>
  </div>
  <div style='font-size:0.85rem;color:#8892A4;margin-top:0.6rem'>
    2025년 핀테크 앱 광고 캠페인 통합 분석 리포트
  </div>
</div>
""", unsafe_allow_html=True)

# ── KPI Cards ────────────────────────────────────────────────────────────────
total_cost   = df["cost"].sum()
total_acct   = df["account_open"].sum()
avg_cpa      = total_cost / total_acct if total_acct else 0
avg_ctr      = df["click"].sum() / df["impression"].sum() * 100 if df["impression"].sum() else 0

kpi_html = f"""
<div class="kpi-grid">
  <div class="kpi-card cyan">
    <div class="kpi-label">총 광고비</div>
    <div class="kpi-value">₩{total_cost/1e9:.1f}B</div>
    <div class="kpi-sub">{total_cost:,.0f}원</div>
  </div>
  <div class="kpi-card gold">
    <div class="kpi-label">총 계좌개설</div>
    <div class="kpi-value">{total_acct/1e6:.2f}M</div>
    <div class="kpi-sub">{total_acct:,.0f}건</div>
  </div>
  <div class="kpi-card green">
    <div class="kpi-label">평균 CPA</div>
    <div class="kpi-value">₩{avg_cpa:,.0f}</div>
    <div class="kpi-sub">계좌개설 1건당 광고비</div>
  </div>
  <div class="kpi-card red">
    <div class="kpi-label">평균 CTR</div>
    <div class="kpi-value">{avg_ctr:.3f}%</div>
    <div class="kpi-sub">노출 대비 클릭률</div>
  </div>
</div>
"""
st.markdown(kpi_html, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 1 — 채널별 비교
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header"><span class="section-num">01</span> 채널별 성과 비교</div>', unsafe_allow_html=True)

ch = df.groupby("channel").agg(
    cost=("cost","sum"), impression=("impression","sum"),
    click=("click","sum"), install=("install","sum"),
    account_open=("account_open","sum"),
).reset_index()
ch["CTR"]  = ch["click"] / ch["impression"] * 100
ch["CPC"]  = ch["cost"] / ch["click"]
ch["CPI"]  = ch["cost"] / ch["install"]
ch["CPA"]  = ch["cost"] / ch["account_open"]
ch["budget_pct"]  = ch["cost"] / ch["cost"].sum() * 100
ch["acct_pct"]    = ch["account_open"] / ch["account_open"].sum() * 100
total_ch_cost = ch["cost"].sum()

col1, col2, col3 = st.columns(3)

with col1:
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=ch["channel"], y=ch["CPA"],
        marker_color=PALETTE[:len(ch)],
        text=ch["CPA"].apply(lambda x: f"₩{x:,.0f}"),
        textposition="outside", textfont_color="#E4EAF2",
    ))
    plotly_layout(fig, 320, "CPA (계좌개설당 비용)")
    fig.update_yaxes(tickprefix="₩", tickformat=",")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=ch["channel"], y=ch["CTR"],
        marker_color=PALETTE[:len(ch)],
        text=ch["CTR"].apply(lambda x: f"{x:.3f}%"),
        textposition="outside", textfont_color="#E4EAF2",
    ))
    plotly_layout(fig, 320, "CTR (%)")
    fig.update_yaxes(ticksuffix="%")
    st.plotly_chart(fig, use_container_width=True)

with col3:
    # 예산비중 vs 효율비중
    fig = go.Figure()
    fig.add_trace(go.Bar(name="예산 비중", x=ch["channel"], y=ch["budget_pct"],
                         marker_color=GOLD, opacity=0.85))
    fig.add_trace(go.Bar(name="계좌개설 비중", x=ch["channel"], y=ch["acct_pct"],
                         marker_color=CYAN, opacity=0.85))
    plotly_layout(fig, 320, "예산 비중 vs 계좌개설 비중")
    fig.update_layout(barmode="group")
    fig.update_yaxes(ticksuffix="%")
    st.plotly_chart(fig, use_container_width=True)

# CPC / CPI row
col4, col5 = st.columns(2)
with col4:
    fig = go.Figure()
    for i, row in ch.iterrows():
        fig.add_trace(go.Bar(
            x=[row["channel"]], y=[row["CPI"]],
            name=row["channel"], marker_color=PALETTE[i], showlegend=False,
            text=[f"₩{row['CPI']:,.0f}"], textposition="outside", textfont_color="#E4EAF2",
        ))
    plotly_layout(fig, 280, "CPI (설치당 비용)")
    fig.update_yaxes(tickprefix="₩", tickformat=",")
    st.plotly_chart(fig, use_container_width=True)

with col5:
    fig = go.Figure()
    for i, row in ch.iterrows():
        fig.add_trace(go.Bar(
            x=[row["channel"]], y=[row["CPC"]],
            name=row["channel"], marker_color=PALETTE[i], showlegend=False,
            text=[f"₩{row['CPC']:,.0f}"], textposition="outside", textfont_color="#E4EAF2",
        ))
    plotly_layout(fig, 280, "CPC (클릭당 비용)")
    fig.update_yaxes(tickprefix="₩", tickformat=",")
    st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 2 — 타겟유형 비교
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header"><span class="section-num">02</span> 타겟유형 비교 (논타겟 vs 리타겟)</div>', unsafe_allow_html=True)

ag = df.groupby("ad_group").agg(
    cost=("cost","sum"), impression=("impression","sum"),
    click=("click","sum"), install=("install","sum"),
    account_open=("account_open","sum"),
).reset_index()
ag["CTR"] = ag["click"] / ag["impression"] * 100
ag["CPI"] = ag["cost"] / ag["install"]
ag["CPA"] = ag["cost"] / ag["account_open"]
ag["inst_to_acct"] = ag["account_open"] / ag["install"] * 100

col1, col2 = st.columns(2)

with col1:
    metrics = ["CPI", "CPA"]
    colors  = [GOLD, CYAN]
    fig = make_subplots(rows=1, cols=2, subplot_titles=["CPI (설치당)", "CPA (계좌개설당)"])
    for col_idx, (metric, color) in enumerate(zip(metrics, colors), 1):
        fig.add_trace(go.Bar(
            x=ag["ad_group"], y=ag[metric],
            marker_color=color, showlegend=False,
            text=ag[metric].apply(lambda x: f"₩{x:,.0f}"),
            textposition="outside", textfont_color="#E4EAF2",
        ), row=1, col=col_idx)
    plotly_layout(fig, 320, "")
    fig.update_yaxes(tickprefix="₩", tickformat=",")
    fig.update_annotations(font_color="#8892A4")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=ag["ad_group"], y=ag["inst_to_acct"],
        marker_color=[GREEN, PURPLE],
        text=ag["inst_to_acct"].apply(lambda x: f"{x:.2f}%"),
        textposition="outside", textfont_color="#E4EAF2",
    ))
    plotly_layout(fig, 320, "설치→계좌개설 전환율")
    fig.update_yaxes(ticksuffix="%", range=[0, ag["inst_to_acct"].max() * 1.3])
    st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 3 — 캠페인 목적별 퍼널
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header"><span class="section-num">03</span> 캠페인 목적별 퍼널 전환율</div>', unsafe_allow_html=True)

obj = df.groupby("campaign_objective").agg(
    install=("install","sum"), signup=("signup","sum"),
    account_open=("account_open","sum"), first_trade=("first_trade","sum"),
    repeat_use=("repeat_use","sum"), auto_transfer=("auto_transfer","sum"),
).reset_index()

funnel_stages = ["install","signup","account_open","first_trade","repeat_use","auto_transfer"]
funnel_labels = ["앱설치","회원가입","계좌개설","첫거래","반복사용","자동이체설정"]
obj_colors = {obj["campaign_objective"].iloc[i]: PALETTE[i] for i in range(len(obj))}

col1, col2 = st.columns(2)

for col_idx, (_, row) in enumerate(obj.iterrows()):
    with (col1 if col_idx == 0 else col2):
        values = [row[s] for s in funnel_stages]
        pcts   = [v / values[0] * 100 if values[0] else 0 for v in values]
        color  = PALETTE[col_idx]

        fig = go.Figure(go.Funnel(
            y=funnel_labels,
            x=values,
            textinfo="percent initial+value",
            texttemplate="%{percentInitial:.1%} | %{value:,.0f}건",
            marker=dict(
                color=[f"rgba({int(color[1:3],16)},{int(color[3:5],16)},{int(color[5:7],16)},{0.9-i*0.1:.1f})" for i in range(len(funnel_stages))],
                line=dict(color=PAPER_BG, width=2),
            ),
            connector=dict(line=dict(color=GRID_CLR, width=1)),
        ))
        plotly_layout(fig, 420, row["campaign_objective"])
        fig.update_layout(
            funnelmode="stack",
            font=dict(size=11),
        )
        st.plotly_chart(fig, use_container_width=True)

# 단계별 전환율 비교 테이블
st.markdown("<div style='font-size:0.8rem;color:#8892A4;margin-bottom:0.5rem'>단계별 전환율 비교</div>", unsafe_allow_html=True)

stage_pairs = [
    ("install", "signup", "설치→가입"),
    ("signup", "account_open", "가입→계좌"),
    ("account_open", "first_trade", "계좌→첫거래"),
    ("first_trade", "repeat_use", "첫거래→반복"),
    ("repeat_use", "auto_transfer", "반복→자동이체"),
]

funnel_cmp = {"단계": [p[2] for p in stage_pairs]}
for _, row in obj.iterrows():
    rates = [row[p[1]] / row[p[0]] * 100 if row[p[0]] else 0 for p in stage_pairs]
    funnel_cmp[row["campaign_objective"]] = [f"{r:.1f}%" for r in rates]

st.dataframe(
    pd.DataFrame(funnel_cmp).set_index("단계"),
    use_container_width=True, height=220,
)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 4 — 월별 CPA 트렌드
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header"><span class="section-num">04</span> 월별 CPA 트렌드</div>', unsafe_allow_html=True)

mon = df.groupby(["month","channel"]).agg(cost=("cost","sum"), account_open=("account_open","sum")).reset_index()
mon["CPA"] = mon["cost"] / mon["account_open"]
mon_total = df.groupby("month").agg(cost=("cost","sum"), account_open=("account_open","sum")).reset_index()
mon_total["CPA"] = mon_total["cost"] / mon_total["account_open"]

col1, col2 = st.columns([2, 1])

with col1:
    fig = go.Figure()
    for i, ch_name in enumerate(mon["channel"].unique()):
        sub = mon[mon["channel"] == ch_name].sort_values("month")
        fig.add_trace(go.Scatter(
            x=sub["month"], y=sub["CPA"], name=ch_name,
            mode="lines+markers",
            line=dict(color=PALETTE[i], width=2),
            marker=dict(size=6, color=PALETTE[i]),
        ))
    fig.add_trace(go.Scatter(
        x=mon_total["month"], y=mon_total["CPA"], name="전체 평균",
        mode="lines+markers",
        line=dict(color="white", width=2, dash="dot"),
        marker=dict(size=5, color="white"),
    ))
    plotly_layout(fig, 360, "채널별 월별 CPA 추이")
    fig.update_xaxes(dtick=1, tickvals=list(range(1,13)),
                     ticktext=["1월","2월","3월","4월","5월","6월","7월","8월","9월","10월","11월","12월"])
    fig.update_yaxes(tickprefix="₩", tickformat=",")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = go.Figure(go.Bar(
        x=mon_total["CPA"],
        y=[f"{m}월" for m in mon_total["month"]],
        orientation="h",
        marker=dict(
            color=mon_total["CPA"],
            colorscale=[[0, GREEN],[0.5, GOLD],[1, RED]],
            showscale=False,
        ),
        text=mon_total["CPA"].apply(lambda x: f"₩{x:,.0f}"),
        textposition="outside", textfont_color="#E4EAF2",
    ))
    plotly_layout(fig, 360, "월별 전체 CPA")
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(showgrid=False, visible=False)
    st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 5 — Top5 / Bottom5 캠페인
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header"><span class="section-num">05</span> 캠페인 효율 순위</div>', unsafe_allow_html=True)

camp = df.groupby("campaign_id").agg(
    channel=("channel","first"),
    objective=("campaign_objective","first"),
    cost=("cost","sum"),
    install=("install","sum"),
    account_open=("account_open","sum"),
).reset_index()
camp = camp[camp["account_open"] > 10].copy()
camp["CPA"]  = camp["cost"] / camp["account_open"]
camp["CPI"]  = camp["cost"] / camp["install"]

top5 = camp.nsmallest(5, "CPA")[["campaign_id","channel","objective","cost","account_open","CPA","CPI"]]
bot5 = camp.nlargest(5, "CPA")[["campaign_id","channel","objective","cost","account_open","CPA","CPI"]]

col1, col2 = st.columns(2)

def fmt_campaign_df(df_c, is_top=True):
    df_c = df_c.copy()
    df_c["광고비"]     = df_c["cost"].apply(lambda x: f"₩{x:,.0f}")
    df_c["계좌개설"]   = df_c["account_open"].apply(lambda x: f"{x:,.0f}")
    df_c["CPA"]        = df_c["CPA"].apply(lambda x: f"₩{x:,.0f}")
    df_c["CPI"]        = df_c["CPI"].apply(lambda x: f"₩{x:,.0f}")
    return df_c[["campaign_id","channel","objective","광고비","계좌개설","CPA","CPI"]].rename(
        columns={"campaign_id":"캠페인","channel":"채널","objective":"목적"}
    )

with col1:
    st.markdown(f"<div style='color:{GREEN};font-size:0.85rem;font-weight:600;margin-bottom:0.4rem'>🏆 TOP 5 — 최고 효율 (CPA 최저)</div>", unsafe_allow_html=True)
    st.dataframe(fmt_campaign_df(top5), use_container_width=True, height=212, hide_index=True)

with col2:
    st.markdown(f"<div style='color:{RED};font-size:0.85rem;font-weight:600;margin-bottom:0.4rem'>⚠️ BOTTOM 5 — 최저 효율 (CPA 최고)</div>", unsafe_allow_html=True)
    st.dataframe(fmt_campaign_df(bot5), use_container_width=True, height=212, hide_index=True)

# CPA scatter: 모든 캠페인
fig = go.Figure()
for i, obj_name in enumerate(camp["objective"].unique()):
    sub = camp[camp["objective"] == obj_name]
    fig.add_trace(go.Scatter(
        x=sub["cost"], y=sub["CPA"],
        mode="markers", name=obj_name,
        marker=dict(size=8, color=PALETTE[i], opacity=0.7,
                    line=dict(color="white", width=0.5)),
        text=sub["campaign_id"], hovertemplate="%{text}<br>비용: ₩%{x:,.0f}<br>CPA: ₩%{y:,.0f}<extra></extra>",
    ))
plotly_layout(fig, 300, "캠페인별 광고비 vs CPA 분포")
fig.update_xaxes(tickprefix="₩", tickformat=",")
fig.update_yaxes(tickprefix="₩", tickformat=",")
st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 6 — 10개 인사이트 카드
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header"><span class="section-num">06</span> 핵심 인사이트 10선</div>', unsafe_allow_html=True)

# Precompute values needed
ch_full = df_raw.groupby("channel").agg(cost=("cost","sum"), account_open=("account_open","sum"),
    click=("click","sum"), impression=("impression","sum"), install=("install","sum")).reset_index()
ch_full["CPA"] = ch_full["cost"] / ch_full["account_open"]
ch_full["CTR"] = ch_full["click"] / ch_full["impression"] * 100
ch_full["budget_pct"] = ch_full["cost"] / ch_full["cost"].sum() * 100
ch_full["acct_pct"] = ch_full["account_open"] / ch_full["account_open"].sum() * 100

ag_full = df_raw.groupby("ad_group").agg(cost=("cost","sum"), account_open=("account_open","sum"),
    install=("install","sum"), click=("click","sum"), impression=("impression","sum")).reset_index()
ag_full["CPA"] = ag_full["cost"] / ag_full["account_open"]
ag_full["CPI"] = ag_full["cost"] / ag_full["install"]
ag_full["inst_to_acct"] = ag_full["account_open"] / ag_full["install"] * 100

fmt_full = df_raw.groupby("creative_format").agg(cost=("cost","sum"), account_open=("account_open","sum"),
    click=("click","sum"), impression=("impression","sum")).reset_index()
fmt_full["CPA"] = fmt_full["cost"] / fmt_full["account_open"]
fmt_full["CTR"] = fmt_full["click"] / fmt_full["impression"] * 100

mon_full = df_raw.groupby("month").agg(cost=("cost","sum"), account_open=("account_open","sum")).reset_index()
mon_full["CPA"] = mon_full["cost"] / mon_full["account_open"]

dow_full = df_raw.copy()
dow_full["dow"] = dow_full["date"].dt.dayofweek
dow_grp = dow_full.groupby("dow").agg(cost=("cost","sum"), account_open=("account_open","sum")).reset_index()
dow_grp["CPA"] = dow_grp["cost"] / dow_grp["account_open"]
day_map = {0:"월",1:"화",2:"수",3:"목",4:"금",5:"토",6:"일"}
dow_grp["day"] = dow_grp["dow"].map(day_map)

daily = df_raw.groupby("date").agg(cost=("cost","sum"), account_open=("account_open","sum")).reset_index()
daily = daily[daily["account_open"] > 0]
daily["CPA"] = daily["cost"] / daily["account_open"]

cross = df_raw.groupby(["channel","creative_format"]).agg(cost=("cost","sum"),
    account_open=("account_open","sum"), click=("click","sum"), impression=("impression","sum")).reset_index()
cross = cross[cross["account_open"] > 10]
cross["CPA"] = cross["cost"] / cross["account_open"]
cross["CTR"] = cross["click"] / cross["impression"] * 100

ref = df_raw.groupby("channel").agg(repeat_use=("repeat_use","sum"), referral=("referral","sum")).reset_index()
ref["ref_rate"] = ref["referral"] / ref["repeat_use"] * 100

obj_full = df_raw.groupby("campaign_objective").agg(
    install=("install","sum"), signup=("signup","sum"), account_open=("account_open","sum"),
    first_trade=("first_trade","sum"), repeat_use=("repeat_use","sum"), auto_transfer=("auto_transfer","sum"),
).reset_index()

# Insight cards (2-column layout)
insights = [
    {
        "num": "01",
        "title": "채널 예산-효율 역전",
        "stat": "네이버검색 CPA = 구글의 3.65×",
        "body": "네이버검색이 예산 32.6%를 가져가면서 CPA는 4,262원으로 구글(1,168원)의 3.65배. 반면 구글은 예산 24.9%만으로 전체 계좌개설의 가장 낮은 CPA를 기록.",
        "action": "→ 네이버검색 예산 10%p 축소 → 구글 이전 시 CPA 약 15% 개선 예상",
    },
    {
        "num": "02",
        "title": "리타겟 vs 논타겟: CPI가 핵심",
        "stat": "리타겟 CPA 29.8% 낮음",
        "body": "리타겟(1,737원) vs 논타겟(2,255원). 설치→계좌 전환율은 53.52% vs 53.53%로 동일 → CPA 차이는 전적으로 CPI 차이(930원 vs 1,207원) 때문.",
        "action": "→ 리타겟 오디언스 확대 및 모수 확보 전략 강화",
    },
    {
        "num": "03",
        "title": "CTR ≠ 전환 효율",
        "stat": "키워드 CTR 14× 높지만 CPA 3.4× 비쌈",
        "body": "브랜드키워드 CTR 13.3% vs 영상 0.95%. 그런데 CPA는 브랜드키워드(3,872원)가 영상(1,463원)의 2.65배. 키워드 클릭은 정보 탐색 의도이지 전환 의도가 아님.",
        "action": "→ 일반키워드 캠페인 중단, 영상 소재 제작 자원 집중",
    },
    {
        "num": "04",
        "title": "계좌개설 목적이 전 퍼널에서 우세",
        "stat": "가입→계좌 전환: 99% vs 60%",
        "body": "계좌개설 목적 캠페인: 설치→가입 63%, 가입→계좌 99%. 회원가입 목적: 초기 75.6%로 유리하지만 가입→계좌에서 60%로 급락. LTV 지표(반복사용, 자동이체)도 모두 열등.",
        "action": "→ 회원가입 목적 예산을 계좌개설 목적으로 점진 이전",
    },
    {
        "num": "05",
        "title": "최고·최저 캠페인 CPA 4.6배 격차",
        "stat": "구글×계좌개설 vs 네이버×회원가입",
        "body": "Top5 전부 구글_계좌개설(CPA ≈1,047원), Bottom5 전부 네이버검색_회원가입(CPA ≈4,800원). 캠페인 크리에이티브보다 채널+목적 조합이 효율의 결정적 변수.",
        "action": "→ Bottom5 예산 즉시 Top5 조합으로 이전 (약 17억 원 재배분)",
    },
    {
        "num": "06",
        "title": "12월 CPA 1월 대비 45% 높음",
        "stat": "최저 1,627원(1월) → 최고 2,362원(12월)",
        "body": "연말(11~12월) 및 9월에 광고 경쟁 심화로 CPA 급등. 1월, 6~7월은 경쟁 광고주 감소로 최저 CPA 구간. 계절성이 매우 뚜렷함.",
        "action": "→ 1·7월 예산 집중, 9·12월 CPA 목표 상향 또는 콘텐츠 마케팅 보완",
    },
    {
        "num": "07",
        "title": "주말이 평일보다 6.7% 효율적",
        "stat": "토요일 CPA 1,863원 vs 월요일 1,988원",
        "body": "토·일 요일에 B2B 광고 감소로 CPM 하락, 사용자도 여유 시간에 금융 앱 탐색. 절대 격차(125원)는 작지만, 예산 일부 주말 이동 시 추가 개선 가능.",
        "action": "→ 주말 입찰가 +5%, 월·화 입찰가 -5% 조정 실험",
    },
    {
        "num": "08",
        "title": "일 지출 많을수록 CPA 악화 (r=0.876)",
        "stat": "고지출일 CPA가 저지출일 대비 34% 높음",
        "body": "Pearson r=0.876의 강한 양의 상관. Q1(일 6천만 이하) 평균 CPA 1,652원 vs Q4(일 8.7천만 이상) 2,215원. 집중 지출이 경매 가격을 올림.",
        "action": "→ 일 예산 캡 6,000만원 설정, 분산 지출 자동화",
    },
    {
        "num": "09",
        "title": "구글×영상이 최고 조합 (CPA 1,119원)",
        "stat": "최하위 조합의 4.5배 효율 차이",
        "body": "구글×영상(1,119원) > 구글×이미지(1,233원) > 페이스북×영상(1,783원) > 페이스북×이미지(1,960원) > 네이버×브랜드키워드(3,872원) > 네이버×일반키워드(5,028원).",
        "action": "→ 구글 영상 소재 5종 추가, 페이스북 이미지→영상 전환 테스트",
    },
    {
        "num": "10",
        "title": "추천율은 채널에 무관하게 10.9%로 수렴",
        "stat": "채널 간 최대 격차 0.13%p",
        "body": "구글(10.99%), 페이스북(10.97%), 네이버검색(10.86%). 추천 행동은 광고 채널이 아닌 앱 경험 품질에 의존. 채널 변경으로 추천율 개선 불가.",
        "action": "→ 추천율 제고는 인앱 캠페인(첫거래 후 72시간 팝업)으로 집중 공략",
    },
]

# Mini charts for each insight
mini_charts = {}

# I1: channel CPA bar
fig = go.Figure(go.Bar(x=ch_full["channel"], y=ch_full["CPA"],
    marker_color=PALETTE[:len(ch_full)], showlegend=False))
plotly_layout(fig, 180)
fig.update_yaxes(tickprefix="₩", tickformat=",")
mini_charts[0] = fig

# I2: ad_group CPA bar
fig = go.Figure(go.Bar(x=ag_full["ad_group"], y=ag_full["CPA"],
    marker_color=[CYAN, GOLD], showlegend=False,
    text=ag_full["CPA"].apply(lambda x: f"₩{x:,.0f}"), textposition="outside"))
plotly_layout(fig, 180)
fig.update_yaxes(tickprefix="₩", tickformat=",")
mini_charts[1] = fig

# I3: format CTR vs CPA (dual-axis)
fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_trace(go.Bar(x=fmt_full["creative_format"], y=fmt_full["CTR"],
    name="CTR", marker_color=GOLD, opacity=0.7), secondary_y=False)
fig.add_trace(go.Scatter(x=fmt_full["creative_format"], y=fmt_full["CPA"],
    name="CPA", mode="lines+markers", line=dict(color=CYAN, width=2),
    marker=dict(size=8)), secondary_y=True)
plotly_layout(fig, 180)
fig.update_yaxes(ticksuffix="%", secondary_y=False, gridcolor=GRID_CLR)
fig.update_yaxes(tickprefix="₩", tickformat=",", secondary_y=True, gridcolor=GRID_CLR)
mini_charts[2] = fig

# I4: funnel comparison (계좌개설 vs 회원가입 signup→acct rate)
funnel_rates = []
for _, row in obj_full.iterrows():
    stage_pairs_f = [
        ("install","signup"), ("signup","account_open"),
        ("account_open","first_trade"), ("first_trade","repeat_use"), ("repeat_use","auto_transfer")
    ]
    funnel_rates.append({
        "objective": row["campaign_objective"],
        **{f"{a}_{b}": row[b]/row[a]*100 if row[a] else 0 for a, b in stage_pairs_f}
    })
fr = pd.DataFrame(funnel_rates)
fig = go.Figure()
stage_lbls = ["설치→가입","가입→계좌","계좌→첫거래","첫거래→반복","반복→자동이체"]
stage_cols  = ["install_signup","signup_account_open","account_open_first_trade","first_trade_repeat_use","repeat_use_auto_transfer"]
for i, row in fr.iterrows():
    fig.add_trace(go.Scatter(x=stage_lbls, y=[row[c] for c in stage_cols],
        name=row["objective"], mode="lines+markers",
        line=dict(color=PALETTE[i], width=2), marker=dict(size=7)))
plotly_layout(fig, 180)
fig.update_yaxes(ticksuffix="%")
mini_charts[3] = fig

# I5: top5/bot5 CPA chart
camp_all = df_raw.groupby("campaign_id").agg(cost=("cost","sum"), account_open=("account_open","sum")).reset_index()
camp_all = camp_all[camp_all["account_open"]>10].copy()
camp_all["CPA"] = camp_all["cost"] / camp_all["account_open"]
top5_m = camp_all.nsmallest(5,"CPA")
bot5_m = camp_all.nlargest(5,"CPA")
comb = pd.concat([top5_m.assign(rank="Top5"), bot5_m.assign(rank="Bottom5")])
fig = go.Figure(go.Bar(
    x=comb["campaign_id"].str.split("_").str[-2:].str.join("_"),
    y=comb["CPA"], marker_color=[GREEN]*5+[RED]*5, showlegend=False,
    text=comb["CPA"].apply(lambda x: f"₩{x:,.0f}"), textposition="outside",
))
plotly_layout(fig, 180)
fig.update_yaxes(tickprefix="₩", tickformat=",")
mini_charts[4] = fig

# I6: monthly CPA
fig = go.Figure(go.Scatter(x=mon_full["month"], y=mon_full["CPA"],
    mode="lines+markers", fill="tozeroy", fillcolor=f"rgba(0,210,255,0.08)",
    line=dict(color=CYAN, width=2), marker=dict(size=6, color=CYAN)))
plotly_layout(fig, 180)
fig.update_xaxes(dtick=2)
fig.update_yaxes(tickprefix="₩", tickformat=",")
mini_charts[5] = fig

# I7: DOW CPA
fig = go.Figure(go.Bar(x=dow_grp["day"], y=dow_grp["CPA"],
    marker_color=[GREEN if x < 1900 else GOLD if x < 1960 else RED for x in dow_grp["CPA"]],
    showlegend=False, text=dow_grp["CPA"].apply(lambda x: f"₩{x:,.0f}"), textposition="outside"))
plotly_layout(fig, 180)
fig.update_yaxes(tickprefix="₩", tickformat=",", range=[1700, 2100])
mini_charts[6] = fig

# I8: scatter daily cost vs CPA
fig = go.Figure(go.Scatter(x=daily["cost"], y=daily["CPA"],
    mode="markers", marker=dict(color=CYAN, size=5, opacity=0.4),
    hovertemplate="비용: ₩%{x:,.0f}<br>CPA: ₩%{y:,.0f}<extra></extra>"))
plotly_layout(fig, 180)
fig.update_xaxes(tickprefix="₩", tickformat=",")
fig.update_yaxes(tickprefix="₩", tickformat=",")
mini_charts[7] = fig

# I9: cross channel x format
cross_s = cross.sort_values("CPA")
fig = go.Figure(go.Bar(
    y=cross_s["channel"] + " × " + cross_s["creative_format"],
    x=cross_s["CPA"], orientation="h",
    marker=dict(color=cross_s["CPA"], colorscale=[[0,GREEN],[0.5,GOLD],[1,RED]], showscale=False),
    text=cross_s["CPA"].apply(lambda x: f"₩{x:,.0f}"), textposition="outside",
))
plotly_layout(fig, 260)
fig.update_xaxes(visible=False)
mini_charts[8] = fig

# I10: referral rate
fig = go.Figure(go.Bar(x=ref["channel"], y=ref["ref_rate"],
    marker_color=[CYAN, GOLD, GREEN], showlegend=False,
    text=ref["ref_rate"].apply(lambda x: f"{x:.2f}%"), textposition="outside"))
plotly_layout(fig, 180)
fig.update_yaxes(ticksuffix="%", range=[0, ref["ref_rate"].max()*1.3])
mini_charts[9] = fig

# Render insight cards
for i in range(0, 10, 2):
    c1, c2 = st.columns(2)
    for col, idx in zip([c1, c2], [i, i+1]):
        if idx >= len(insights):
            break
        ins = insights[idx]
        with col:
            # Text card
            st.markdown(f"""
            <div class="insight-card">
              <div class="insight-title">#{ins['num']} — {ins['title']}</div>
              <div class="insight-stat">{ins['stat']}</div>
              <div class="insight-body">{ins['body']}</div>
              <div class="insight-action">{ins['action']}</div>
            </div>
            """, unsafe_allow_html=True)
            # Mini chart
            if idx in mini_charts:
                st.plotly_chart(mini_charts[idx], use_container_width=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='margin-top:4rem;padding-top:1.5rem;border-top:1px solid #1C2333;
text-align:center;font-size:0.75rem;color:#8892A4'>
  핀테크 마케팅 대시보드 · 2025 캠페인 분석 리포트 · 데이터 시각화 과제
</div>
""", unsafe_allow_html=True)
