import streamlit as st
import plotly.graph_objects as go
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Stock Analysis Platform - Enterprise Edition",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Enterprise-grade CSS with glassmorphism and advanced animations
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Main background with animated gradient */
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
    
    /* Glassmorphism hero section */
    .hero-container {
        position: relative;
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(20px);
        border-radius: 30px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 80px 60px;
        margin: 40px auto;
        max-width: 1400px;
        box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
    }
    
    .hero-title {
        font-size: 5.5em;
        font-weight: 900;
        line-height: 1.1;
        margin-bottom: 30px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        animation: titleFloat 3s ease-in-out infinite;
        text-align: center;
    }
    
    @keyframes titleFloat {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    .hero-subtitle {
        font-size: 1.8em;
        font-weight: 400;
        color: rgba(255, 255, 255, 0.8);
        text-align: center;
        margin-bottom: 50px;
        letter-spacing: 0.5px;
    }
    
    /* Floating particles background effect */
    .particles {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: 0;
    }
    
    /* Premium stats cards with glassmorphism */
    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
        gap: 25px;
        margin: 60px auto;
        max-width: 1400px;
    }
    
    .stat-card {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 25px;
        padding: 40px;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .stat-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
        transition: left 0.5s;
    }
    
    .stat-card:hover::before {
        left: 100%;
    }
    
    .stat-card:hover {
        transform: translateY(-15px) scale(1.02);
        box-shadow: 0 30px 60px -15px rgba(102, 126, 234, 0.5);
        border-color: rgba(102, 126, 234, 0.6);
    }
    
    .stat-number {
        font-size: 4em;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 15px 0;
        display: block;
    }
    
    .stat-label {
        font-size: 1.2em;
        color: rgba(255, 255, 255, 0.7);
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    
    .stat-description {
        font-size: 0.95em;
        color: rgba(255, 255, 255, 0.5);
        margin-top: 10px;
    }
    
    /* Premium feature cards */
    .features-section {
        max-width: 1400px;
        margin: 80px auto;
    }
    
    .section-title {
        font-size: 3.5em;
        font-weight: 800;
        text-align: center;
        margin-bottom: 60px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
        gap: 30px;
        margin-top: 40px;
    }
    
    .feature-card {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(255, 255, 255, 0.02) 100%);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 25px;
        padding: 45px;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .feature-card::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #667eea, #764ba2, #f093fb);
        transform: scaleX(0);
        transition: transform 0.4s ease;
    }
    
    .feature-card:hover::after {
        transform: scaleX(1);
    }
    
    .feature-card:hover {
        transform: translateY(-10px);
        border-color: rgba(102, 126, 234, 0.5);
        box-shadow: 0 25px 50px -12px rgba(102, 126, 234, 0.3);
    }
    
    .feature-icon {
        font-size: 4em;
        margin-bottom: 25px;
        display: inline-block;
        animation: iconFloat 3s ease-in-out infinite;
    }
    
    @keyframes iconFloat {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        50% { transform: translateY(-8px) rotate(5deg); }
    }
    
    .feature-title {
        font-size: 2em;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 20px;
    }
    
    .feature-description {
        font-size: 1.1em;
        color: rgba(255, 255, 255, 0.7);
        line-height: 1.8;
    }
    
    .feature-list {
        margin-top: 20px;
        padding-left: 0;
        list-style: none;
    }
    
    .feature-list li {
        padding: 10px 0;
        color: rgba(255, 255, 255, 0.8);
        font-size: 1.05em;
        position: relative;
        padding-left: 30px;
    }
    
    .feature-list li::before {
        content: '✓';
        position: absolute;
        left: 0;
        color: #667eea;
        font-weight: bold;
        font-size: 1.2em;
    }
    
    /* Premium CTA button */
    .cta-container {
        text-align: center;
        margin: 80px auto;
        max-width: 1400px;
    }
    
    .cta-button {
        display: inline-block;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 25px 70px;
        font-size: 1.5em;
        font-weight: 700;
        border-radius: 50px;
        text-decoration: none;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        border: 2px solid transparent;
        box-shadow: 0 15px 35px rgba(102, 126, 234, 0.4);
        position: relative;
        overflow: hidden;
    }
    
    .cta-button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
        transition: left 0.5s;
    }
    
    .cta-button:hover::before {
        left: 100%;
    }
    
    .cta-button:hover {
        transform: translateY(-5px) scale(1.05);
        box-shadow: 0 25px 50px rgba(102, 126, 234, 0.6);
        border-color: rgba(255, 255, 255, 0.5);
    }
    
    /* Tech stack badges */
    .tech-stack {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 15px;
        margin: 60px auto;
        max-width: 1200px;
    }
    
    .tech-badge {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 50px;
        padding: 15px 30px;
        color: white;
        font-weight: 600;
        font-size: 1.1em;
        transition: all 0.3s ease;
    }
    
    .tech-badge:hover {
        background: rgba(102, 126, 234, 0.2);
        border-color: #667eea;
        transform: translateY(-3px);
    }
    
    /* Team section */
    .team-container {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 30px;
        padding: 60px;
        margin: 80px auto;
        max-width: 1200px;
        text-align: center;
    }
    
    .team-title {
        font-size: 3em;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 30px;
    }
    
    .team-description {
        font-size: 1.3em;
        color: rgba(255, 255, 255, 0.8);
        line-height: 1.8;
        max-width: 900px;
        margin: 0 auto 30px;
    }
    
    .contact-info {
        margin-top: 40px;
        display: flex;
        justify-content: center;
        gap: 30px;
        flex-wrap: wrap;
    }
    
    .contact-badge {
        background: rgba(102, 126, 234, 0.2);
        border: 1px solid rgba(102, 126, 234, 0.4);
        border-radius: 50px;
        padding: 15px 35px;
        color: white;
        font-size: 1.15em;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .contact-badge:hover {
        background: rgba(102, 126, 234, 0.3);
        transform: translateY(-3px);
    }
    
    /* Hide Streamlit branding */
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
    
    /* Responsive design */
    @media (max-width: 768px) {
        .hero-title { font-size: 3em; }
        .section-title { font-size: 2.5em; }
        .feature-grid { grid-template-columns: 1fr; }
        .stats-grid { grid-template-columns: 1fr; }
    }
</style>
""", unsafe_allow_html=True)

# Hero Section
st.markdown("""
<div class="hero-container">
    <h1 class="hero-title">
        📈 Stock Intelligence Platform
    </h1>
    <p class="hero-subtitle">
        Enterprise-Grade Financial Analysis & AI-Powered Market Insights
    </p>
    <p style="text-align: center; color: rgba(255, 255, 255, 0.6); font-size: 1.15em; max-width: 800px; margin: 0 auto;">
        Democratizing institutional-level market intelligence for modern investors through cutting-edge technology and real-time data analytics
    </p>
</div>
""", unsafe_allow_html=True)

# Premium Stats Section
st.markdown("""
<div class="stats-grid">
    <div class="stat-card">
        <div class="stat-label">Core Modules</div>
        <span class="stat-number">6</span>
        <div class="stat-description">Fully Integrated Analysis Tools</div>
    </div>
    <div class="stat-card">
        <div class="stat-label">Technical Indicators</div>
        <span class="stat-number">15+</span>
        <div class="stat-description">Professional-Grade Metrics</div>
    </div>
    <div class="stat-card">
        <div class="stat-label">Data Sources</div>
        <span class="stat-number">∞</span>
        <div class="stat-description">Real-Time Market Data</div>
    </div>
    <div class="stat-card">
        <div class="stat-label">AI Engine</div>
        <span class="stat-number">Alpha</span>
        <div class="stat-description">Advanced Sentiment Analysis</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Features Section
st.markdown('<div class="features-section">', unsafe_allow_html=True)
st.markdown('<h2 class="section-title">🚀 Enterprise Features</h2>', unsafe_allow_html=True)

st.markdown("""
<div class="feature-grid">
    <div class="feature-card">
        <div class="feature-icon">📊</div>
        <h3 class="feature-title">Real-Time Market Intelligence</h3>
        <p class="feature-description">
            Access comprehensive global market data with institutional-grade accuracy and reliability
        </p>
        <ul class="feature-list">
            <li>Live price feeds & volume analytics</li>
            <li>Historical data spanning 10+ years</li>
            <li>Multi-asset class coverage</li>
            <li>Advanced charting capabilities</li>
        </ul>
    </div>
    
    <div class="feature-card">
        <div class="feature-icon">🎯</div>
        <h3 class="feature-title">Quantitative Strategy Engine</h3>
        <p class="feature-description">
            Professional-grade backtesting framework with customizable parameters and risk metrics
        </p>
        <ul class="feature-list">
            <li>SMA Golden Cross/Death Cross</li>
            <li>Performance attribution analysis</li>
            <li>Risk-adjusted return metrics</li>
            <li>Transaction cost modeling</li>
        </ul>
    </div>
    
    <div class="feature-card">
        <div class="feature-icon">🤖</div>
        <h3 class="feature-title">AI-Powered Sentiment Analysis</h3>
        <p class="feature-description">
            Machine learning algorithms analyze market sentiment from thousands of news sources
        </p>
        <ul class="feature-list">
            <li>Real-time news aggregation</li>
            <li>NLP sentiment scoring</li>
            <li>Event impact assessment</li>
            <li>Predictive trend analysis</li>
        </ul>
    </div>
    
    <div class="feature-card">
        <div class="feature-icon">📈</div>
        <h3 class="feature-title">Advanced Technical Analysis</h3>
        <p class="feature-description">
            Comprehensive suite of technical indicators used by professional traders worldwide
        </p>
        <ul class="feature-list">
            <li>Moving Averages (MA20/50/200)</li>
            <li>Bollinger Bands & Volatility</li>
            <li>MACD & Momentum Indicators</li>
            <li>RSI & Overbought/Oversold</li>
        </ul>
    </div>
    
    <div class="feature-card">
        <div class="feature-icon">⚙️</div>
        <h3 class="feature-title">Custom Analytics Dashboard</h3>
        <p class="feature-description">
            Build personalized indicator configurations tailored to your investment strategy
        </p>
        <ul class="feature-list">
            <li>Drag-and-drop customization</li>
            <li>Persistent configuration storage</li>
            <li>One-click deployment</li>
            <li>Export & sharing capabilities</li>
        </ul>
    </div>
    
    <div class="feature-card">
        <div class="feature-icon">📑</div>
        <h3 class="feature-title">Professional Reporting Suite</h3>
        <p class="feature-description">
            Generate investor-grade reports with automated insights and visualizations
        </p>
        <ul class="feature-list">
            <li>PowerPoint presentations</li>
            <li>CSV data exports</li>
            <li>High-resolution chart images</li>
            <li>Customizable templates</li>
        </ul>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# Technology Stack
st.markdown('<div class="features-section">', unsafe_allow_html=True)
st.markdown('<h2 class="section-title">⚡ Powered By Advanced Technology</h2>', unsafe_allow_html=True)

st.markdown("""
<div class="tech-stack">
    <div class="tech-badge">🐍 Python 3.11</div>
    <div class="tech-badge">📊 Streamlit</div>
    <div class="tech-badge">📈 Plotly</div>
    <div class="tech-badge">🔢 Pandas</div>
    <div class="tech-badge">💹 yFinance</div>
    <div class="tech-badge">🤖 Alpha Vantage AI</div>
    <div class="tech-badge">📑 Python-PPTX</div>
    <div class="tech-badge">🐳 Docker</div>
    <div class="tech-badge">☁️ Cloud-Ready</div>
</div>
""", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# Team Section
st.markdown("""
<div class="team-container">
    <h2 class="team-title">👨‍💻 Meet The Developer</h2>
    <p class="team-description">
        Developed by a passionate sophomore FinTech student with a vision to democratize 
        institutional-grade financial analysis tools. This open-source platform represents 
        the future of accessible market intelligence, combining cutting-edge technology 
        with user-centric design.
    </p>
    <p class="team-description">
        <strong style="font-size: 1.3em; color: #667eea;">Simon Qiu (Suzuki666888)</strong><br>
        <span style="color: rgba(255, 255, 255, 0.6);">FinTech Student | Independent Developer | Open Source Advocate</span>
    </p>
    <div class="contact-info">
        <div class="contact-badge">📧 SimonQiu123@outlook.com</div>
        <div class="contact-badge">🔗 GitHub: @Suzuki666888</div>
    </div>
</div>
""", unsafe_allow_html=True)

# CTA Section
st.markdown('<div class="cta-container">', unsafe_allow_html=True)
st.markdown("""
<h2 style="font-size: 3em; font-weight: 800; color: white; margin-bottom: 30px;">
    Ready to Transform Your Investment Strategy?
</h2>
<p style="font-size: 1.3em; color: rgba(255, 255, 255, 0.7); margin-bottom: 50px; max-width: 800px; margin-left: auto; margin-right: auto;">
    Join the future of intelligent investing with our enterprise-grade analytics platform
</p>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("🚀 Launch Platform", use_container_width=True, type="primary", key="launch_btn"):
        st.switch_page("pages/02_📊_Analysis.py")
    
    if st.button("💼 View Investor Dashboard", use_container_width=True, key="investor_btn"):
        st.switch_page("pages/03_💼_Investor_Dashboard.py")

st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown("""
<div style="text-align: center; margin-top: 100px; padding: 40px; opacity: 0.5;">
    <p style="color: rgba(255, 255, 255, 0.6); font-size: 1em;">
        © 2025 Stock Intelligence Platform | Enterprise Edition<br>
        Open Source • Secure • Scalable
    </p>
</div>
""", unsafe_allow_html=True)
