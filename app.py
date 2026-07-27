import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
import random
import os

st.set_page_config(
    page_title="Freelance Analytics",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ===== CYBERPUNK CSS =====
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', system-ui, sans-serif !important;
    }

    body {
        background: #050505 !important;
    }
    .stApp {
        background: linear-gradient(180deg, #050505 0%, #0a0a0a 100%) !important;
    }

    /* Header */
    .cyber-header {
        text-align: center;
        padding: 2rem 0 1.5rem;
        border-bottom: 1px solid rgba(255,0,51,0.2);
        margin-bottom: 2rem;
    }
    .cyber-header h1 {
        font-size: 3rem;
        font-weight: 900;
        letter-spacing: -0.04em;
        margin: 0;
        background: linear-gradient(135deg, #ff0033, #ff3366, #ff0033);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-size: 200% 200%;
        animation: gradientMove 4s ease infinite;
    }
    @keyframes gradientMove {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }
    .cyber-header p {
        color: #444;
        font-size: 0.9rem;
        margin-top: 0.5rem;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        font-weight: 500;
    }

    /* Neon cards */
    .neon-card {
        background: linear-gradient(145deg, #0c0c0c, #080808);
        border: 1px solid #1a1a1a;
        border-radius: 16px;
        padding: 28px 24px;
        text-align: center;
        position: relative;
        overflow: hidden;
        transition: all 0.4s ease;
    }
    .neon-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 2px;
        background: linear-gradient(90deg, transparent, #ff0033, transparent);
        opacity: 0.6;
    }
    .neon-card:hover {
        transform: translateY(-4px);
        border-color: rgba(255,0,51,0.3);
        box-shadow: 0 0 40px rgba(255,0,51,0.08), 0 8px 32px rgba(0,0,0,0.4);
    }
    .neon-value {
        font-size: 2.8rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1;
        letter-spacing: -0.02em;
    }
    .neon-label {
        color: #555;
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 0.2em;
        margin-top: 12px;
        font-weight: 600;
    }

    /* Section titles */
    .cyber-title {
        color: #ffffff;
        font-size: 1.1rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin: 2rem 0 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid rgba(255,0,51,0.15);
    }

    /* Chart box */
    .chart-box {
        background: #0a0a0a;
        border: 1px solid #151515;
        border-radius: 16px;
        padding: 20px;
        transition: border-color 0.3s;
    }
    .chart-box:hover {
        border-color: rgba(255,0,51,0.1);
    }

    /* Custom table */
    .cyber-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.9rem;
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid #1a1a1a;
    }
    .cyber-table th {
        background: #111111;
        color: #ff0033;
        font-weight: 700;
        text-transform: uppercase;
        font-size: 0.75rem;
        letter-spacing: 0.08em;
        padding: 14px 16px;
        text-align: left;
        border-bottom: 1px solid #222;
    }
    .cyber-table td {
        background: #0c0c0c;
        color: #e0e0e0;
        padding: 12px 16px;
        border-bottom: 1px solid #151515;
        font-weight: 400;
    }
    .cyber-table tr:nth-child(even) td {
        background: #090909;
    }
    .cyber-table tr:hover td {
        background: #151515;
        color: #ffffff;
    }

    /* Filter bar */
    .filter-bar {
        background: linear-gradient(145deg, #0c0c0c, #080808);
        border: 1px solid #1a1a1a;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 2rem;
    }

    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        background: #0a0a0a;
        border-radius: 12px;
        padding: 4px;
        border: 1px solid #1a1a1a;
    }
    .stTabs [data-baseweb="tab"] {
        color: #555 !important;
        font-weight: 600;
        font-size: 0.85rem;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        border-radius: 8px;
        padding: 10px 24px;
        border: none !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #ff0033, #cc0029) !important;
        color: #ffffff !important;
    }

    /* Download button */
    .stDownloadButton button {
        background: linear-gradient(135deg, #ff0033, #cc0029) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 14px 32px !important;
        font-weight: 700 !important;
        font-size: 0.85rem !important;
        letter-spacing: 0.05em !important;
        text-transform: uppercase !important;
        transition: all 0.3s !important;
    }
    .stDownloadButton button:hover {
        box-shadow: 0 0 30px rgba(255,0,51,0.3) !important;
        transform: translateY(-2px) !important;
    }
</style>
""", unsafe_allow_html=True)

# ===== LOAD DATA =====
@st.cache_data
def load_data():
    csv_path = "data/orders.csv"
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        df["date"] = pd.to_datetime(df["date"])
        return df
    np.random.seed(42)
    random.seed(42)
    n = 500
    platforms = ["FL.ru", "Kwork", "Upwork", "Fiverr"]
    categories = ["Web Development", "Design", "Copywriting", "SEO", "Mobile Apps", "Data Analysis", "Video Editing", "Marketing"]
    statuses = ["Open", "In Progress", "Completed", "Closed"]
    end = datetime(2026, 7, 27)
    start = end - timedelta(days=90)
    dates = [start + timedelta(days=random.randint(0, 90)) for _ in range(n)]
    df = pd.DataFrame({
        "id": range(1001, 1001 + n),
        "platform": np.random.choice(platforms, n, p=[0.35, 0.25, 0.25, 0.15]),
        "category": np.random.choice(categories, n),
        "budget": np.clip(np.random.lognormal(6.5, 1.2, n).astype(int), 50, 50000),
        "date": dates,
        "status": np.random.choice(statuses, n, p=[0.3, 0.25, 0.35, 0.1]),
        "responses": np.random.poisson(8, n)
    })
    df["date"] = pd.to_datetime(df["date"])
    return df

df = load_data()

# ===== HEADER =====
st.markdown("""
<div class="cyber-header">
    <h1>FREELANCE ANALYTICS</h1>
    <p>Real-time Market Intelligence</p>
</div>
""", unsafe_allow_html=True)

# ===== FILTER BAR =====
with st.container():
    st.markdown('<div class="filter-bar">', unsafe_allow_html=True)
    f1, f2, f3, f4, f5 = st.columns([2, 2, 2, 2, 2])
    with f1:
        platforms = st.multiselect("Platform", options=df["platform"].unique(), default=df["platform"].unique())
    with f2:
        categories = st.multiselect("Category", options=df["category"].unique(), default=df["category"].unique())
    with f3:
        status_filter = st.multiselect("Status", options=df["status"].unique(), default=df["status"].unique())
    with f4:
        min_budget, max_budget = st.slider("Budget", int(df["budget"].min()), int(df["budget"].max()), 
                                           (int(df["budget"].min()), int(df["budget"].max())))
    with f5:
        date_range = st.date_input("Date Range", (df["date"].min().date(), df["date"].max().date()), 
                                   min_value=df["date"].min().date(), max_value=df["date"].max().date())
    st.markdown('</div>', unsafe_allow_html=True)

# Apply filters
filtered_df = df[
    df["platform"].isin(platforms) &
    df["category"].isin(categories) &
    (df["budget"] >= min_budget) &
    (df["budget"] <= max_budget) &
    (df["date"] >= pd.Timestamp(date_range[0])) &
    (df["date"] <= pd.Timestamp(date_range[1])) &
    df["status"].isin(status_filter)
]

# ===== KPI CARDS =====
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f'<div class="neon-card"><div class="neon-value">{len(filtered_df):,}</div><div class="neon-label">Total Orders</div></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="neon-card"><div class="neon-value">${filtered_df["budget"].mean():,.0f}</div><div class="neon-label">Avg Budget</div></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="neon-card"><div class="neon-value">${filtered_df["budget"].sum():,.0f}</div><div class="neon-label">Total Market</div></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="neon-card"><div class="neon-value">{filtered_df["responses"].mean():.1f}</div><div class="neon-label">Avg Responses</div></div>', unsafe_allow_html=True)

# ===== TABS =====
tab1, tab2, tab3 = st.tabs(["OVERVIEW", "ANALYTICS", "DATA"])

with tab1:
    st.markdown('<div class="cyber-title">Market Overview</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="chart-box">', unsafe_allow_html=True)
        pc = filtered_df["platform"].value_counts().reset_index()
        pc.columns = ["Platform", "Count"]
        fig = px.pie(pc, values="Count", names="Platform", hole=0.6,
                     color_discrete_sequence=["#ff0033", "#cc0029", "#990020", "#660016"])
        fig.update_traces(textposition="outside", textinfo="percent+label", textfont_color="#ddd",
                          pull=[0.02]*len(pc), rotation=45)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#ddd", showlegend=False, margin=dict(t=10,b=10,l=10,r=10), height=360)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="chart-box">', unsafe_allow_html=True)
        cb = filtered_df.groupby("category")["budget"].sum().reset_index().sort_values("budget", ascending=True)
        fig = px.bar(cb, x="budget", y="category", orientation="h", color="budget",
                     color_continuous_scale=["#660016", "#990020", "#cc0029", "#ff0033"])
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#ddd", xaxis_title="Total Budget ($)", yaxis_title="",
                          coloraxis_showscale=False, margin=dict(t=10,b=10,l=10,r=10), height=360)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="cyber-title">Trends & Distribution</div>', unsafe_allow_html=True)
    c3, c4 = st.columns(2)
    with c3:
        st.markdown('<div class="chart-box">', unsafe_allow_html=True)
        do = filtered_df.groupby("date").size().reset_index(name="orders")
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=do["date"], y=do["orders"], mode="lines+markers",
            line=dict(color="#ff0033", width=3, shape="spline"),
            marker=dict(size=7, color="#cc0029", line=dict(color="#990020", width=2)),
            fill="tozeroy", fillcolor="rgba(255,0,51,0.08)"
        ))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#ddd", xaxis_title="Date", yaxis_title="Orders",
                          margin=dict(t=10,b=10,l=10,r=10), height=360, hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with c4:
        st.markdown('<div class="chart-box">', unsafe_allow_html=True)
        fig = px.histogram(filtered_df, x="budget", nbins=20, color_discrete_sequence=["#ff0033"])
        fig.update_traces(marker_line_color="#cc0029", marker_line_width=1.5, opacity=0.7)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#ddd", xaxis_title="Budget ($)", yaxis_title="Frequency",
                          margin=dict(t=10,b=10,l=10,r=10), height=360, bargap=0.15)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

with tab3:
    st.markdown('<div class="cyber-title">Order Records</div>', unsafe_allow_html=True)
    if len(filtered_df) > 0:
        dd = filtered_df.copy()
        dd["date"] = dd["date"].dt.strftime("%Y-%m-%d")
        dd = dd.sort_values("date", ascending=False).head(100)

        # Build custom HTML table
        rows = ""
        for _, row in dd.iterrows():
            rows += f"""
            <tr>
                <td>{row['id']}</td>
                <td>{row['platform']}</td>
                <td>{row['category']}</td>
                <td>${row['budget']:,}</td>
                <td>{row['date']}</td>
                <td><span style="color:{'#00ff88' if row['status']=='Completed' else '#ff0033' if row['status']=='Open' else '#ffaa00' if row['status']=='In Progress' else '#666'}">{row['status']}</span></td>
                <td>{row['responses']}</td>
            </tr>
            """

        table_html = f"""
        <table class="cyber-table">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Platform</th>
                    <th>Category</th>
                    <th>Budget</th>
                    <th>Date</th>
                    <th>Status</th>
                    <th>Responses</th>
                </tr>
            </thead>
            <tbody>
                {rows}
            </tbody>
        </table>
        """
        st.markdown(table_html, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        csv = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(label="Download CSV", data=csv, file_name="freelance_orders.csv", mime="text/csv")
    else:
        st.info("No orders match the selected filters.")

# ===== FOOTER =====
st.markdown("<div style='text-align:center; color:#333; font-size:0.7rem; padding:2rem 0 1rem; letter-spacing:0.1em; text-transform:uppercase;'>Built with Streamlit + Plotly</div>", unsafe_allow_html=True)
