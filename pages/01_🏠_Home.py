import streamlit as st
import plotly.graph_objects as go
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Stock Analysis Platform - Home",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    /* Main background gradient */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Hero section styling */
    .hero-section {
        text-align: center;
        padding: 60px 20px;
        color: white;
    }
    
    .hero-title {
        font-size: 4.5em;
        font-weight: 800;
        margin-bottom: 20px;
        background: linear-gradient(120deg, #ffffff 0%, #e0e7ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        animation: fadeInUp 1s ease-out;
    }
    
    .hero-subtitle {
        font-size: 1.5em;
        margin-bottom: 40px;
        color: #e0e7ff;
        animation: fadeInUp 1.2s ease-out;
    }
    
    /* Feature cards */
    .feature-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 30px;
        margin: 20px 10px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        color: white;
    }
    
    .feature-card:hover {
        transform: translateY(-10px);
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
        background: rgba(255, 255, 255, 0.15);
    }
    
    .feature-icon {
        font-size: 3em;
        margin-bottom: 15px;
    }
    
    .feature-title {
        font-size: 1.8em;
        font-weight: 600;
        margin-bottom: 10px;
    }
    
    .feature-description {
        font-size: 1.1em;
        opacity: 0.9;
        line-height: 1.6;
    }
    
    /* Stats section */
    .stats-container {
        display: flex;
        justify-content: space-around;
        margin: 40px 0;
        flex-wrap: wrap;
    }
    
    .stat-card {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 30px;
        text-align: center;
        min-width: 200px;
        margin: 10px;
        border: 1px solid rgba(255, 255, 255, 0.3);
    }
    
    .stat-number {
        font-size: 3em;
        font-weight: 700;
        color: #fbbf24;
        margin-bottom: 10px;
    }
    
    .stat-label {
        font-size: 1.2em;
        color: #e0e7ff;
    }
    
    /* Tech stack badges */
    .tech-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.2);
        border-radius: 20px;
        padding: 8px 20px;
        margin: 5px;
        color: white;
        font-weight: 500;
        border: 1px solid rgba(255, 255, 255, 0.3);
    }
    
    /* CTA button */
    .cta-button {
        background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
        color: #1f2937;
        padding: 18px 50px;
        font-size: 1.3em;
        font-weight: 700;
        border-radius: 50px;
        border: none;
        cursor: pointer;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        text-decoration: none;
        display: inline-block;
        margin: 20px;
    }
    
    .cta-button:hover {
        transform: scale(1.05);
        box-shadow: 0 10px 30px rgba(251, 191, 36, 0.4);
    }
    
    /* Animations */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Team section */
    .team-section {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 40px;
        margin: 40px 0;
        border: 1px solid rgba(255, 255, 255, 0.2);
        color: white;
    }
    
    .team-title {
        font-size: 2.5em;
        font-weight: 700;
        margin-bottom: 20px;
        text-align: center;
    }
    
    .team-description {
        font-size: 1.2em;
        text-align: center;
        opacity: 0.9;
        max-width: 800px;
        margin: 0 auto;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Section divider */
    .section-divider {
        height: 2px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.5), transparent);
        margin: 60px 0;
    }
</style>
""", unsafe_allow_html=True)

# Hero Section
st.markdown("""
<div class="hero-section">
    <h1 class="hero-title">🚀 Stock Data Analysis Platform</h1>
    <p class="hero-subtitle">Professional-Grade Financial Intelligence for Smart Investors</p>
</div>
""", unsafe_allow_html=True)

# Stats Section
st.markdown("""
<div class="stats-container">
    <div class="stat-card">
        <div class="stat-number">4+</div>
        <div class="stat-label">核心功能模块</div>
    </div>
    <div class="stat-card">
        <div class="stat-number">10+</div>
        <div class="stat-label">技术指标</div>
    </div>
    <div class="stat-card">
        <div class="stat-number">∞</div>
        <div class="stat-label">实时数据源</div>
    </div>
    <div class="stat-card">
        <div class="stat-number">AI</div>
        <div class="stat-label">智能分析</div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# Core Features Section
st.markdown("<h2 style='text-align: center; color: white; font-size: 2.5em; margin-bottom: 40px;'>💎 核心功能</h2>", unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">📊</div>
        <div class="feature-title">实时数据分析</div>
        <div class="feature-description">
            接入Yahoo Finance实时数据，支持全球股市分析。K线图、成交量、技术指标一应俱全。
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">🎯</div>
        <div class="feature-title">策略回测系统</div>
        <div class="feature-description">
            SMA金叉死叉策略回测，自定义参数，实时计算收益率、夏普比率、最大回撤。
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">🤖</div>
        <div class="feature-title">AI新闻情绪分析</div>
        <div class="feature-description">
            Alpha Vantage AI驱动，实时分析市场新闻情绪，精准把握市场动态。
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">📈</div>
        <div class="feature-title">自定义指标面板</div>
        <div class="feature-description">
            创建专属技术指标组合，一键保存配置，支持导出PNG/CSV/PPT报告。
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# Technology Stack Section
st.markdown("<h2 style='text-align: center; color: white; font-size: 2.5em; margin-bottom: 40px;'>⚙️ 技术栈</h2>", unsafe_allow_html=True)

st.markdown("""
<div style='text-align: center; margin: 40px 0;'>
    <span class="tech-badge">🐍 Python 3.11</span>
    <span class="tech-badge">📊 Streamlit</span>
    <span class="tech-badge">📈 Plotly</span>
    <span class="tech-badge">🔢 Pandas</span>
    <span class="tech-badge">💹 yFinance</span>
    <span class="tech-badge">🤖 Alpha Vantage AI</span>
    <span class="tech-badge">📑 Python-PPTX</span>
    <span class="tech-badge">🐳 Docker</span>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# Team Section
st.markdown("""
<div class="team-section">
    <h2 class="team-title">👨‍💻 关于开发者</h2>
    <p class="team-description">
        由一位充满激情的大二金融科技专业学生独立开发。项目旨在将专业级金融分析工具民主化，
        让每个投资者都能获得机构级别的数据洞察能力。开源、免费、持续更新。
    </p>
    <p class="team-description" style="margin-top: 20px;">
        📧 联系方式: <strong>SimonQiu123@outlook.com</strong><br>
        🔗 GitHub: <strong>@Suzuki666888</strong>
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# Call-to-Action Section
st.markdown("""
<div style='text-align: center; margin: 60px 0;'>
    <h2 style='color: white; font-size: 2.5em; margin-bottom: 30px;'>准备好开始分析了吗？</h2>
    <p style='color: #e0e7ff; font-size: 1.3em; margin-bottom: 40px;'>
        立即体验专业级股票分析平台，发掘投资机会
    </p>
</div>
""", unsafe_allow_html=True)

# Use Streamlit button that links to analysis page
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("🚀 开始分析", use_container_width=True, type="primary"):
        st.switch_page("pages/02_📊_Analysis.py")

# Footer
st.markdown("""
<div style='text-align: center; margin-top: 80px; padding: 30px; opacity: 0.7; color: white;'>
    <p style='font-size: 0.9em;'>
        © 2025 Stock Data Analysis Platform | Open Source Project<br>
        Built with ❤️ by Suzuki666888
    </p>
</div>
""", unsafe_allow_html=True)
