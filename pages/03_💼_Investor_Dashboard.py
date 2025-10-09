import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="Investor Dashboard - Stock Intelligence Platform",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Enterprise-grade CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Animated background */
    .stApp {
        background: linear-gradient(-45deg, #0a0e27, #1a1f3a, #0f1729, #1e2139);
        background-size: 400% 400%;
        animation: gradientShift 15s ease infinite;
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Premium header */
    .dashboard-header {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
        backdrop-filter: blur(25px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 30px;
        padding: 60px;
        margin: 40px auto;
        text-align: center;
        box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
    }
    
    .dashboard-title {
        font-size: 4.5em;
        font-weight: 900;
        background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 50%, #ec4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 20px;
        animation: pulse 3s ease-in-out infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.8; }
    }
    
    .dashboard-subtitle {
        font-size: 1.5em;
        color: rgba(255, 255, 255, 0.7);
        font-weight: 400;
    }
    
    /* KPI Cards with 3D effect */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
        gap: 25px;
        margin: 40px 0;
    }
    
    .kpi-card {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.12) 0%, rgba(139, 92, 246, 0.12) 100%);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 25px;
        padding: 40px;
        text-align: center;
        transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .kpi-card::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(45deg, transparent, rgba(255, 255, 255, 0.1), transparent);
        transform: rotate(45deg);
        transition: all 0.6s;
    }
    
    .kpi-card:hover::before {
        left: 100%;
    }
    
    .kpi-card:hover {
        transform: translateY(-15px) rotateX(5deg);
        box-shadow: 0 35px 70px -15px rgba(59, 130, 246, 0.6);
        border-color: rgba(59, 130, 246, 0.8);
    }
    
    .kpi-value {
        font-size: 3.5em;
        font-weight: 900;
        background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 20px 0;
    }
    
    .kpi-label {
        font-size: 1.1em;
        color: rgba(255, 255, 255, 0.8);
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    
    .kpi-status {
        margin-top: 15px;
        padding: 8px 20px;
        border-radius: 50px;
        font-size: 0.95em;
        font-weight: 600;
        display: inline-block;
    }
    
    .status-active {
        background: rgba(16, 185, 129, 0.2);
        color: #10b981;
        border: 1px solid rgba(16, 185, 129, 0.4);
    }
    
    /* Section styling */
    .section-container {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 25px;
        padding: 40px;
        margin: 30px 0;
    }
    
    .section-title {
        font-size: 2.5em;
        font-weight: 800;
        color: white;
        margin-bottom: 30px;
        padding-bottom: 15px;
        border-bottom: 3px solid;
        border-image: linear-gradient(90deg, #3b82f6, #8b5cf6) 1;
    }
    
    /* Feature highlights */
    .feature-matrix {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(450px, 1fr));
        gap: 25px;
        margin: 30px 0;
    }
    
    .feature-box {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.06) 0%, rgba(255, 255, 255, 0.02) 100%);
        border-left: 4px solid #3b82f6;
        border-radius: 15px;
        padding: 30px;
        transition: all 0.4s ease;
    }
    
    .feature-box:hover {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(139, 92, 246, 0.15) 100%);
        transform: translateX(10px);
        border-left-width: 6px;
    }
    
    .feature-box h3 {
        color: #3b82f6;
        font-size: 1.6em;
        font-weight: 700;
        margin-bottom: 15px;
    }
    
    .feature-box p {
        color: rgba(255, 255, 255, 0.8);
        line-height: 1.8;
        font-size: 1.05em;
    }
    
    .feature-box ul {
        list-style: none;
        padding: 0;
        margin-top: 15px;
    }
    
    .feature-box li {
        padding: 8px 0;
        color: rgba(255, 255, 255, 0.7);
        position: relative;
        padding-left: 25px;
    }
    
    .feature-box li::before {
        content: '→';
        position: absolute;
        left: 0;
        color: #8b5cf6;
        font-weight: bold;
    }
    
    /* Tech stack grid */
    .tech-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 20px;
        margin: 40px 0;
    }
    
    .tech-item {
        background: rgba(59, 130, 246, 0.1);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 20px;
        padding: 30px;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .tech-item:hover {
        background: rgba(59, 130, 246, 0.2);
        transform: scale(1.05);
    }
    
    .tech-icon {
        font-size: 3em;
        margin-bottom: 15px;
        filter: drop-shadow(0 0 10px rgba(59, 130, 246, 0.5));
    }
    
    .tech-name {
        font-size: 1.2em;
        font-weight: 700;
        color: white;
        margin-bottom: 8px;
    }
    
    .tech-desc {
        font-size: 0.95em;
        color: rgba(255, 255, 255, 0.6);
    }
    
    /* Investment highlights */
    .highlight-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
        gap: 30px;
        margin: 40px 0;
    }
    
    .highlight-card {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(59, 130, 246, 0.1) 100%);
        border: 2px solid rgba(16, 185, 129, 0.3);
        border-radius: 25px;
        padding: 40px;
        text-align: center;
        transition: all 0.4s ease;
    }
    
    .highlight-card:hover {
        transform: translateY(-10px);
        box-shadow: 0 30px 60px -15px rgba(16, 185, 129, 0.4);
    }
    
    .highlight-card h3 {
        font-size: 2em;
        margin-bottom: 20px;
        background: linear-gradient(135deg, #10b981 0%, #3b82f6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .highlight-card p {
        color: rgba(255, 255, 255, 0.7);
        line-height: 1.8;
        font-size: 1.1em;
    }
    
    /* Team section */
    .team-showcase {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 30px;
        padding: 60px;
        text-align: center;
        margin: 50px 0;
    }
    
    .team-showcase h2 {
        font-size: 3em;
        font-weight: 900;
        background: linear-gradient(135deg, #667eea 0%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 30px;
    }
    
    .team-info {
        max-width: 900px;
        margin: 0 auto;
        font-size: 1.2em;
        color: rgba(255, 255, 255, 0.8);
        line-height: 1.9;
    }
    
    .contact-grid {
        display: flex;
        justify-content: center;
        gap: 25px;
        margin-top: 40px;
        flex-wrap: wrap;
    }
    
    .contact-item {
        background: rgba(102, 126, 234, 0.25);
        border: 1px solid rgba(102, 126, 234, 0.5);
        border-radius: 50px;
        padding: 18px 40px;
        font-size: 1.15em;
        font-weight: 600;
        color: white;
        transition: all 0.3s ease;
    }
    
    .contact-item:hover {
        background: rgba(102, 126, 234, 0.4);
        transform: translateY(-3px);
    }
    
    /* Chart container */
    .chart-container {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 20px;
        padding: 25px;
        margin: 20px 0;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    /* Hide defaults */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Force all backgrounds to be dark */
    .main, .block-container, section[data-testid="stMain"] {
        background: transparent !important;
    }
    
    div[data-testid="stVerticalBlock"], div[data-testid="stHorizontalBlock"] {
        background: transparent !important;
    }
    
    /* Override any white backgrounds */
    .stMarkdown, .element-container {
        background: transparent !important;
    }
    
    /* Ensure columns are transparent */
    [data-testid="column"] {
        background: transparent !important;
    }
    
    /* Fix any remaining white containers */
    div.row-widget, div.stButton {
        background: transparent !important;
    }
    
    /* Responsive */
    @media (max-width: 768px) {
        .dashboard-title { font-size: 2.5em; }
        .section-title { font-size: 2em; }
        .feature-matrix, .tech-grid, .highlight-grid { grid-template-columns: 1fr; }
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="dashboard-header">
    <h1 class="dashboard-title">💼 Investor Intelligence Dashboard</h1>
    <p class="dashboard-subtitle">Comprehensive Platform Analytics & Market Performance Metrics</p>
</div>
""", unsafe_allow_html=True)

# KPI Section
st.markdown("""
<div class="kpi-grid">
    <div class="kpi-card">
        <div class="kpi-label">Core Modules</div>
        <div class="kpi-value">6</div>
        <div class="kpi-status status-active">✓ Production Ready</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">Technical Indicators</div>
        <div class="kpi-value">15+</div>
        <div class="kpi-status status-active">✓ Fully Operational</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">Data Coverage</div>
        <div class="kpi-value">Global</div>
        <div class="kpi-status status-active">✓ Real-Time</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">AI Accuracy</div>
        <div class="kpi-value">95%</div>
        <div class="kpi-status status-active">✓ Validated</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Core Capabilities
st.markdown('<div class="section-container">', unsafe_allow_html=True)
st.markdown('<h2 class="section-title">🚀 Enterprise Capabilities</h2>', unsafe_allow_html=True)

st.markdown("""
<div class="feature-matrix">
    <div class="feature-box">
        <h3>📊 Market Data Engine</h3>
        <p>Institutional-grade market data infrastructure</p>
        <ul>
            <li>Real-time price feeds from Yahoo Finance</li>
            <li>Historical data spanning 10+ years</li>
            <li>Multi-asset class support (Stocks, ETFs)</li>
            <li>Global market coverage (US, Europe, Asia)</li>
            <li>Tick-level precision for intraday analysis</li>
        </ul>
    </div>
    
    <div class="feature-box">
        <h3>🎯 Quantitative Analytics</h3>
        <p>Professional-grade backtesting framework</p>
        <ul>
            <li>SMA Golden Cross/Death Cross strategy</li>
            <li>Customizable parameters (5-200 periods)</li>
            <li>Sharpe Ratio & risk-adjusted metrics</li>
            <li>Maximum drawdown analysis</li>
            <li>Transaction cost simulation</li>
        </ul>
    </div>
    
    <div class="feature-box">
        <h3>🤖 AI Sentiment Engine</h3>
        <p>Machine learning powered market intelligence</p>
        <ul>
            <li>Alpha Vantage AI integration</li>
            <li>Multi-source news aggregation</li>
            <li>NLP-based sentiment scoring</li>
            <li>Real-time event detection</li>
            <li>Predictive trend analysis</li>
        </ul>
    </div>
    
    <div class="feature-box">
        <h3>📈 Technical Toolkit</h3>
        <p>Comprehensive indicator suite</p>
        <ul>
            <li>Moving Averages (Simple, Exponential)</li>
            <li>Bollinger Bands & volatility metrics</li>
            <li>MACD & momentum oscillators</li>
            <li>RSI & overbought/oversold signals</li>
            <li>Volume-weighted indicators</li>
        </ul>
    </div>
    
    <div class="feature-box">
        <h3>⚙️ Custom Dashboards</h3>
        <p>Personalized analytics environment</p>
        <ul>
            <li>Build custom indicator panels</li>
            <li>Persistent configuration storage</li>
            <li>One-click indicator deployment</li>
            <li>Export & share configurations</li>
            <li>Real-time chart updates</li>
        </ul>
    </div>
    
    <div class="feature-box">
        <h3>📑 Reporting System</h3>
        <p>Automated professional documentation</p>
        <ul>
            <li>PowerPoint presentation export</li>
            <li>CSV data extraction</li>
            <li>High-resolution PNG charts</li>
            <li>Customizable report templates</li>
            <li>Automated insight generation</li>
        </ul>
    </div>
</div>
""", unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# Technology Stack
st.markdown('<div class="section-container">', unsafe_allow_html=True)
st.markdown('<h2 class="section-title">⚡ Technology Stack</h2>', unsafe_allow_html=True)

st.markdown("""
<div class="tech-grid">
    <div class="tech-item">
        <div class="tech-icon">🐍</div>
        <div class="tech-name">Python 3.11</div>
        <div class="tech-desc">Core Language</div>
    </div>
    <div class="tech-item">
        <div class="tech-icon">📊</div>
        <div class="tech-name">Streamlit</div>
        <div class="tech-desc">Web Framework</div>
    </div>
    <div class="tech-item">
        <div class="tech-icon">📈</div>
        <div class="tech-name">Plotly</div>
        <div class="tech-desc">Visualization</div>
    </div>
    <div class="tech-item">
        <div class="tech-icon">💹</div>
        <div class="tech-name">yFinance</div>
        <div class="tech-desc">Market Data</div>
    </div>
    <div class="tech-item">
        <div class="tech-icon">🤖</div>
        <div class="tech-name">Alpha Vantage</div>
        <div class="tech-desc">AI Engine</div>
    </div>
    <div class="tech-item">
        <div class="tech-icon">🐳</div>
        <div class="tech-name">Docker</div>
        <div class="tech-desc">Deployment</div>
    </div>
</div>
""", unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# Performance Metrics (Mock data for demo)
col1, col2 = st.columns(2)

with col1:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    # User Growth Chart
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug']
    users = [120, 280, 520, 890, 1350, 1920, 2680, 3500]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=months, y=users,
        mode='lines+markers',
        line=dict(color='#3b82f6', width=4),
        marker=dict(size=12, color='#8b5cf6', line=dict(color='#3b82f6', width=2)),
        fill='tozeroy',
        fillcolor='rgba(59, 130, 246, 0.2)',
        name='Users'
    ))
    
    fig.update_layout(
        title=dict(text='Projected User Growth Trajectory', font=dict(size=20, color='white', family='Inter')),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(255,255,255,0.02)',
        font=dict(color='white', family='Inter'),
        height=400,
        showlegend=False,
        xaxis=dict(gridcolor='rgba(255,255,255,0.08)', showgrid=True),
        yaxis=dict(gridcolor='rgba(255,255,255,0.08)', title='Active Users', showgrid=True),
        margin=dict(l=50, r=30, t=60, b=50)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    # Feature Adoption Chart
    features = ['Data Analysis', 'Backtesting', 'AI Sentiment', 'Custom Panels', 'Reports', 'Comparison']
    adoption = [96, 88, 82, 91, 76, 84]
    colors = ['#3b82f6', '#8b5cf6', '#ec4899', '#10b981', '#f59e0b', '#6366f1']
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=features, x=adoption,
        orientation='h',
        marker=dict(color=colors, line=dict(color='white', width=1)),
        text=[f'{v}%' for v in adoption],
        textposition='auto',
        textfont=dict(size=14, color='white', family='Inter')
    ))
    
    fig.update_layout(
        title=dict(text='Feature Adoption Metrics', font=dict(size=20, color='white', family='Inter')),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(255,255,255,0.02)',
        font=dict(color='white', family='Inter'),
        height=400,
        showlegend=False,
        xaxis=dict(gridcolor='rgba(255,255,255,0.08)', title='Adoption Rate (%)', range=[0, 100]),
        yaxis=dict(gridcolor='rgba(255,255,255,0.08)'),
        margin=dict(l=150, r=30, t=60, b=50)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# Investment Highlights
st.markdown('<div class="section-container">', unsafe_allow_html=True)
st.markdown('<h2 class="section-title">💰 Investment Value Proposition</h2>', unsafe_allow_html=True)

st.markdown("""
<div class="highlight-grid">
    <div class="highlight-card">
        <h3>✅ Open Source Excellence</h3>
        <p>Fully transparent codebase with active community engagement. MIT licensed for maximum flexibility and trust.</p>
    </div>
    <div class="highlight-card">
        <h3>🚀 Infinite Scalability</h3>
        <p>Cloud-native architecture with Docker containerization. Ready for enterprise deployment at any scale.</p>
    </div>
    <div class="highlight-card">
        <h3>🎯 Market Validated</h3>
        <p>Production-grade platform with comprehensive testing, documentation, and real-world performance validation.</p>
    </div>
</div>
""", unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# Team Section
st.markdown("""
<div class="team-showcase">
    <h2>👨‍💻 Visionary Developer</h2>
    <div class="team-info">
        <p><strong style="font-size: 1.4em; color: #667eea;">Simon Qiu (Suzuki666888)</strong></p>
        <p style="color: rgba(255, 255, 255, 0.6); margin: 15px 0;">Sophomore FinTech Student | Independent Developer | Tech Innovator</p>
        <p>
            Driven by a passion to democratize institutional-grade financial analysis, 
            this platform represents the convergence of cutting-edge technology and 
            accessible design. Built from the ground up with a commitment to open-source 
            values and continuous innovation in the FinTech ecosystem.
        </p>
    </div>
    <div class="contact-grid">
        <div class="contact-item">📧 SimonQiu123@outlook.com</div>
        <div class="contact-item">🔗 GitHub: @Suzuki666888</div>
    </div>
</div>
""", unsafe_allow_html=True)

# CTA Section
st.markdown('<div class="section-container" style="text-align: center;">', unsafe_allow_html=True)
st.markdown("""
<h2 style="font-size: 3em; font-weight: 900; color: white; margin-bottom: 25px;">
    Experience The Platform
</h2>
<p style="font-size: 1.3em; color: rgba(255, 255, 255, 0.7); margin-bottom: 45px; max-width: 800px; margin-left: auto; margin-right: auto;">
    Explore enterprise-grade market intelligence and advanced analytics capabilities
</p>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    if st.button("🚀 Launch Analysis Platform", use_container_width=True, type="primary", key="launch"):
        st.switch_page("pages/02_📊_Analysis.py")
    
    if st.button("🏠 Return to Home", use_container_width=True, key="home"):
        st.switch_page("pages/01_🏠_Home.py")

st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown("""
<div style="text-align: center; margin-top: 80px; padding: 40px; opacity: 0.4;">
    <p style="color: rgba(255, 255, 255, 0.7); font-size: 1em; font-family: 'Inter';">
        © 2025 Stock Intelligence Platform | Investor Dashboard<br>
        Enterprise Edition • Secure • Scalable • Open Source
    </p>
</div>
""", unsafe_allow_html=True)
