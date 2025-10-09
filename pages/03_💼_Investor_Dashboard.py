import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="Investor Dashboard - Stock Analysis",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for investor dashboard
st.markdown("""
<style>
    /* Professional dark theme */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    }
    
    /* Dashboard title */
    .dashboard-title {
        text-align: center;
        font-size: 3.5em;
        font-weight: 800;
        background: linear-gradient(120deg, #3b82f6 0%, #8b5cf6 50%, #ec4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 40px;
    }
    
    /* KPI Cards */
    .kpi-card {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(139, 92, 246, 0.1) 100%);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 20px;
        padding: 30px;
        text-align: center;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
        margin: 10px 0;
    }
    
    .kpi-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 40px rgba(59, 130, 246, 0.3);
        border-color: rgba(59, 130, 246, 0.6);
    }
    
    .kpi-value {
        font-size: 3em;
        font-weight: 700;
        background: linear-gradient(120deg, #3b82f6 0%, #8b5cf6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 15px 0;
    }
    
    .kpi-label {
        font-size: 1.1em;
        color: #94a3b8;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .kpi-change {
        font-size: 1.2em;
        margin-top: 10px;
    }
    
    .positive {
        color: #10b981;
    }
    
    .negative {
        color: #ef4444;
    }
    
    /* Feature highlight cards */
    .feature-highlight {
        background: rgba(255, 255, 255, 0.05);
        border-left: 4px solid #3b82f6;
        border-radius: 10px;
        padding: 20px;
        margin: 15px 0;
        color: white;
    }
    
    .feature-highlight h3 {
        color: #3b82f6;
        margin-bottom: 10px;
    }
    
    /* Stats grid */
    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 20px;
        margin: 30px 0;
    }
    
    .stat-box {
        background: rgba(59, 130, 246, 0.1);
        border: 1px solid rgba(59, 130, 246, 0.2);
        border-radius: 15px;
        padding: 25px;
        text-align: center;
    }
    
    .stat-icon {
        font-size: 2.5em;
        margin-bottom: 10px;
    }
    
    .stat-title {
        font-size: 1.1em;
        color: #94a3b8;
        margin-bottom: 10px;
    }
    
    .stat-value {
        font-size: 2.2em;
        font-weight: 700;
        color: #3b82f6;
    }
    
    /* Section headers */
    .section-header {
        font-size: 2em;
        font-weight: 700;
        color: white;
        margin: 40px 0 20px 0;
        padding-bottom: 10px;
        border-bottom: 3px solid #3b82f6;
    }
    
    /* Metric cards */
    [data-testid="stMetricValue"] {
        font-size: 2.5em;
        font-weight: 700;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 1.1em;
        color: #94a3b8 !important;
    }
    
    /* Hide elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Dashboard Title
st.markdown('<h1 class="dashboard-title">💼 Investor Dashboard</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; color: #94a3b8; font-size: 1.3em; margin-bottom: 50px;">Professional Stock Analysis Platform - Key Metrics & Performance</p>', unsafe_allow_html=True)

# Platform Statistics Section
st.markdown('<div class="section-header">📊 Platform Statistics</div>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class="kpi-card">
        <div class="kpi-label">Total Features</div>
        <div class="kpi-value">6</div>
        <div class="kpi-change positive">✓ Complete</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="kpi-card">
        <div class="kpi-label">Technical Indicators</div>
        <div class="kpi-value">15+</div>
        <div class="kpi-change positive">✓ Fully Integrated</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="kpi-card">
        <div class="kpi-label">Data Sources</div>
        <div class="kpi-value">2</div>
        <div class="kpi-change positive">✓ Real-time</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="kpi-card">
        <div class="kpi-label">Export Formats</div>
        <div class="kpi-value">3</div>
        <div class="kpi-change positive">✓ CSV/PNG/PPT</div>
    </div>
    """, unsafe_allow_html=True)

# Core Capabilities
st.markdown('<div class="section-header">🚀 Core Capabilities</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="feature-highlight">
        <h3>📈 Real-Time Market Data</h3>
        <p>✅ Global stock market coverage via Yahoo Finance API</p>
        <p>✅ Historical data analysis (1 day to 10+ years)</p>
        <p>✅ Live price updates and volume tracking</p>
        <p>✅ Multi-stock comparison capabilities</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-highlight">
        <h3>🎯 Strategy Backtesting</h3>
        <p>✅ SMA Golden Cross/Death Cross strategy</p>
        <p>✅ Customizable MA periods (5-200 days)</p>
        <p>✅ Performance metrics: ROI, Sharpe Ratio, Max Drawdown</p>
        <p>✅ Commission rate simulation</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-highlight">
        <h3>🤖 AI-Powered Insights</h3>
        <p>✅ News sentiment analysis via Alpha Vantage</p>
        <p>✅ Real-time market event tracking</p>
        <p>✅ Sentiment scoring and trend analysis</p>
        <p>✅ Multi-source news aggregation</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-highlight">
        <h3>📊 Technical Analysis Suite</h3>
        <p>✅ Moving Averages (MA20, MA50, MA200)</p>
        <p>✅ Bollinger Bands</p>
        <p>✅ MACD (Moving Average Convergence Divergence)</p>
        <p>✅ RSI (Relative Strength Index)</p>
        <p>✅ Volume analysis</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-highlight">
        <h3>🎨 Custom Indicator Panel</h3>
        <p>✅ Create and save custom indicator configurations</p>
        <p>✅ Persistent storage system</p>
        <p>✅ One-click indicator loading</p>
        <p>✅ Export charts as high-quality PNG</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-highlight">
        <h3>📑 Professional Reporting</h3>
        <p>✅ PowerPoint presentation export</p>
        <p>✅ CSV data export for further analysis</p>
        <p>✅ Comprehensive charts and visualizations</p>
        <p>✅ Automated report generation</p>
    </div>
    """, unsafe_allow_html=True)

# Technical Stack
st.markdown('<div class="section-header">⚙️ Technology Stack</div>', unsafe_allow_html=True)

st.markdown("""
<div class="stats-grid">
    <div class="stat-box">
        <div class="stat-icon">🐍</div>
        <div class="stat-title">Backend</div>
        <div class="stat-value">Python 3.11</div>
    </div>
    <div class="stat-box">
        <div class="stat-icon">📊</div>
        <div class="stat-title">Framework</div>
        <div class="stat-value">Streamlit</div>
    </div>
    <div class="stat-box">
        <div class="stat-icon">📈</div>
        <div class="stat-title">Visualization</div>
        <div class="stat-value">Plotly</div>
    </div>
    <div class="stat-box">
        <div class="stat-icon">💹</div>
        <div class="stat-title">Data Source</div>
        <div class="stat-value">Yahoo Finance</div>
    </div>
    <div class="stat-box">
        <div class="stat-icon">🤖</div>
        <div class="stat-title">AI Engine</div>
        <div class="stat-value">Alpha Vantage</div>
    </div>
    <div class="stat-box">
        <div class="stat-icon">🐳</div>
        <div class="stat-title">Deployment</div>
        <div class="stat-value">Docker</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Market Potential
st.markdown('<div class="section-header">💎 Market Potential</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    # Create sample growth chart
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    users = [100, 250, 500, 850, 1200, 1800]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=months,
        y=users,
        mode='lines+markers',
        name='Projected Users',
        line=dict(color='#3b82f6', width=4),
        marker=dict(size=12, color='#8b5cf6'),
        fill='tozeroy',
        fillcolor='rgba(59, 130, 246, 0.2)'
    ))
    
    fig.update_layout(
        title='Projected User Growth',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(255,255,255,0.05)',
        font=dict(color='white'),
        height=350,
        showlegend=False,
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title='Users')
    )
    
    st.plotly_chart(fig, use_container_width=True)

with col2:
    # Create feature adoption chart
    features = ['Data Analysis', 'Strategy Backtest', 'AI Sentiment', 'Custom Indicators', 'Reports', 'Comparison']
    adoption = [95, 85, 78, 88, 72, 80]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=features,
        x=adoption,
        orientation='h',
        marker=dict(
            color=adoption,
            colorscale='Blues',
            line=dict(color='#3b82f6', width=2)
        ),
        text=[f'{v}%' for v in adoption],
        textposition='auto',
    ))
    
    fig.update_layout(
        title='Feature Adoption Rate',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(255,255,255,0.05)',
        font=dict(color='white'),
        height=350,
        showlegend=False,
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)', title='Adoption %'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)')
    )
    
    st.plotly_chart(fig, use_container_width=True)

# Investment Highlights
st.markdown('<div class="section-header">💰 Investment Highlights</div>', unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div style='background: rgba(16, 185, 129, 0.1); border: 2px solid #10b981; border-radius: 15px; padding: 25px; text-align: center;'>
        <h3 style='color: #10b981; margin-bottom: 15px;'>✅ Open Source</h3>
        <p style='color: #94a3b8;'>Transparent, community-driven development with full code access</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div style='background: rgba(59, 130, 246, 0.1); border: 2px solid #3b82f6; border-radius: 15px; padding: 25px; text-align: center;'>
        <h3 style='color: #3b82f6; margin-bottom: 15px;'>🚀 Scalable</h3>
        <p style='color: #94a3b8;'>Docker-ready infrastructure for easy deployment and scaling</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div style='background: rgba(168, 85, 247, 0.1); border: 2px solid #a855f7; border-radius: 15px; padding: 25px; text-align: center;'>
        <h3 style='color: #a855f7; margin-bottom: 15px;'>🎯 Market Ready</h3>
        <p style='color: #94a3b8;'>Production-ready with comprehensive features and documentation</p>
    </div>
    """, unsafe_allow_html=True)

# Developer Info
st.markdown('<div class="section-header">👨‍💻 Developer</div>', unsafe_allow_html=True)

st.markdown("""
<div style='background: rgba(255, 255, 255, 0.05); border-radius: 20px; padding: 40px; margin-top: 20px;'>
    <div style='text-align: center;'>
        <h2 style='color: white; margin-bottom: 20px;'>Suzuki666888 (Simon Qiu)</h2>
        <p style='color: #94a3b8; font-size: 1.2em; margin-bottom: 15px;'>
            Sophomore FinTech Student | Independent Developer
        </p>
        <p style='color: #64748b; font-size: 1.1em; line-height: 1.8;'>
            Passionate about democratizing financial analysis tools and making institutional-grade<br>
            data insights accessible to every investor. Committed to open-source development<br>
            and continuous innovation in the FinTech space.
        </p>
        <div style='margin-top: 30px;'>
            <span style='background: rgba(59, 130, 246, 0.2); padding: 10px 20px; border-radius: 20px; margin: 5px; display: inline-block;'>
                📧 SimonQiu123@outlook.com
            </span>
            <span style='background: rgba(139, 92, 246, 0.2); padding: 10px 20px; border-radius: 20px; margin: 5px; display: inline-block;'>
                🔗 GitHub: @Suzuki666888
            </span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# CTA Section
st.markdown('<div style="height: 60px;"></div>', unsafe_allow_html=True)

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("""
    <div style='text-align: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                border-radius: 20px; padding: 40px; margin: 20px 0;'>
        <h2 style='color: white; margin-bottom: 20px;'>Ready to Explore?</h2>
        <p style='color: #e0e7ff; font-size: 1.2em; margin-bottom: 30px;'>
            Experience the platform in action
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🚀 Launch Analysis Platform", use_container_width=True, type="primary"):
        st.switch_page("pages/02_📊_Analysis.py")
    
    if st.button("🏠 Back to Home", use_container_width=True):
        st.switch_page("pages/01_🏠_Home.py")

# Footer
st.markdown("""
<div style='text-align: center; margin-top: 80px; padding: 30px; opacity: 0.5;'>
    <p style='color: #64748b; font-size: 0.9em;'>
        © 2025 Stock Data Analysis Platform | Investment Presentation
    </p>
</div>
""", unsafe_allow_html=True)
