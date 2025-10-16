import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import io
from utils.stock_data import StockDataFetcher
from utils.chart_utils import create_stock_chart, calculate_technical_indicators
from utils.chart_utils_enhanced import create_dynamic_technical_chart
from utils.strategy_backtesting import backtest_sma_strategy, calculate_performance_metrics, create_backtest_chart
from utils.custom_indicators import CustomIndicatorManager, create_custom_indicator_ui
from utils.ppt_generator import create_stock_presentation
from utils.news_sentiment import create_news_sentiment_ui, create_market_events_ui

# Page configuration
st.set_page_config(
    page_title="Deep Quant AI - 智能量化分析平台",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 科技风自定义CSS样式
st.markdown("""
<style>
    /* 主容器渐变背景 */
    .main {
        background: linear-gradient(135deg, #0A0E27 0%, #141B3D 50%, #0A0E27 100%);
    }
    
    /* 标题样式 - 霓虹渐变效果 */
    .main h1 {
        background: linear-gradient(90deg, #00D9FF 0%, #00FFB3 50%, #00D9FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 800;
        letter-spacing: 2px;
        text-shadow: 0 0 30px rgba(0, 217, 255, 0.5);
        animation: glow 2s ease-in-out infinite alternate;
    }
    
    @keyframes glow {
        from {
            filter: drop-shadow(0 0 10px rgba(0, 217, 255, 0.4));
        }
        to {
            filter: drop-shadow(0 0 20px rgba(0, 217, 255, 0.8));
        }
    }
    
    /* 副标题样式 */
    .main h2, .main h3 {
        color: #00D9FF;
        font-weight: 600;
        letter-spacing: 1px;
    }
    
    /* 侧边栏样式 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #141B3D 0%, #0F1429 100%);
        border-right: 1px solid rgba(0, 217, 255, 0.2);
    }
    
    /* 卡片和容器样式 */
    .stMetric, .stAlert, .stInfo, .stSuccess, .stWarning, .stError {
        background: rgba(20, 27, 61, 0.6);
        border: 1px solid rgba(0, 217, 255, 0.3);
        border-radius: 12px;
        padding: 15px;
        backdrop-filter: blur(10px);
        box-shadow: 0 4px 15px rgba(0, 217, 255, 0.1);
    }
    
    /* 按钮样式 - 霓虹效果 */
    .stButton > button {
        background: linear-gradient(135deg, #00D9FF 0%, #0099CC 100%);
        color: #0A0E27;
        font-weight: 600;
        border: none;
        border-radius: 8px;
        padding: 10px 25px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 217, 255, 0.3);
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #00FFB3 0%, #00D9FF 100%);
        box-shadow: 0 6px 25px rgba(0, 217, 255, 0.5);
        transform: translateY(-2px);
    }
    
    /* 输入框样式 */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > select,
    .stNumberInput > div > div > input {
        background: rgba(20, 27, 61, 0.8);
        border: 1px solid rgba(0, 217, 255, 0.3);
        border-radius: 8px;
        color: #E8F1FF;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus,
    .stSelectbox > div > div > select:focus,
    .stNumberInput > div > div > input:focus {
        border-color: #00D9FF;
        box-shadow: 0 0 15px rgba(0, 217, 255, 0.3);
    }
    
    /* 标签页样式 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(20, 27, 61, 0.5);
        border-radius: 10px;
        padding: 5px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
        color: #8B9DC3;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #00D9FF 0%, #0099CC 100%);
        color: #0A0E27;
        box-shadow: 0 4px 12px rgba(0, 217, 255, 0.4);
    }
    
    /* 展开器样式 */
    .streamlit-expanderHeader {
        background: rgba(20, 27, 61, 0.6);
        border: 1px solid rgba(0, 217, 255, 0.2);
        border-radius: 10px;
        color: #00D9FF;
        font-weight: 600;
    }
    
    /* 数据表格样式 */
    .stDataFrame {
        border: 1px solid rgba(0, 217, 255, 0.3);
        border-radius: 10px;
        overflow: hidden;
    }
    
    /* 进度条样式 */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #00D9FF 0%, #00FFB3 100%);
    }
    
    /* 分隔线样式 */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent 0%, #00D9FF 50%, transparent 100%);
        margin: 2rem 0;
    }
    
    /* 滚动条样式 */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: #141B3D;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #00D9FF 0%, #0099CC 100%);
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #00FFB3;
    }
    
    /* Metric 数值样式增强 */
    [data-testid="stMetricValue"] {
        color: #00D9FF;
        font-size: 2rem;
        font-weight: 700;
    }
    
    /* 图表容器样式 */
    .js-plotly-plot {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 8px 25px rgba(0, 217, 255, 0.15);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'stock_data' not in st.session_state:
    st.session_state.stock_data = None
if 'selected_symbol' not in st.session_state:
    st.session_state.selected_symbol = ""
if 'comparison_data' not in st.session_state:
    st.session_state.comparison_data = None
if 'custom_indicator_manager' not in st.session_state:
    st.session_state.custom_indicator_manager = CustomIndicatorManager()

def main():
    # Check for and apply pending configuration loads
    if 'pending_config_load' in st.session_state:
        config_data = st.session_state.pending_config_load
        # Apply configuration to session state before widgets are created
        st.session_state.checkbox_ma = config_data.get("ma", False)
        st.session_state.checkbox_bollinger = config_data.get("bollinger", False)
        st.session_state.checkbox_macd = config_data.get("macd", False)
        st.session_state.checkbox_rsi = config_data.get("rsi", False)
        # Clear the pending load
        del st.session_state.pending_config_load
    
    # 品牌标题 - 带科技感副标题
    st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem;">
            <h1 style="margin-bottom: 0.5rem;">🚀 Deep Quant AI</h1>
            <p style="color: #8B9DC3; font-size: 1.1rem; letter-spacing: 3px; font-weight: 300;">
                INTELLIGENT QUANTITATIVE ANALYSIS PLATFORM
            </p>
            <p style="color: #00D9FF; font-size: 0.9rem; margin-top: 0.5rem;">
                实时数据 • AI策略 • 专业回测 • 智能分析
            </p>
        </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar for controls
    with st.sidebar:
        st.markdown("""
            <div style="text-align: center; padding: 1rem 0; margin-bottom: 1rem; 
                        border-bottom: 2px solid rgba(0, 217, 255, 0.3);">
                <h2 style="margin: 0; font-size: 1.3rem;">⚙️ 控制面板</h2>
                <p style="color: #8B9DC3; font-size: 0.8rem; margin-top: 0.3rem; letter-spacing: 1px;">
                    CONTROL PANEL
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        # Analysis mode selection
        analysis_mode = st.radio(
            "Analysis Mode",
            ["Single Stock", "Stock Comparison", "Strategy Backtesting"],
            help="Choose analysis mode: single stock analysis, stock comparison, or strategy backtesting (including AI strategies)"
        )
        
        st.markdown("---")
        
        # Initialize variables
        symbol = ""
        symbols = []
        
        # Initialize default values for variables used in different modes
        short_window = long_window = initial_capital = commission = 0
        strategy_description = ""
        ai_initial_capital = ai_commission = ai_stop_loss = ai_take_profit = 0
        asset_type = "stock"
        stock_symbols = []
        stock_category = "popular"
        strategy_type = "SMA Strategy"
        ai_mode = "Single Stock Backtesting"
        fetch_enabled = False
        
        if analysis_mode == "Single Stock":
            # Stock symbol input
            symbol_input = st.text_input(
                "Enter Stock Symbol",
                value=st.session_state.selected_symbol,
                placeholder="e.g., AAPL, GOOGL, MSFT",
                help="Enter a valid stock ticker symbol"
            )
            symbol = symbol_input.upper() if symbol_input else ""
            
        elif analysis_mode == "Stock Comparison":
            # Multi-symbol input for comparison
            st.subheader("📊 Stock Symbols (2-4 stocks)")
            
            for i in range(4):
                symbol_key = f"comparison_symbol_{i}"
                if symbol_key not in st.session_state:
                    st.session_state[symbol_key] = ""
                    
                symbol_input = st.text_input(
                    f"Stock {i+1}" + (" (Required)" if i < 2 else " (Optional)"),
                    value=st.session_state[symbol_key],
                    placeholder=f"e.g., {'AAPL' if i==0 else 'GOOGL' if i==1 else 'MSFT' if i==2 else 'TSLA'}",
                    key=symbol_key
                )
                if symbol_input and symbol_input.strip():
                    symbols.append(symbol_input.upper().strip())
            
            # Validate minimum symbols
            if len(symbols) < 2:
                st.warning("⚠️ Please enter at least 2 stock symbols for comparison")
                symbols = []
                
        elif analysis_mode == "Strategy Backtesting":
            # Strategy backtesting
            st.subheader("🔄 Strategy Backtesting")
            
            # Strategy type selection
            strategy_type = st.radio(
                "Strategy Type",
                ["SMA Strategy", "🤖 AI Strategy"],
                help="Choose between traditional SMA strategy or AI-powered strategy generation",
                key="strategy_type"
            )
            
            st.markdown("---")
            
            if strategy_type == "SMA Strategy":
                # Traditional SMA strategy backtesting
                st.markdown("**📈 SMA Strategy (Single Stock)**")
                
                symbol_input = st.text_input(
                    "Enter Stock Symbol for Backtesting",
                    placeholder="e.g., AAPL, GOOGL, MSFT",
                    help="Enter stock symbol to backtest SMA strategy"
                )
                symbol = symbol_input.upper() if symbol_input else ""
                
                # Strategy parameters
                st.markdown("**SMA Strategy Parameters:**")
                short_window = st.number_input("Short MA Period", min_value=5, max_value=50, value=20)
                long_window = st.number_input("Long MA Period", min_value=20, max_value=200, value=50)
                initial_capital = st.number_input("Initial Capital ($)", min_value=1000, value=10000, step=1000)
                commission = st.number_input("Commission Rate (%)", min_value=0.0, max_value=2.0, value=0.1, step=0.01) / 100
            
            elif strategy_type == "🤖 AI Strategy":
                # AI Strategy backtesting
                st.markdown("**🤖 AI Strategy**")
                
                # Application mode selection
                ai_mode = st.radio(
                    "Application Mode",
                    ["Single Stock Backtesting", "Multi-Stock Screening"],
                    help="Single stock: backtest AI strategy on one stock; Multi-stock: screen multiple stocks using AI strategy",
                    key="ai_application_mode"
                )
                
                st.markdown("---")
                
                if ai_mode == "Single Stock Backtesting":
                    # Single stock AI backtesting
                    # Asset type selection
                    from utils.multi_asset_fetcher import MultiAssetFetcher
                    
                    st.markdown("**📊 Asset Type & Symbol:**")
                    asset_type = st.selectbox(
                        "Select Asset Type",
                        ["stock", "etf", "fund", "index"],
                        format_func=lambda x: {"stock": "📈 Stock (股票)", "etf": "📊 ETF", "fund": "💼 Fund (基金)", "index": "📉 Index (指数)"}.get(x, x),
                        help="Choose the type of asset to analyze",
                        key="ai_asset_type"
                    )
                    
                    # Popular assets quick select
                    popular_assets = MultiAssetFetcher.get_popular_assets()
                    selected_popular = st.selectbox(
                        "Popular Assets (Optional)",
                        ["自定义"] + popular_assets.get(asset_type, []),
                        help="Choose from popular assets or enter custom symbol below",
                        key="ai_popular_asset"
                    )
                    
                    # Extract symbol from popular selection
                    default_symbol = ""
                    if selected_popular != "自定义":
                        default_symbol = selected_popular.split(" - ")[0] if " - " in selected_popular else selected_popular
                    
                    # Stock symbol input
                    symbol_input = st.text_input(
                        f"{asset_type.upper()} Symbol",
                        value=default_symbol,
                        placeholder="e.g., AAPL, SPY, VFIAX, ^GSPC",
                        help=f"Enter {asset_type} symbol to backtest AI strategy",
                        key="ai_symbol_input"
                    )
                    symbol = symbol_input.upper() if symbol_input else ""
                    
                    # Strategy description input
                    st.markdown("**📝 Strategy Description:**")
                    
                    # Example strategies dropdown
                    from utils.ai_strategy_generator import AIStrategyGenerator
                    ai_gen = AIStrategyGenerator()
                    example_strategies = ai_gen.get_example_strategies()
                    
                    # Callback function for Quick Examples selection
                    def update_strategy_text():
                        selected = st.session_state.ai_example_selector
                        if selected != "自定义策略":
                            st.session_state.ai_strategy_description = example_strategies[selected]
                        else:
                            st.session_state.ai_strategy_description = ""
                    
                    # Initialize the text area value if not exists
                    if 'ai_strategy_description' not in st.session_state:
                        st.session_state.ai_strategy_description = ""
                    
                    selected_example = st.selectbox(
                        "Quick Examples (Optional)",
                        ["自定义策略"] + list(example_strategies.keys()),
                        key="ai_example_selector",
                        on_change=update_strategy_text,
                        help="Choose from common strategies or write your own"
                    )
                    
                    strategy_description = st.text_area(
                        "Strategy Description",
                        placeholder="例如：当RSI低于30时买入，高于70时卖出\n或：当5日均线上穿20日均线时买入，下穿时卖出",
                        help="用自然语言描述您的交易策略",
                        height=100,
                        key="ai_strategy_description"
                    )
                    
                    # Backtesting parameters
                    st.markdown("**⚙️ Backtesting Parameters:**")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        ai_initial_capital = st.number_input(
                            "Initial Capital ($)", 
                            min_value=1000, 
                            value=100000, 
                            step=10000,
                            key="ai_initial_capital"
                        )
                        ai_stop_loss = st.number_input(
                            "Stop Loss (%)", 
                            min_value=0.0, 
                            max_value=50.0, 
                            value=0.0, 
                            step=1.0,
                            help="Set to 0 to disable",
                            key="ai_stop_loss"
                        ) / 100
                    
                    with col2:
                        ai_commission = st.number_input(
                            "Commission Rate (%)", 
                            min_value=0.0, 
                            max_value=2.0, 
                            value=0.1, 
                            step=0.01,
                            key="ai_commission"
                        ) / 100
                        ai_take_profit = st.number_input(
                            "Take Profit (%)", 
                            min_value=0.0, 
                            max_value=100.0, 
                            value=0.0, 
                            step=1.0,
                            help="Set to 0 to disable",
                            key="ai_take_profit"
                        ) / 100
                
                elif ai_mode == "Multi-Stock Screening":
                    # Multi-stock screening with AI strategy
                    from utils.stock_screener import StockScreener
                    
                    st.markdown("**📊 Stock Universe:**")
                    stock_category = st.selectbox(
                        "Select Stock Category",
                        ["popular", "tech", "finance", "healthcare", "consumer"],
                        format_func=lambda x: {
                            "popular": "🌟 Popular Stocks",
                            "tech": "💻 Technology",
                            "finance": "💰 Finance",
                            "healthcare": "🏥 Healthcare",
                            "consumer": "🛒 Consumer"
                        }.get(x, x),
                        help="Choose a category of stocks to screen",
                        key="stock_category"
                    )
                    
                    # Get stock list
                    screener = StockScreener()
                    default_stocks = screener.get_stock_universe(stock_category)
                    
                    # Allow custom stock list
                    use_custom_stocks = st.checkbox("Use Custom Stock List", key="use_custom_stocks")
                    
                    if use_custom_stocks:
                        custom_stocks_input = st.text_area(
                            "Stock Symbols (comma-separated)",
                            placeholder="e.g., AAPL, GOOGL, MSFT, TSLA",
                            help="Enter stock symbols separated by commas",
                            key="custom_stocks_input"
                        )
                        stock_symbols = [s.strip().upper() for s in custom_stocks_input.split(",") if s.strip()]
                    else:
                        st.info(f"📋 Using {len(default_stocks)} stocks from {stock_category} category")
                        stock_symbols = default_stocks
                    
                    # Strategy description
                    st.markdown("**📝 Screening Strategy:**")
                    
                    # Example screening strategies
                    screening_examples = {
                        "强势股筛选": "当RSI大于60且价格在20日均线上方时买入",
                        "超跌股筛选": "当RSI低于30且价格跌破布林带下轨时买入",
                        "动量突破": "当价格突破20日高点且成交量放大时买入",
                        "趋势跟随": "当50日均线上穿200日均线时买入"
                    }
                    
                    selected_screening = st.selectbox(
                        "Quick Examples (Optional)",
                        ["自定义策略"] + list(screening_examples.keys()),
                        key="screening_example_selector"
                    )
                    
                    default_screening_desc = screening_examples.get(selected_screening, "")
                    
                    screening_description = st.text_area(
                        "Strategy Description",
                        value=default_screening_desc if selected_screening != "自定义策略" else "",
                        placeholder="例如：当RSI大于60且MACD金叉时买入",
                        help="用自然语言描述您的筛选策略",
                        height=100,
                        key="screening_description"
                    )
                    
                    strategy_description = screening_description  # For compatibility
                    asset_type = "stock"
                    
                    # Screening parameters
                    st.markdown("**⚙️ Screening Parameters:**")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        ai_initial_capital = st.number_input(
                            "Initial Capital ($)", 
                            min_value=1000, 
                            value=100000, 
                            step=10000,
                            key="screening_initial_capital"
                        )
                        ai_stop_loss = st.number_input(
                            "Stop Loss (%)", 
                            min_value=0.0, 
                            max_value=50.0, 
                            value=0.0, 
                            step=1.0,
                            help="Set to 0 to disable",
                            key="screening_stop_loss"
                        ) / 100
                    
                    with col2:
                        ai_commission = st.number_input(
                            "Commission Rate (%)", 
                            min_value=0.0, 
                            max_value=2.0, 
                            value=0.1, 
                            step=0.01,
                            key="screening_commission"
                        ) / 100
                        ai_take_profit = st.number_input(
                            "Take Profit (%)", 
                            min_value=0.0, 
                            max_value=100.0, 
                            value=0.0, 
                            step=1.0,
                            help="Set to 0 to disable",
                            key="screening_take_profit"
                        ) / 100
        
        # Time period selection (for Strategy Backtesting)
        time_periods = {
            "1 Day": "1d",
            "1 Week": "5d", 
            "1 Month": "1mo",
            "3 Months": "3mo",
            "6 Months": "6mo",
            "1 Year": "1y",
            "2 Years": "2y",
            "5 Years": "5y"
        }
        
        selected_period = st.selectbox(
            "Select Time Period",
            options=list(time_periods.keys()),
            index=4  # Default to 6 months
        )
        
        st.markdown("---")
        
        # Technical Indicators Section
        st.subheader("📈 Technical Indicators")
        
        show_technical = st.checkbox(
            "Show Technical Analysis",
            key="checkbox_show_technical",
            help="Display technical indicators and overlays"
        )
        
        if show_technical:
            st.markdown("**Quick Setup:**")
            
            # Indicator preset buttons
            preset_col1, preset_col2, preset_col3, preset_col4 = st.columns(4)
            
            with preset_col1:
                if st.button("📈 Trend", help="Moving averages + Bollinger Bands + ADX", use_container_width=True):
                    st.session_state.checkbox_ma = True
                    st.session_state.checkbox_bollinger = True
                    st.session_state.checkbox_adx = True
                    st.session_state.checkbox_sar = True
                    st.session_state.checkbox_macd = False
                    st.session_state.checkbox_rsi = False
                    st.rerun()
            
            with preset_col2:
                if st.button("⚡ Momentum", help="RSI + MACD + KDJ + ROC", use_container_width=True):
                    st.session_state.checkbox_ma = False
                    st.session_state.checkbox_bollinger = False
                    st.session_state.checkbox_macd = True
                    st.session_state.checkbox_rsi = True
                    st.session_state.checkbox_kdj = True
                    st.session_state.checkbox_roc = True
                    st.rerun()
            
            with preset_col3:
                if st.button("📊 Volume", help="OBV + MFI + VPT + VR", use_container_width=True):
                    st.session_state.checkbox_obv = True
                    st.session_state.checkbox_mfi = True
                    st.session_state.checkbox_vpt = True
                    st.session_state.checkbox_vr = True
                    st.rerun()
            
            with preset_col4:
                if st.button("🌊 Advanced", help="Ichimoku + Fibonacci + Williams %R", use_container_width=True):
                    st.session_state.checkbox_ichimoku = True
                    st.session_state.checkbox_fibonacci = True
                    st.session_state.checkbox_williams = True
                    st.rerun()
            
            st.markdown("---")
            st.markdown("**Indicator Categories:**")
            
            # Trend Indicators
            with st.expander("📈 趋势类指标 (Trend Indicators)", expanded=True):
                col1, col2 = st.columns(2)
                with col1:
                    show_ma = st.checkbox(
                        "MA (移动平均)", 
                        value=st.session_state.get('checkbox_ma', False),
                        key="checkbox_ma",
                        help="Simple Moving Average"
                    )
                    show_bollinger = st.checkbox(
                        "BOLL (布林带)", 
                        value=st.session_state.get('checkbox_bollinger', False),
                        key="checkbox_bollinger",
                        help="Bollinger Bands"
                    )
                    show_adx = st.checkbox(
                        "DMI/ADX (动向指标)", 
                        value=st.session_state.get('checkbox_adx', False),
                        key="checkbox_adx",
                        help="Directional Movement Index"
                    )
                with col2:
                    show_sar = st.checkbox(
                        "SAR (抛物线)", 
                        value=st.session_state.get('checkbox_sar', False),
                        key="checkbox_sar",
                        help="Parabolic SAR"
                    )
                    show_ichimoku = st.checkbox(
                        "Ichimoku (一目均衡表)", 
                        value=st.session_state.get('checkbox_ichimoku', False),
                        key="checkbox_ichimoku",
                        help="Ichimoku Cloud"
                    )
            
            # Momentum Indicators
            with st.expander("⚡ 动量类指标 (Momentum Indicators)"):
                col1, col2 = st.columns(2)
                with col1:
                    show_macd = st.checkbox(
                        "MACD", 
                        value=st.session_state.get('checkbox_macd', False),
                        key="checkbox_macd"
                    )
                    show_rsi = st.checkbox(
                        "RSI", 
                        value=st.session_state.get('checkbox_rsi', False),
                        key="checkbox_rsi"
                    )
                    show_kdj = st.checkbox(
                        "KDJ (随机指标)", 
                        value=st.session_state.get('checkbox_kdj', False),
                        key="checkbox_kdj",
                        help="Stochastic Oscillator"
                    )
                    show_cci = st.checkbox(
                        "CCI (顺势指标)", 
                        value=st.session_state.get('checkbox_cci', False),
                        key="checkbox_cci",
                        help="Commodity Channel Index"
                    )
                with col2:
                    show_roc = st.checkbox(
                        "ROC (变动率)", 
                        value=st.session_state.get('checkbox_roc', False),
                        key="checkbox_roc",
                        help="Rate of Change"
                    )
                    show_mtm = st.checkbox(
                        "MTM (动量)", 
                        value=st.session_state.get('checkbox_mtm', False),
                        key="checkbox_mtm",
                        help="Momentum"
                    )
                    show_williams = st.checkbox(
                        "Williams %R (威廉指标)", 
                        value=st.session_state.get('checkbox_williams', False),
                        key="checkbox_williams"
                    )
            
            # Volume Indicators
            with st.expander("📊 成交量类指标 (Volume Indicators)"):
                col1, col2 = st.columns(2)
                with col1:
                    show_obv = st.checkbox(
                        "OBV (能量潮)", 
                        value=st.session_state.get('checkbox_obv', False),
                        key="checkbox_obv",
                        help="On Balance Volume"
                    )
                    show_mfi = st.checkbox(
                        "MFI (资金流量)", 
                        value=st.session_state.get('checkbox_mfi', False),
                        key="checkbox_mfi",
                        help="Money Flow Index"
                    )
                with col2:
                    show_vpt = st.checkbox(
                        "VPT (量价趋势)", 
                        value=st.session_state.get('checkbox_vpt', False),
                        key="checkbox_vpt",
                        help="Volume Price Trend"
                    )
                    show_vr = st.checkbox(
                        "VR (成交量比率)", 
                        value=st.session_state.get('checkbox_vr', False),
                        key="checkbox_vr",
                        help="Volume Ratio"
                    )
            
            # Volatility & Special Indicators
            with st.expander("🌊 波动率 & 特殊指标 (Volatility & Special)"):
                col1, col2 = st.columns(2)
                with col1:
                    show_atr = st.checkbox(
                        "ATR (真实波幅)", 
                        value=st.session_state.get('checkbox_atr', False),
                        key="checkbox_atr",
                        help="Average True Range"
                    )
                with col2:
                    show_fibonacci = st.checkbox(
                        "Fibonacci (斐波那契回调)", 
                        value=st.session_state.get('checkbox_fibonacci', False),
                        key="checkbox_fibonacci",
                        help="Fibonacci Retracement Levels"
                    )
        else:
            show_ma = show_bollinger = show_macd = show_rsi = False
            show_adx = show_sar = show_kdj = show_roc = show_cci = show_mtm = False
            show_obv = show_mfi = show_vpt = show_vr = False
            show_atr = show_ichimoku = show_williams = show_fibonacci = False
        
        st.markdown("---")
        
        # Custom Indicator Panel (only for single stock and comparison modes)
        if analysis_mode in ["Single Stock", "Stock Comparison"]:
            create_custom_indicator_ui(st.session_state.custom_indicator_manager)
            st.markdown("---")
        
        # Chart Type Selection
        chart_type = st.selectbox(
            "Chart Type",
            options=["Standard", "Technical Analysis"],
            help="Choose between standard price chart or technical analysis view"
        )
        
        st.markdown("---")
        
        # Advanced Chart Options
        st.subheader("📊 Advanced Chart Options")
        
        # Chart style selection
        chart_style = st.radio(
            "Chart Style",
            ["Candlestick", "Line"],
            help="Candlestick shows OHLC data, Line shows closing prices"
        )
        
        # Volume overlay toggle
        show_volume = st.checkbox(
            "Show Volume Overlay",
            value=True,
            help="Display trading volume below the price chart"
        )
        
        # Custom date range selection
        use_custom_range = st.checkbox(
            "Custom Date Range",
            help="Select specific start and end dates instead of preset periods"
        )
        
        start_date = None
        end_date = None
        if use_custom_range:
            col_date1, col_date2 = st.columns(2)
            with col_date1:
                start_date = st.date_input(
                    "Start Date",
                    value=datetime.now() - timedelta(days=365),
                    help="Select the start date for analysis"
                )
            with col_date2:
                end_date = st.date_input(
                    "End Date", 
                    value=datetime.now(),
                    help="Select the end date for analysis"
                )
            
            if start_date >= end_date:
                st.error("Start date must be before end date!")
                use_custom_range = False
        
        # Fetch data button
        if analysis_mode == "Single Stock":
            fetch_button = st.button("🔄 Fetch Data", type="primary", use_container_width=True)
            fetch_enabled = fetch_button and symbol
        elif analysis_mode == "Stock Comparison":
            fetch_button = st.button("🔄 Compare Stocks", type="primary", use_container_width=True)
            fetch_enabled = fetch_button and len(symbols) >= 2
        elif analysis_mode == "Strategy Backtesting":
            if strategy_type == "SMA Strategy":
                fetch_button = st.button("🔄 Run Backtest", type="primary", use_container_width=True)
                fetch_enabled = fetch_button and symbol
            elif strategy_type == "🤖 AI Strategy":
                if ai_mode == "Single Stock Backtesting":
                    fetch_button = st.button("🤖 Generate & Run Strategy", type="primary", use_container_width=True)
                    fetch_enabled = fetch_button and symbol and strategy_description
                else:  # Multi-Stock Screening
                    fetch_button = st.button("🔍 Screen Stocks", type="primary", use_container_width=True)
                    fetch_enabled = fetch_button and len(stock_symbols) > 0 and strategy_description
            else:
                fetch_button = st.button("🔄 Run Backtest", type="primary", use_container_width=True)
                fetch_enabled = False
    
    # Main content area
    if analysis_mode == "Strategy Backtesting" and strategy_type == "🤖 AI Strategy" and ai_mode == "Single Stock Backtesting" and fetch_enabled:
        st.session_state.selected_symbol = symbol
        
        # Step 1: Generate strategy code using AI
        st.markdown("### 🤖 AI Strategy Generation")
        
        with st.spinner("🧠 AI正在分析您的策略描述并生成代码..."):
            from utils.ai_strategy_generator import AIStrategyGenerator
            from utils.strategy_executor import StrategyExecutor
            
            ai_gen = AIStrategyGenerator()
            code, strategy_name, error = ai_gen.generate_strategy(strategy_description)
            
            if error:
                st.error(f"❌ AI生成失败: {error}")
            elif code:
                st.success(f"✅ 策略代码生成成功: {strategy_name}")
                
                # Display generated code
                with st.expander("📄 查看生成的策略代码", expanded=True):
                    st.code(code, language="python")
                
                # Step 2: Fetch stock data
                st.markdown("### 📊 Fetching Stock Data")
                
                with st.spinner(f"获取 {symbol} 的历史数据..."):
                    try:
                        # Use MultiAssetFetcher for multi-asset support
                        from utils.multi_asset_fetcher import MultiAssetFetcher
                        fetcher = MultiAssetFetcher(symbol, asset_type)
                        
                        # Display asset info
                        asset_info = fetcher.get_asset_info()
                        if asset_info:
                            st.info(f"📊 **{asset_info['name']}** ({asset_info['type_cn']})")
                        
                        period = time_periods[selected_period]
                        if use_custom_range and start_date and end_date:
                            # Convert date objects to strings
                            start_date_str = start_date.strftime('%Y-%m-%d') if hasattr(start_date, 'strftime') else str(start_date)
                            end_date_str = end_date.strftime('%Y-%m-%d') if hasattr(end_date, 'strftime') else str(end_date)
                            historical = fetcher.get_historical_data_range(start_date_str, end_date_str)
                            period_display = f"{start_date} to {end_date}"
                        else:
                            historical = fetcher.get_historical_data(period)
                            period_display = selected_period
                        
                        if historical is not None and not historical.empty:
                            st.success(f"✅ 获取了 {len(historical)} 天的数据")
                            
                            # Step 3: Execute strategy
                            st.markdown("### ⚙️ Strategy Execution")
                            
                            with st.spinner("执行策略并生成交易信号..."):
                                executor = StrategyExecutor()
                                
                                # Prepare data for strategy execution (set Date as index)
                                historical_for_strategy = historical.copy()
                                if 'Date' in historical_for_strategy.columns:
                                    historical_for_strategy.set_index('Date', inplace=True)
                                
                                signals, exec_error = executor.execute_strategy(code, historical_for_strategy)
                                
                                if exec_error:
                                    st.error(f"❌ 策略执行失败: {exec_error}")
                                elif signals is not None:
                                    num_buy_signals = len(signals[signals == 1])
                                    num_sell_signals = len(signals[signals == -1])
                                    st.success(f"✅ 策略执行成功，生成了 {num_buy_signals} 个买入信号和 {num_sell_signals} 个卖出信号")
                                    
                                    # Step 4: Run backtest
                                    st.markdown("### 📈 Backtesting Results")
                                    
                                    with st.spinner("运行回测..."):
                                        # Convert stop_loss and take_profit
                                        stop_loss_val = ai_stop_loss if ai_stop_loss > 0 else None
                                        take_profit_val = ai_take_profit if ai_take_profit > 0 else None
                                        
                                        backtest_results = executor.backtest_strategy(
                                            signals=signals,
                                            data=historical_for_strategy,
                                            initial_capital=ai_initial_capital,
                                            commission_rate=ai_commission,
                                            stop_loss=stop_loss_val,
                                            take_profit=take_profit_val
                                        )
                                        
                                        # Store results in session state
                                        st.session_state.ai_backtest_results = {
                                            'results': backtest_results,
                                            'symbol': symbol,
                                            'period': period_display,
                                            'strategy_name': strategy_name,
                                            'strategy_code': code,
                                            'strategy_description': strategy_description,
                                            'signals': signals,
                                            'historical': historical_for_strategy,
                                            'params': {
                                                'initial_capital': ai_initial_capital,
                                                'commission': ai_commission,
                                                'stop_loss': ai_stop_loss,
                                                'take_profit': ai_take_profit
                                            }
                                        }
                                        
                                        st.success("✅ 回测完成！")
                        else:
                            st.error(f"❌ 无法获取 {symbol} 的数据")
                    
                    except Exception as e:
                        st.error(f"❌ 错误: {str(e)}")
    
    elif analysis_mode == "Strategy Backtesting" and strategy_type == "SMA Strategy" and fetch_enabled:
        st.session_state.selected_symbol = symbol
        
        with st.spinner(f"Running SMA strategy backtest for {symbol}..."):
            try:
                # Fetch historical data for backtesting
                fetcher = StockDataFetcher(symbol)
                
                period = time_periods[selected_period]
                if use_custom_range and start_date and end_date:
                    historical = fetcher.get_historical_data_range(start_date, end_date)
                    period_display = f"{start_date} to {end_date}"
                else:
                    historical = fetcher.get_historical_data(period)
                    period_display = selected_period
                
                if historical is not None and not historical.empty:
                    # Run backtest
                    backtest_results = backtest_sma_strategy(
                        historical, 
                        short_window=short_window, 
                        long_window=long_window,
                        initial_capital=initial_capital,
                        commission=commission
                    )
                    
                    # Calculate performance metrics
                    metrics = calculate_performance_metrics(backtest_results)
                    
                    # Store results in session state
                    st.session_state.backtest_results = {
                        'results': backtest_results,
                        'metrics': metrics,
                        'symbol': symbol,
                        'period': period_display,
                        'params': {
                            'short_window': short_window,
                            'long_window': long_window,
                            'initial_capital': initial_capital,
                            'commission': commission
                        }
                    }
                    
                    st.success(f"✅ Backtest completed for {symbol}!")
                
                else:
                    st.error(f"❌ Could not fetch data for {symbol}")
            
            except Exception as e:
                st.error(f"❌ Error running backtest: {str(e)}")
                
    elif analysis_mode == "Single Stock" and fetch_enabled:
        st.session_state.selected_symbol = symbol
        
        with st.spinner(f"Fetching data for {symbol}..."):
            try:
                # Initialize data fetcher
                fetcher = StockDataFetcher(symbol)
                
                # Get stock info and historical data
                stock_info = fetcher.get_stock_info()
                
                if use_custom_range and start_date and end_date:
                    # Use custom date range
                    historical_data = fetcher.get_historical_data_range(start_date, end_date)
                    period_display = f"{start_date} to {end_date}"
                else:
                    # Use preset period
                    historical_data = fetcher.get_historical_data(time_periods[selected_period])
                    period_display = selected_period
                
                if stock_info is None:
                    st.error(f"❌ Stock symbol '{symbol}' not found. Please check the symbol and try again.")
                    return
                
                if historical_data.empty:
                    st.error(f"❌ No historical data available for '{symbol}' in the selected time period.")
                    return
                
                st.session_state.stock_data = {
                    'info': stock_info,
                    'historical': historical_data,
                    'symbol': symbol,
                    'period': period_display,
                    'chart_type': chart_type,
                    'chart_style': chart_style,
                    'show_volume': show_volume,
                    'show_technical': show_technical,
                    'indicators': {
                        'ma': show_ma,
                        'bollinger': show_bollinger,
                        'macd': show_macd,
                        'rsi': show_rsi,
                        'adx': show_adx,
                        'sar': show_sar,
                        'kdj': show_kdj,
                        'roc': show_roc,
                        'cci': show_cci,
                        'mtm': show_mtm,
                        'obv': show_obv,
                        'mfi': show_mfi,
                        'vpt': show_vpt,
                        'vr': show_vr,
                        'atr': show_atr,
                        'ichimoku': show_ichimoku,
                        'williams': show_williams,
                        'fibonacci': show_fibonacci
                    }
                }
                
                st.success(f"✅ Successfully loaded data for {symbol}")
                
            except Exception as e:
                st.error(f"❌ Error fetching data: {str(e)}")
                return
    
    elif analysis_mode == "Stock Comparison" and fetch_enabled:
        with st.spinner(f"Fetching comparison data for {', '.join(symbols)}..."):
            try:
                if use_custom_range and start_date and end_date:
                    comparison_data = fetch_comparison_data_range(symbols, start_date, end_date)
                    period_display = f"{start_date} to {end_date}"
                else:
                    comparison_data = fetch_comparison_data(symbols, time_periods[selected_period])
                    period_display = selected_period
                    
                if comparison_data:
                    st.session_state.comparison_data = {
                        'data': comparison_data,
                        'symbols': symbols,
                        'period': period_display,
                        'chart_type': chart_type,
                        'chart_style': chart_style,
                        'show_volume': show_volume
                    }
                    st.success(f"✅ Successfully loaded comparison data for {', '.join(symbols)}")
                else:
                    st.error("❌ Failed to fetch comparison data. Please check the symbols and try again.")
                    return
                    
            except Exception as e:
                st.error(f"❌ Error fetching comparison data: {str(e)}")
                return
    
    elif analysis_mode == "Strategy Backtesting" and strategy_type == "🤖 AI Strategy" and ai_mode == "Multi-Stock Screening" and fetch_enabled:
        # Multi-stock AI screening execution
        st.markdown("### 🔍 AI Multi-Stock Screening")
        
        # Step 1: Generate strategy code
        with st.spinner("🧠 AI正在生成筛选策略..."):
            from utils.ai_strategy_generator import AIStrategyGenerator
            from utils.stock_screener import StockScreener
            
            ai_gen = AIStrategyGenerator()
            code, strategy_name, error = ai_gen.generate_strategy(strategy_description)
            
            if error:
                st.error(f"❌ AI生成失败: {error}")
            elif code:
                st.success(f"✅ 策略生成成功: {strategy_name}")
                
                # Display generated code
                with st.expander("📄 查看筛选策略代码", expanded=False):
                    st.code(code, language="python")
                
                # Step 2: Screen stocks
                st.markdown(f"### 📊 Screening {len(stock_symbols)} stocks...")
                
                with st.spinner("正在筛选股票..."):
                    screener = StockScreener()
                    period = time_periods[selected_period]
                    
                    results, screen_error = screener.screen_stocks(
                        stock_symbols,
                        code,
                        period,
                        asset_type
                    )
                    
                    if screen_error:
                        st.warning(f"⚠️ 部分股票筛选出错:\n{screen_error}")
                    
                    if results:
                        st.success(f"✅ 筛选完成！找到 {len(results)} 只股票")
                        
                        # Store results in session state
                        st.session_state.screening_results = {
                            'results': results,
                            'strategy_name': strategy_name,
                            'strategy_code': code,
                            'strategy_description': strategy_description,
                            'period': selected_period,
                            'category': stock_category
                        }
                    else:
                        st.warning("❌ 没有股票符合筛选条件")
    
    # Display data based on mode
    if analysis_mode == "Single Stock" and st.session_state.stock_data:
        display_stock_analysis(st.session_state.stock_data)
    elif analysis_mode == "Stock Comparison" and st.session_state.get('comparison_data'):
        display_stock_comparison(st.session_state.comparison_data)
    elif analysis_mode == "Strategy Backtesting":
        # Handle different strategy types
        if st.session_state.get('backtest_results'):
            # Traditional SMA strategy results
            display_backtest_results(st.session_state.backtest_results)
        elif st.session_state.get('ai_backtest_results'):
            # AI single stock backtesting results
            display_ai_backtest_results(st.session_state.ai_backtest_results)
        elif st.session_state.get('screening_results'):
            # AI multi-stock screening results
            display_screening_results(st.session_state.screening_results)
    else:
        # Welcome message
        st.markdown("""
        ### Welcome to Stock Data Analysis! 👋
        
        **Get Started:**
        1. Enter a stock symbol in the sidebar (e.g., AAPL, GOOGL, MSFT)
        2. Select your preferred time period
        3. Click "Fetch Data" to load the analysis
        
        **Features:**
        - 📊 Comprehensive financial metrics table
        - 📈 Interactive stock price charts with technical indicators
        - ⚡ Quick indicator presets (Trend/Momentum/Volatility)
        - 📥 CSV export functionality
        - 🔄 Real-time data from Yahoo Finance
        
        **Quick Start Tips:**
        - Use **Trend** preset for long-term analysis
        - Use **Momentum** preset for short-term trading signals
        - Use **Volatility** preset to assess price stability
        - Use **Stock Comparison** to analyze multiple stocks side-by-side
        """)

def fetch_comparison_data(symbols, period):
    """Fetch data for multiple stocks for comparison"""
    comparison_data = {}
    
    for symbol in symbols:
        try:
            fetcher = StockDataFetcher(symbol)
            stock_info = fetcher.get_stock_info()
            historical_data = fetcher.get_historical_data(period)
            
            if stock_info and not historical_data.empty:
                comparison_data[symbol] = {
                    'info': stock_info,
                    'historical': historical_data
                }
            else:
                st.warning(f"⚠️ Could not fetch data for {symbol}")
                
        except Exception as e:
            st.warning(f"⚠️ Error fetching data for {symbol}: {str(e)}")
            continue
    
    return comparison_data if len(comparison_data) >= 2 else None

def fetch_comparison_data_range(symbols, start_date, end_date):
    """Fetch data for multiple stocks for comparison using custom date range"""
    comparison_data = {}
    
    for symbol in symbols:
        try:
            fetcher = StockDataFetcher(symbol)
            stock_info = fetcher.get_stock_info()
            historical_data = fetcher.get_historical_data_range(start_date, end_date)
            
            if stock_info and not historical_data.empty:
                comparison_data[symbol] = {
                    'info': stock_info,
                    'historical': historical_data
                }
            else:
                st.warning(f"⚠️ Could not fetch data for {symbol} in date range {start_date} to {end_date}")
                
        except Exception as e:
            st.warning(f"⚠️ Error fetching data for {symbol}: {str(e)}")
            continue
    
    return comparison_data if len(comparison_data) >= 2 else None

def display_stock_comparison(comparison_data):
    """Display side-by-side stock comparison"""
    data = comparison_data['data']
    symbols = comparison_data['symbols']
    period = comparison_data['period']
    chart_type = comparison_data['chart_type']
    
    st.header(f"📊 Stock Comparison: {', '.join(symbols)}")
    st.markdown("---")
    
    # Key metrics comparison table
    st.subheader("📋 Key Metrics Comparison")
    
    comparison_metrics = create_comparison_metrics_table(data)
    st.dataframe(comparison_metrics, use_container_width=True)
    
    st.markdown("---")
    
    # Price performance comparison chart
    st.subheader(f"📈 Price Performance Comparison - {period}")
    
    comparison_chart = create_comparison_chart(
        data, 
        period, 
        comparison_data.get('chart_style', 'Line'),
        comparison_data.get('show_volume', False)
    )
    st.plotly_chart(comparison_chart, use_container_width=True)
    
    # Relative performance (normalized to 100)
    st.subheader("📊 Relative Performance (Normalized)")
    
    relative_chart = create_relative_performance_chart(data, period)
    st.plotly_chart(relative_chart, use_container_width=True)
    
    # Export options
    export_col1, export_col2 = st.columns(2)
    
    with export_col1:
        # CSV Download for comparison
        try:
            csv_data = create_comparison_csv(data)
            csv_file = csv_data.to_csv(index=False)
            
            st.download_button(
                label="📥 Download Comparison CSV",
                data=csv_file,
                file_name=f"stock_comparison_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        except Exception as e:
            st.error(f"Error creating CSV: {str(e)}")
            st.download_button(
                label="📥 Download Comparison CSV (Unavailable)",
                data="Error generating CSV",
                file_name="error.txt",
                mime="text/plain",
                disabled=True,
                use_container_width=True
            )
    
    with export_col2:
        if st.button("📸 Export Charts as PNG", use_container_width=True):
            st.session_state.export_comparison_png = True
    
    # Handle PNG export for comparison charts
    if st.session_state.get('export_comparison_png', False):
        png_data = export_chart_as_png(comparison_chart, '_'.join(symbols), period, "Comparison")
        if png_data:
            st.download_button(
                label="Download Comparison Chart PNG",
                data=png_data,
                file_name=f"comparison_chart_{datetime.now().strftime('%Y%m%d_%H%M')}.png",
                mime="image/png",
                use_container_width=True
            )
        st.session_state.export_comparison_png = False

def create_comparison_metrics_table(data):
    """Create a comparison table of key financial metrics"""
    metrics_list = []
    
    for symbol, stock_data in data.items():
        info = stock_data['info']
        historical = stock_data['historical']
        
        # Latest price and performance
        latest_price = historical['Close'].iloc[-1] if not historical.empty else None
        price_change_1d = None
        price_change_1w = None
        
        if not historical.empty and len(historical) > 1:
            price_change_1d = ((historical['Close'].iloc[-1] / historical['Close'].iloc[-2]) - 1) * 100
            
        if not historical.empty and len(historical) > 5:
            price_change_1w = ((historical['Close'].iloc[-1] / historical['Close'].iloc[-6]) - 1) * 100
        
        metrics_list.append({
            'Symbol': symbol,
            'Company': info.get('longName', 'N/A')[:30] + '...' if len(info.get('longName', '')) > 30 else info.get('longName', 'N/A'),
            'Current Price': f"${latest_price:.2f}" if latest_price else 'N/A',
            '1D Change (%)': f"{price_change_1d:+.2f}%" if price_change_1d else 'N/A',
            '1W Change (%)': f"{price_change_1w:+.2f}%" if price_change_1w else 'N/A',
            'Market Cap': format_market_cap(info.get('marketCap', 'N/A')),
            'P/E Ratio': f"{info.get('forwardPE', info.get('trailingPE', 'N/A')):.2f}" if isinstance(info.get('forwardPE', info.get('trailingPE', 'N/A')), (int, float)) else 'N/A',
            'Dividend Yield': f"{info.get('dividendYield', 0) * 100:.2f}%" if info.get('dividendYield') else 'N/A',
            'Beta': f"{info.get('beta', 'N/A'):.2f}" if isinstance(info.get('beta', 'N/A'), (int, float)) else 'N/A'
        })
    
    return pd.DataFrame(metrics_list)

def format_market_cap(market_cap):
    """Format market cap for display"""
    if isinstance(market_cap, (int, float)):
        if market_cap >= 1e12:
            return f"${market_cap/1e12:.2f}T"
        elif market_cap >= 1e9:
            return f"${market_cap/1e9:.2f}B"
        elif market_cap >= 1e6:
            return f"${market_cap/1e6:.2f}M"
        else:
            return f"${market_cap:.0f}"
    return "N/A"

def create_comparison_chart(data, period, chart_style="Line", show_volume=False):
    """Create a comparison chart supporting both line and candlestick styles"""
    if show_volume:
        # Create subplots for price and volume
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.1,
            subplot_titles=['Stock Price Comparison', 'Volume Comparison'],
            row_heights=[0.7, 0.3]
        )
    else:
        fig = go.Figure()
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']  # Distinct colors
    
    for i, (symbol, stock_data) in enumerate(data.items()):
        historical = stock_data['historical']
        if not historical.empty:
            # Add price trace based on chart style
            if chart_style == "Candlestick":
                price_trace = go.Candlestick(
                    x=historical['Date'],
                    open=historical['Open'],
                    high=historical['High'],
                    low=historical['Low'],
                    close=historical['Close'],
                    name=symbol,
                    increasing_line_color=colors[i % len(colors)],
                    decreasing_line_color='red',
                    increasing_fillcolor=colors[i % len(colors)],
                    decreasing_fillcolor='red'
                )
            else:  # Line chart
                price_trace = go.Scatter(
                    x=historical['Date'],
                    y=historical['Close'],
                    mode='lines',
                    name=symbol,
                    line=dict(color=colors[i % len(colors)], width=2),
                    hovertemplate=f'<b>{symbol}</b><br>' +
                                 'Date: %{x}<br>' +
                                 'Price: $%{y:.2f}<extra></extra>'
                )
            
            if show_volume:
                fig.add_trace(price_trace, row=1, col=1)
            else:
                fig.add_trace(price_trace)
            
            # Add volume trace if requested
            if show_volume:
                fig.add_trace(go.Bar(
                    x=historical['Date'],
                    y=historical['Volume'],
                    name=f'{symbol} Volume',
                    marker_color=colors[i % len(colors)],
                    opacity=0.6,
                    showlegend=False
                ), row=2, col=1)
    
    if show_volume:
        fig.update_yaxes(title_text="Price ($)", row=1, col=1)
        fig.update_yaxes(title_text="Volume", row=2, col=1)
        fig.update_layout(height=700)
    else:
        fig.update_layout(
            yaxis_title='Price ($)',
            height=500
        )
    
    fig.update_layout(
        title=f'Stock Price Comparison - {period}',
        xaxis_title='Date',
        hovermode='x unified',
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig

def create_relative_performance_chart(data, period):
    """Create a normalized performance comparison (base 100)"""
    fig = go.Figure()
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
    
    for i, (symbol, stock_data) in enumerate(data.items()):
        historical = stock_data['historical']
        if not historical.empty:
            # Normalize to base 100 (first value = 100)
            normalized = (historical['Close'] / historical['Close'].iloc[0]) * 100
            
            fig.add_trace(go.Scatter(
                x=historical.index,
                y=normalized,
                mode='lines',
                name=symbol,
                line=dict(color=colors[i % len(colors)], width=2),
                hovertemplate=f'<b>{symbol}</b><br>' +
                             'Date: %{x}<br>' +
                             'Performance: %{y:.1f}<extra></extra>'
            ))
    
    fig.update_layout(
        title=f'Relative Performance Comparison (Base = 100) - {period}',
        xaxis_title='Date',
        yaxis_title='Performance Index (Base = 100)',
        hovermode='x unified',
        height=500,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    # Add horizontal line at 100
    fig.add_hline(y=100, line_dash="dash", line_color="gray", opacity=0.7)
    
    return fig

def create_comparison_csv(data):
    """Create CSV data for comparison export"""
    all_data = []
    
    for symbol, stock_data in data.items():
        info = stock_data['info']
        historical = stock_data['historical']
        
        # Add stock info row
        stock_row = {
            'Type': 'Stock Info',
            'Symbol': symbol,
            'Company Name': info.get('longName', 'N/A'),
            'Current Price': info.get('currentPrice', info.get('regularMarketPrice', 'N/A')),
            'Market Cap': info.get('marketCap', 'N/A'),
            'P/E Ratio': info.get('forwardPE', info.get('trailingPE', 'N/A')),
            'Beta': info.get('beta', 'N/A'),
            'Dividend Yield': info.get('dividendYield', 'N/A')
        }
        all_data.append(stock_row)
        
        # Add historical price data
        for date, row in historical.iterrows():
            # Ensure date is properly formatted
            if hasattr(date, 'strftime'):
                date_str = date.strftime('%Y-%m-%d')
            else:
                date_str = str(date)
            
            price_row = {
                'Type': 'Historical Price',
                'Symbol': symbol,
                'Date': date_str,
                'Open': row['Open'],
                'High': row['High'],
                'Low': row['Low'],
                'Close': row['Close'],
                'Volume': row['Volume']
            }
            all_data.append(price_row)
    
    return pd.DataFrame(all_data)

def display_stock_analysis(stock_data):
    """Display the complete stock analysis"""
    info = stock_data['info']
    historical = stock_data['historical']
    symbol = stock_data['symbol']
    period = stock_data['period']
    
    # Company header
    col1, col2 = st.columns([3, 1])
    
    with col1:
        company_name = info.get('longName', symbol)
        st.header(f"{company_name} ({symbol})")
        
        # Current price and change
        current_price = info.get('currentPrice', info.get('regularMarketPrice', 'N/A'))
        previous_close = info.get('previousClose', 'N/A')
        
        if current_price != 'N/A' and previous_close != 'N/A':
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100
            
            color = "green" if change >= 0 else "red"
            arrow = "↗️" if change >= 0 else "↘️"
            
            st.markdown(f"""
            <div style="font-size: 24px; font-weight: bold;">
                ${current_price:.2f} 
                <span style="color: {color};">{arrow} ${change:+.2f} ({change_percent:+.2f}%)</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"**Current Price:** ${current_price}")
    
    with col2:
        # Export options
        export_col1, export_col2, export_col3 = st.columns(3)
        
        with export_col1:
            # CSV Download button
            csv_data = prepare_csv_data(info, historical)
            csv_file = csv_data.to_csv(index=False)
            
            st.download_button(
                label="📥 CSV",
                data=csv_file,
                file_name=f"{symbol}_analysis_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with export_col2:
            if st.button("📸 PNG", help="Download chart as PNG image", use_container_width=True):
                st.session_state.export_png = True
        
        with export_col3:
            if st.button("📄 PPT", help="Download PowerPoint presentation", use_container_width=True):
                # Generate PPT presentation
                try:
                    with st.spinner("正在生成PowerPoint演示文稿..."):
                        # Get technical indicators data if available
                        technical_indicators_data = None
                        if hasattr(st.session_state, 'stock_data') and st.session_state.stock_data:
                            # Calculate technical indicators for PPT
                            checkbox_rsi = st.session_state.get('checkbox_rsi', False)
                            checkbox_macd = st.session_state.get('checkbox_macd', False)
                            
                            if checkbox_rsi or checkbox_macd:
                                # Calculate all technical indicators
                                all_indicators = calculate_technical_indicators(historical)
                                
                                # Extract only the requested indicators
                                technical_indicators_data = {}
                                if checkbox_rsi:
                                    technical_indicators_data['rsi'] = all_indicators['RSI']
                                if checkbox_macd:
                                    technical_indicators_data['macd'] = all_indicators['MACD']
                                    technical_indicators_data['macd_signal'] = all_indicators['MACD_Signal']
                        
                        # Get chart configuration
                        show_ma = st.session_state.get('checkbox_ma', False)
                        show_bollinger = st.session_state.get('checkbox_bollinger', False)
                        
                        # Generate presentation
                        ppt_path = create_stock_presentation(
                            symbol,
                            historical,
                            technical_indicators_data,
                            show_ma,
                            show_bollinger
                        )
                        
                        if ppt_path:
                            # Read the generated file
                            with open(ppt_path, 'rb') as ppt_file:
                                ppt_data = ppt_file.read()
                            
                            # Provide download
                            st.download_button(
                                label="📥 下载PPT",
                                data=ppt_data,
                                file_name=f"{symbol}_分析报告_{datetime.now().strftime('%Y%m%d')}.pptx",
                                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                                use_container_width=True
                            )
                            
                            # Clean up
                            import os
                            try:
                                os.remove(ppt_path)
                            except:
                                pass
                            
                            st.success("PowerPoint演示文稿已生成！")
                        else:
                            st.error("生成PowerPoint演示文稿时出错")
                            
                except Exception as e:
                    st.error(f"生成PPT时出错: {str(e)}")
    
    st.markdown("---")
    
    # Financial metrics table
    st.subheader("📊 Key Financial Metrics")
    
    metrics_data = prepare_metrics_table(info)
    
    # Display metrics in columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Market Data**")
        market_metrics = metrics_data[metrics_data['Category'] == 'Market Data']
        st.dataframe(market_metrics[['Metric', 'Value']], hide_index=True, width="stretch")
    
    with col2:
        st.markdown("**Valuation**")
        valuation_metrics = metrics_data[metrics_data['Category'] == 'Valuation']
        st.dataframe(valuation_metrics[['Metric', 'Value']], hide_index=True, width="stretch")
    
    with col3:
        st.markdown("**Financial Health**")
        financial_metrics = metrics_data[metrics_data['Category'] == 'Financial Health']
        st.dataframe(financial_metrics[['Metric', 'Value']], hide_index=True, width="stretch")
    
    st.markdown("---")
    
    # Interactive chart
    chart_type = stock_data.get('chart_type', 'Standard')
    
    # Get current show_technical status from session state (real-time)
    show_technical = st.session_state.get('checkbox_show_technical', stock_data.get('show_technical', False))
    
    # Build indicators_config from current session state (real-time)
    indicators_config = {
        'ma': st.session_state.get('checkbox_ma', False),
        'bollinger': st.session_state.get('checkbox_bollinger', False),
        'macd': st.session_state.get('checkbox_macd', False),
        'rsi': st.session_state.get('checkbox_rsi', False),
        'adx': st.session_state.get('checkbox_adx', False),
        'sar': st.session_state.get('checkbox_sar', False),
        'kdj': st.session_state.get('checkbox_kdj', False),
        'roc': st.session_state.get('checkbox_roc', False),
        'cci': st.session_state.get('checkbox_cci', False),
        'mtm': st.session_state.get('checkbox_mtm', False),
        'obv': st.session_state.get('checkbox_obv', False),
        'mfi': st.session_state.get('checkbox_mfi', False),
        'vpt': st.session_state.get('checkbox_vpt', False),
        'vr': st.session_state.get('checkbox_vr', False),
        'atr': st.session_state.get('checkbox_atr', False),
        'ichimoku': st.session_state.get('checkbox_ichimoku', False),
        'williams': st.session_state.get('checkbox_williams', False),
        'fibonacci': st.session_state.get('checkbox_fibonacci', False)
    }
    
    if not historical.empty:
        # Use dynamic technical chart if technical analysis is enabled
        if show_technical:
            st.subheader(f"📈 Technical Analysis - {period}")
            
            # Calculate technical indicators
            indicators = calculate_technical_indicators(historical)
            chart = create_dynamic_technical_chart(
                historical, 
                symbol, 
                indicators, 
                indicators_config, 
                stock_data.get('chart_style', 'Candlestick'),
                stock_data.get('show_volume', False)
            )
            st.plotly_chart(chart, use_container_width=True)
            
            # Display current indicator values for selected indicators
            display_current_indicators(indicators, symbol, indicators_config)
            
            # Handle PNG export
            if st.session_state.get('export_png', False):
                png_data = export_chart_as_png(chart, symbol, period, "Technical Analysis")
                if png_data:
                    st.download_button(
                        label="Download PNG Image",
                        data=png_data,
                        file_name=f"{symbol}_technical_analysis_{datetime.now().strftime('%Y%m%d_%H%M')}.png",
                        mime="image/png",
                        use_container_width=True
                    )
                st.session_state.export_png = False
        else:
            st.subheader(f"📈 Stock Price Chart - {period}")
            
            chart = create_advanced_stock_chart(
                historical, 
                symbol, 
                period, 
                stock_data.get('chart_style', 'Candlestick'),
                stock_data.get('show_volume', True),
                indicators_config
            )
            st.plotly_chart(chart, use_container_width=True)
            
            # Show current indicator values if any indicators are enabled
            if any(indicators_config.values()):
                indicators = calculate_technical_indicators(historical)
                display_current_indicators(indicators, symbol, indicators_config)
            
            # Handle PNG export
            if st.session_state.get('export_png', False):
                png_data = export_chart_as_png(chart, symbol, period, "Standard")
                if png_data:
                    st.download_button(
                        label="Download PNG Image",
                        data=png_data,
                        file_name=f"{symbol}_price_chart_{datetime.now().strftime('%Y%m%d_%H%M')}.png",
                        mime="image/png",
                        use_container_width=True
                    )
                st.session_state.export_png = False
        
        # News sentiment analysis section
        st.markdown("---")
        create_news_sentiment_ui(symbol)
        
        # Market events section  
        st.markdown("---")
        create_market_events_ui(symbol)
        
        # Historical data statistics (shown for both chart types)
        st.markdown("---")
        st.subheader("📋 Historical Data Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Highest Price", f"${historical['High'].max():.2f}")
        
        with col2:
            st.metric("Lowest Price", f"${historical['Low'].min():.2f}")
        
        with col3:
            avg_volume = historical['Volume'].mean()
            st.metric("Average Volume", f"{avg_volume:,.0f}")
        
        with col4:
            price_change = ((historical['Close'].iloc[-1] - historical['Close'].iloc[0]) / historical['Close'].iloc[0]) * 100
            st.metric("Period Return", f"{price_change:+.2f}%")
    else:
        st.warning("No historical data available for the selected time period.")

def prepare_metrics_table(info):
    """Prepare financial metrics table"""
    metrics = []
    
    # Market Data
    market_data = [
        ("Current Price", format_currency(info.get('currentPrice', info.get('regularMarketPrice')))),
        ("Previous Close", format_currency(info.get('previousClose'))),
        ("Open", format_currency(info.get('open', info.get('regularMarketOpen')))),
        ("Day Range", f"${info.get('dayLow', 'N/A')} - ${info.get('dayHigh', 'N/A')}" if info.get('dayLow') else 'N/A'),
        ("52 Week Range", f"${info.get('fiftyTwoWeekLow', 'N/A')} - ${info.get('fiftyTwoWeekHigh', 'N/A')}" if info.get('fiftyTwoWeekLow') else 'N/A'),
        ("Volume", format_number(info.get('volume', info.get('regularMarketVolume')))),
        ("Avg Volume", format_number(info.get('averageVolume'))),
    ]
    
    for metric, value in market_data:
        metrics.append({"Category": "Market Data", "Metric": metric, "Value": value})
    
    # Valuation
    valuation_data = [
        ("Market Cap", format_currency(info.get('marketCap'), is_large=True)),
        ("Enterprise Value", format_currency(info.get('enterpriseValue'), is_large=True)),
        ("P/E Ratio", format_ratio(info.get('trailingPE'))),
        ("Forward P/E", format_ratio(info.get('forwardPE'))),
        ("PEG Ratio", format_ratio(info.get('pegRatio'))),
        ("Price/Book", format_ratio(info.get('priceToBook'))),
        ("Price/Sales", format_ratio(info.get('priceToSalesTrailing12Months'))),
    ]
    
    for metric, value in valuation_data:
        metrics.append({"Category": "Valuation", "Metric": metric, "Value": value})
    
    # Financial Health
    financial_data = [
        ("Beta", format_ratio(info.get('beta'))),
        ("EPS", format_currency(info.get('trailingEps'))),
        ("Forward EPS", format_currency(info.get('forwardEps'))),
        ("Dividend Yield", format_percentage(info.get('dividendYield'))),
        ("Dividend Rate", format_currency(info.get('dividendRate'))),
        ("Payout Ratio", format_percentage(info.get('payoutRatio'))),
        ("Book Value", format_currency(info.get('bookValue'))),
    ]
    
    for metric, value in financial_data:
        metrics.append({"Category": "Financial Health", "Metric": metric, "Value": value})
    
    return pd.DataFrame(metrics)

def prepare_csv_data(info, historical):
    """Prepare data for CSV export"""
    # Combine key metrics and historical data
    csv_data = []
    
    # Add key metrics as rows
    key_metrics = {
        'Symbol': info.get('symbol', 'N/A'),
        'Company Name': info.get('longName', 'N/A'),
        'Current Price': info.get('currentPrice', info.get('regularMarketPrice', 'N/A')),
        'Previous Close': info.get('previousClose', 'N/A'),
        'Market Cap': info.get('marketCap', 'N/A'),
        'P/E Ratio': info.get('trailingPE', 'N/A'),
        'Dividend Yield': info.get('dividendYield', 'N/A'),
        'Beta': info.get('beta', 'N/A'),
        '52 Week High': info.get('fiftyTwoWeekHigh', 'N/A'),
        '52 Week Low': info.get('fiftyTwoWeekLow', 'N/A'),
    }
    
    # Create a summary section
    summary_df = pd.DataFrame([key_metrics])
    
    # Add historical data
    historical_copy = historical.copy()
    historical_copy.reset_index(inplace=True)
    historical_copy['Date'] = historical_copy['Date'].dt.strftime('%Y-%m-%d')
    
    # Combine both datasets
    combined_df = pd.concat([
        pd.DataFrame([{'Section': 'Company Summary'}]),
        summary_df,
        pd.DataFrame([{'Section': 'Historical Data'}]),
        historical_copy
    ], ignore_index=True)
    
    return combined_df

def format_currency(value, is_large=False):
    """Format currency values"""
    if value is None or value == 'N/A':
        return 'N/A'
    
    try:
        if is_large and value >= 1e9:
            return f"${value/1e9:.2f}B"
        elif is_large and value >= 1e6:
            return f"${value/1e6:.2f}M"
        elif is_large and value >= 1e3:
            return f"${value/1e3:.2f}K"
        else:
            return f"${value:.2f}"
    except (ValueError, TypeError):
        return 'N/A'

def format_number(value):
    """Format large numbers"""
    if value is None or value == 'N/A':
        return 'N/A'
    
    try:
        if value >= 1e9:
            return f"{value/1e9:.2f}B"
        elif value >= 1e6:
            return f"{value/1e6:.2f}M"
        elif value >= 1e3:
            return f"{value/1e3:.2f}K"
        else:
            return f"{value:,.0f}"
    except (ValueError, TypeError):
        return 'N/A'

def format_ratio(value):
    """Format ratio values"""
    if value is None or value == 'N/A':
        return 'N/A'
    
    try:
        return f"{value:.2f}"
    except (ValueError, TypeError):
        return 'N/A'

def format_percentage(value):
    """Format percentage values"""
    if value is None or value == 'N/A':
        return 'N/A'
    
    try:
        return f"{value*100:.2f}%"
    except (ValueError, TypeError):
        return 'N/A'

def create_advanced_stock_chart(data, symbol, period, chart_style="Candlestick", show_volume=True, indicators_config=None):
    """Create advanced stock chart with customizable style and volume overlay"""
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go
    
    if indicators_config is None:
        indicators_config = {}
    
    # Determine subplot layout
    rows = 2 if show_volume else 1
    row_heights = [0.7, 0.3] if show_volume else [1.0]
    subplot_titles = [f'{symbol} Stock Price']
    if show_volume:
        subplot_titles.append('Volume')
    
    fig = make_subplots(
        rows=rows, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.1,
        subplot_titles=subplot_titles,
        row_heights=row_heights
    )
    
    # Add price chart based on style
    if chart_style == "Candlestick":
        fig.add_trace(
            go.Candlestick(
                x=data['Date'],
                open=data['Open'],
                high=data['High'],
                low=data['Low'],
                close=data['Close'],
                name=f'{symbol} Price',
                increasing_line_color='#00ff00',
                decreasing_line_color='#ff0000'
            ),
            row=1, col=1
        )
    else:  # Line chart
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=data['Close'],
                mode='lines',
                name=f'{symbol} Price',
                line=dict(color='#1f77b4', width=2)
            ),
            row=1, col=1
        )
    
    # Add technical indicators if requested
    if indicators_config.get('ma', False):
        if len(data) >= 20:
            data_copy = data.copy()
            data_copy['SMA_20'] = data_copy['Close'].rolling(window=20).mean()
            fig.add_trace(
                go.Scatter(
                    x=data_copy['Date'],
                    y=data_copy['SMA_20'],
                    name='SMA 20',
                    line=dict(color='blue', width=2),
                    opacity=0.8
                ),
                row=1, col=1
            )
        
        if len(data) >= 50:
            data_copy = data.copy()
            data_copy['SMA_50'] = data_copy['Close'].rolling(window=50).mean()
            fig.add_trace(
                go.Scatter(
                    x=data_copy['Date'],
                    y=data_copy['SMA_50'],
                    name='SMA 50',
                    line=dict(color='orange', width=2),
                    opacity=0.8
                ),
                row=1, col=1
            )
    
    # Add Bollinger Bands if requested
    if indicators_config.get('bollinger', False) and len(data) >= 20:
        data_copy = data.copy()
        sma_20 = data_copy['Close'].rolling(window=20).mean()
        std_20 = data_copy['Close'].rolling(window=20).std()
        bb_upper = sma_20 + (std_20 * 2)
        bb_lower = sma_20 - (std_20 * 2)
        
        fig.add_trace(
            go.Scatter(
                x=data_copy['Date'],
                y=bb_upper,
                name='BB Upper',
                line=dict(color='red', width=1, dash='dash'),
                opacity=0.6
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=data_copy['Date'],
                y=bb_lower,
                name='BB Lower',
                line=dict(color='red', width=1, dash='dash'),
                fill='tonexty',
                opacity=0.2
            ),
            row=1, col=1
        )
    
    # Add volume chart if requested
    if show_volume:
        colors = ['red' if close < open else 'green' 
                 for close, open in zip(data['Close'], data['Open'])]
        
        fig.add_trace(
            go.Bar(
                x=data['Date'],
                y=data['Volume'],
                name='Volume',
                marker_color=colors,
                opacity=0.6
            ),
            row=2, col=1
        )
        
        # Update y-axis for volume
        fig.update_yaxes(title_text="Volume", row=2, col=1)
    
    # Update layout
    fig.update_layout(
        title=f'{symbol} Stock Analysis - {period}',
        xaxis_title='Date',
        yaxis_title='Price ($)',
        template='plotly_white',
        showlegend=True,
        height=700 if show_volume else 500,
        xaxis_rangeslider_visible=False
    )
    
    return fig

def create_enhanced_stock_chart(data, symbol, period, indicators_config):
    """Legacy wrapper function for backward compatibility"""
    return create_advanced_stock_chart(data, symbol, period, "Candlestick", True, indicators_config)

def export_chart_as_png(chart, symbol, period, chart_type):
    """Export Plotly chart as PNG with enhanced title and fallback to HTML"""
    try:
        import plotly.io as pio
        
        # Try to disable MathJax (common fix for Kaleido issues)
        try:
            pio.kaleido.scope.mathjax = None
        except:
            pass
        
        # Update chart title with branding
        chart.update_layout(
            title=f"{symbol} {chart_type} - {period} | Stock Analysis Tool",
            title_font_size=16,
            title_x=0.5,
            annotations=[
                dict(
                    text=f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    xref="paper", yref="paper",
                    x=1.0, y=-0.1, xanchor='right', yanchor='top',
                    font=dict(size=10, color="gray"),
                    showarrow=False
                )
            ]
        )
        
        # Try to export as PNG bytes
        png_bytes = pio.to_image(chart, format="png", width=1200, height=800, scale=2)
        return png_bytes
    
    except Exception as e:
        # Fallback: Export as HTML for manual browser export
        try:
            html_content = pio.to_html(
                chart, 
                include_plotlyjs=True, 
                config={'displayModeBar': True, 'toImageButtonOptions': {'format': 'png', 'filename': f'{symbol}_chart', 'height': 800, 'width': 1200, 'scale': 2}}
            )
            
            # Create a download for the HTML file that user can open and export manually
            html_filename = f"{symbol}_chart_for_png_export.html"
            
            st.error(f"PNG export failed: {str(e)}")
            st.info("💡 **Alternative**: Download the interactive HTML chart below. Open it in your browser and use the camera icon (📸) in the toolbar to export as PNG.")
            
            st.download_button(
                label="📄 Download Interactive HTML Chart",
                data=html_content,
                file_name=html_filename,
                mime="text/html",
                help="Open this file in your browser and use the camera icon to export as PNG"
            )
            
            return None
        
        except Exception as html_error:
            st.error(f"Both PNG and HTML export failed: PNG: {str(e)}, HTML: {str(html_error)}")
            return None

def display_current_indicators(indicators, symbol, indicators_config):
    """Display current values of technical indicators based on user selections"""
    import pandas as pd
    st.subheader("📉 Current Technical Indicators")
    
    metrics_to_show = []
    
    # Only show RSI if user selected it
    if indicators_config.get('rsi', False) and 'RSI' in indicators and not indicators['RSI'].empty:
        current_rsi = indicators['RSI'].iloc[-1]
        if not pd.isna(current_rsi):
            metrics_to_show.append(("RSI (14)", f"{current_rsi:.2f}", "Oversold < 30, Overbought > 70"))
    
    # Only show MACD if user selected it
    if indicators_config.get('macd', False) and 'MACD' in indicators and not indicators['MACD'].empty:
        current_macd = indicators['MACD'].iloc[-1]
        current_signal = indicators['MACD_Signal'].iloc[-1]
        if not pd.isna(current_macd) and not pd.isna(current_signal):
            macd_trend = "↑" if current_macd > current_signal else "↓"
            metrics_to_show.append(("MACD", f"{current_macd:.4f} {macd_trend}", None))
    
    # Only show moving averages if user selected them
    if indicators_config.get('ma', False):
        if 'SMA_20' in indicators and not indicators['SMA_20'].empty:
            current_sma20 = indicators['SMA_20'].iloc[-1]
            if not pd.isna(current_sma20):
                metrics_to_show.append(("SMA 20", f"${current_sma20:.2f}", None))
        
        if 'SMA_50' in indicators and not indicators['SMA_50'].empty:
            current_sma50 = indicators['SMA_50'].iloc[-1]
            if not pd.isna(current_sma50):
                metrics_to_show.append(("SMA 50", f"${current_sma50:.2f}", None))
    
    # Only show Bollinger Bands if user selected them
    if indicators_config.get('bollinger', False):
        if 'BB_Upper' in indicators and not indicators['BB_Upper'].empty:
            current_bb_upper = indicators['BB_Upper'].iloc[-1]
            current_bb_lower = indicators['BB_Lower'].iloc[-1]
            if not pd.isna(current_bb_upper) and not pd.isna(current_bb_lower):
                metrics_to_show.append(("BB Range", f"${current_bb_lower:.2f} - ${current_bb_upper:.2f}", None))
    
    # Display metrics in columns
    if metrics_to_show:
        num_cols = min(len(metrics_to_show), 4)
        cols = st.columns(num_cols)
        
        for i, (label, value, help_text) in enumerate(metrics_to_show):
            with cols[i % num_cols]:
                st.metric(label, value, help=help_text)
    else:
        st.info("Select technical indicators to view current values")

def display_backtest_results(backtest_data):
    """Display comprehensive strategy backtesting results"""
    results = backtest_data['results']
    metrics = backtest_data['metrics'] 
    symbol = backtest_data['symbol']
    period = backtest_data['period']
    params = backtest_data['params']
    
    st.header(f"🔄 SMA Strategy Backtest Results - {symbol}")
    st.markdown(f"**Period:** {period}")
    
    # Strategy Parameters
    st.subheader("📊 Strategy Parameters")
    param_col1, param_col2, param_col3, param_col4 = st.columns(4)
    
    with param_col1:
        st.metric("Short MA", f"{params['short_window']} days")
    with param_col2:
        st.metric("Long MA", f"{params['long_window']} days")
    with param_col3:
        st.metric("Initial Capital", f"${params['initial_capital']:,}")
    with param_col4:
        st.metric("Commission", f"{params['commission']*100:.2f}%")
    
    # Performance Metrics
    st.subheader("📈 Performance Metrics")
    
    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
    
    with metric_col1:
        st.metric(
            "Total Return", 
            f"{metrics['total_return']:.2f}%",
            delta=f"{metrics['total_return'] - metrics['buy_hold_return']:.2f}% vs Buy & Hold"
        )
        st.metric("Final Portfolio Value", f"${metrics['final_value']:,.2f}")
    
    with metric_col2:
        st.metric("Annual Return", f"{metrics['annual_return']:.2f}%")
        st.metric("Buy & Hold Return", f"{metrics['buy_hold_return']:.2f}%")
    
    with metric_col3:
        st.metric("Sharpe Ratio", f"{metrics['sharpe_ratio']:.2f}")
        st.metric("Volatility", f"{metrics['volatility']:.2f}%")
    
    with metric_col4:
        max_dd_color = "normal" if metrics['max_drawdown'] > -20 else "inverse"
        st.metric("Max Drawdown", f"{metrics['max_drawdown']:.2f}%", delta_color=max_dd_color)
        st.metric("Win Rate", f"{metrics['win_rate']:.1f}%")
    
    # Trading Statistics  
    st.subheader("💰 Trading Statistics")
    trade_col1, trade_col2 = st.columns(2)
    
    with trade_col1:
        st.metric("Total Trades", metrics['num_trades'])
    with trade_col2:
        st.metric("Buy Signals", metrics['num_buy_trades'])
    
    # Backtest Chart
    st.subheader("📊 Strategy Performance Chart")
    chart = create_backtest_chart(results, symbol)
    st.plotly_chart(chart, use_container_width=True)
    
    # Trade History
    if results['trades'] and len(results['trades']) > 0:
        st.subheader("📋 Trade History")
        trades_df = pd.DataFrame(results['trades'])
        
        # Validate required columns exist
        if 'Date' in trades_df.columns and 'Type' in trades_df.columns and 'Price' in trades_df.columns and 'Value' in trades_df.columns:
            trades_df['Date'] = pd.to_datetime(trades_df['Date']).dt.strftime('%Y-%m-%d')
            trades_df['Value'] = trades_df['Value'].apply(lambda x: f"${x:,.2f}")
            trades_df['Price'] = trades_df['Price'].apply(lambda x: f"${x:.2f}")
            
            # Display recent trades with color coding
            try:
                def highlight_trades(row):
                    if row['Type'] == 'Buy':
                        return ['background-color: #90EE90'] * len(row)
                    elif row['Type'] == 'Sell':
                        return ['background-color: #FFB6C1'] * len(row)
                    else:
                        return [''] * len(row)
                
                styled_df = trades_df.style.apply(highlight_trades, axis=1)
                st.dataframe(styled_df, use_container_width=True)
                
            except Exception as e:
                st.warning(f"Could not apply styling to trade history: {str(e)}")
                st.dataframe(trades_df, use_container_width=True)
        else:
            st.error("Trade data format is invalid - missing required columns")
    else:
        st.info("No trades were executed during the backtest period. This can happen if the strategy conditions were not met or the period was too short.")
    
    # Export Options
    st.subheader("📊 Export Results")
    export_col1, export_col2 = st.columns(2)
    
    with export_col1:
        # CSV Export
        if st.button("📄 Export Performance CSV", use_container_width=True):
            performance_data = {
                'Date': results['data']['Date'].dt.strftime('%Y-%m-%d'),
                'Close_Price': results['data']['Close'],
                'Portfolio_Value': results['data']['Portfolio_Value'], 
                'Strategy_Return': results['data']['Cumulative_Return'],
                'Buy_Hold_Return': results['data']['Buy_Hold_Return']
            }
            
            csv_data = pd.DataFrame(performance_data)
            csv_buffer = io.StringIO()
            csv_data.to_csv(csv_buffer, index=False)
            
            st.download_button(
                label="⬇️ Download Performance Data",
                data=csv_buffer.getvalue(),
                file_name=f"{symbol}_backtest_performance.csv",
                mime="text/csv"
            )
    
    with export_col2:
        # PNG Chart Export
        if st.button("🖼️ Export Chart as PNG", use_container_width=True):
            try:
                img_bytes = chart.to_image(format="png", width=1200, height=800)
                st.download_button(
                    label="⬇️ Download Chart",
                    data=img_bytes,
                    file_name=f"{symbol}_backtest_chart.png",
                    mime="image/png"
                )
            except Exception as e:
                st.warning("PNG export failed. Generating HTML fallback...")
                html_buffer = io.StringIO()
                chart.write_html(html_buffer)
                st.download_button(
                    label="⬇️ Download Chart (HTML)",
                    data=html_buffer.getvalue(),
                    file_name=f"{symbol}_backtest_chart.html",
                    mime="text/html"
                )

def display_ai_backtest_results(backtest_data):
    """Display AI strategy backtesting results with enhanced visualizations and AI chat assistant"""
    results = backtest_data['results']
    symbol = backtest_data['symbol']
    period = backtest_data['period']
    strategy_name = backtest_data['strategy_name']
    strategy_code = backtest_data['strategy_code']
    strategy_description = backtest_data['strategy_description']
    signals = backtest_data['signals']
    historical = backtest_data['historical']
    params = backtest_data['params']
    
    st.header(f"🤖 AI Strategy Backtest Results - {symbol}")
    st.markdown(f"**Strategy:** {strategy_name}")
    st.markdown(f"**Period:** {period}")
    
    # Initialize AI chat assistant in session state
    if 'ai_chat_assistant' not in st.session_state:
        from utils.ai_chat_assistant import AIChatAssistant
        st.session_state.ai_chat_assistant = AIChatAssistant()
        st.session_state.ai_chat_assistant.start_new_conversation(strategy_code, strategy_description)
        st.session_state.chat_messages = []
    
    # Strategy Description
    with st.expander("📝 Strategy Description", expanded=False):
        st.info(strategy_description)
    
    # Generated Code with AI Chat
    with st.expander("💻 Strategy Code & AI Optimization", expanded=True):
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("**Current Strategy Code:**")
            st.code(strategy_code, language="python")
        
        with col2:
            st.markdown("**🤖 AI Chat Assistant**")
            st.caption("与AI对话优化策略代码")
            
            # Display chat history
            chat_container = st.container()
            with chat_container:
                for msg in st.session_state.chat_messages:
                    if msg['role'] == 'user':
                        st.chat_message("user").write(msg['content'])
                    else:
                        st.chat_message("assistant").write(msg['content'])
            
            # Chat input
            user_input = st.text_input(
                "输入优化需求...",
                placeholder="例如：加个止损条件、调整RSI阈值为25/75",
                key="ai_chat_input"
            )
            
            if st.button("💬 Send", use_container_width=True):
                if user_input:
                    # Add user message
                    st.session_state.chat_messages.append({"role": "user", "content": user_input})
                    
                    # Get AI response
                    with st.spinner("AI思考中..."):
                        ai_reply, optimized_code, error = st.session_state.ai_chat_assistant.chat(user_input)
                        
                        if error:
                            st.error(f"❌ {error}")
                        elif ai_reply:
                            st.session_state.chat_messages.append({"role": "assistant", "content": ai_reply})
                            
                            # Update strategy code if optimized
                            if optimized_code:
                                backtest_data['strategy_code'] = optimized_code
                                st.success("✅ 策略代码已更新！刷新页面查看新代码并重新运行回测")
                    
                    st.rerun()
    
    # Strategy Parameters
    st.subheader("⚙️ Backtesting Parameters")
    param_col1, param_col2, param_col3, param_col4 = st.columns(4)
    
    with param_col1:
        st.metric("Initial Capital", f"${params['initial_capital']:,}")
    with param_col2:
        st.metric("Commission", f"{params['commission']*100:.2f}%")
    with param_col3:
        st.metric("Stop Loss", f"{params['stop_loss']*100:.1f}%" if params['stop_loss'] > 0 else "Disabled")
    with param_col4:
        st.metric("Take Profit", f"{params['take_profit']*100:.1f}%" if params['take_profit'] > 0 else "Disabled")
    
    # Performance Metrics
    st.subheader("📈 Performance Metrics")
    
    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
    
    with metric_col1:
        total_return_pct = results['total_return_pct']
        st.metric(
            "Total Return", 
            f"{total_return_pct:.2f}%",
            delta=f"{total_return_pct:.2f}%" if total_return_pct >= 0 else f"{total_return_pct:.2f}%"
        )
        st.metric("Final Portfolio Value", f"${results['final_equity']:,.2f}")
    
    with metric_col2:
        st.metric("Annualized Return", f"{results['annualized_return_pct']:.2f}%")
        st.metric("Total Trades", results['total_trades'])
    
    with metric_col3:
        st.metric("Sharpe Ratio", f"{results['sharpe_ratio']:.2f}")
        st.metric("Max Drawdown", f"{results['max_drawdown_pct']:.2f}%")
    
    with metric_col4:
        # Calculate win rate
        profitable_trades = sum(1 for t in results['trades'] if 'SELL' in t['type'] and len(results['trades']) > 1)
        win_rate = (profitable_trades / len([t for t in results['trades'] if 'SELL' in t['type']]) * 100) if len([t for t in results['trades'] if 'SELL' in t['type']]) > 0 else 0
        st.metric("Win Rate", f"{win_rate:.1f}%")
        st.metric("Buy Signals", len([s for s in signals if s == 1]))
    
    # Equity Curve Chart
    st.subheader("📊 Equity Curve & Trading Signals")
    
    # Create equity curve with trading signals
    equity_df = pd.DataFrame(results['equity_curve'])
    
    from plotly.subplots import make_subplots
    
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        row_heights=[0.7, 0.3],
        subplot_titles=(f'{symbol} Price & Signals', 'Portfolio Equity')
    )
    
    # Price chart with signals
    fig.add_trace(
        go.Candlestick(
            x=historical.index,
            open=historical['Open'],
            high=historical['High'],
            low=historical['Low'],
            close=historical['Close'],
            name='Price'
        ),
        row=1, col=1
    )
    
    # Buy signals
    buy_signals = historical[signals == 1]
    if len(buy_signals) > 0:
        fig.add_trace(
            go.Scatter(
                x=buy_signals.index,
                y=buy_signals['Low'] * 0.98,
                mode='markers',
                marker=dict(symbol='triangle-up', size=12, color='green'),
                name='Buy Signal'
            ),
            row=1, col=1
        )
    
    # Sell signals
    sell_signals = historical[signals == -1]
    if len(sell_signals) > 0:
        fig.add_trace(
            go.Scatter(
                x=sell_signals.index,
                y=sell_signals['High'] * 1.02,
                mode='markers',
                marker=dict(symbol='triangle-down', size=12, color='red'),
                name='Sell Signal'
            ),
            row=1, col=1
        )
    
    # Equity curve
    fig.add_trace(
        go.Scatter(
            x=equity_df['date'],
            y=equity_df['equity'],
            mode='lines',
            name='Portfolio Value',
            line=dict(color='blue', width=2)
        ),
        row=2, col=1
    )
    
    # Add initial capital line
    fig.add_hline(
        y=params['initial_capital'],
        line_dash="dash",
        line_color="gray",
        annotation_text="Initial Capital",
        row=2, col=1
    )
    
    fig.update_xaxes(title_text="Date", row=2, col=1)
    fig.update_yaxes(title_text="Price ($)", row=1, col=1)
    fig.update_yaxes(title_text="Portfolio Value ($)", row=2, col=1)
    
    fig.update_layout(
        height=800,
        showlegend=True,
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Trade History
    st.subheader("📋 Trade History")
    if results['trades'] and len(results['trades']) > 0:
        trades_df = pd.DataFrame(results['trades'])
        
        # Format the dataframe
        trades_df['date'] = pd.to_datetime(trades_df['date']).dt.strftime('%Y-%m-%d %H:%M')
        trades_df['value'] = trades_df['value'].apply(lambda x: f"${x:,.2f}")
        trades_df['price'] = trades_df['price'].apply(lambda x: f"${x:.2f}")
        
        # Rename columns
        trades_df.columns = ['Date', 'Action', 'Price', 'Quantity', 'Value']
        
        st.dataframe(trades_df, use_container_width=True, hide_index=True)
    else:
        st.info("⚠️ No trades executed. The strategy may not have generated enough buy/sell signals with the given data.")
    
    # AI Result Explanation
    st.subheader("🤖 AI Strategy Analysis")
    
    # Initialize explanation in session state
    if 'ai_explanation' not in st.session_state:
        st.session_state.ai_explanation = None
    
    if st.button("📊 Generate AI Explanation", use_container_width=True):
        with st.spinner("AI正在分析策略结果..."):
            from utils.ai_chat_assistant import AIChatAssistant
            assistant = AIChatAssistant()
            
            explanation, error = assistant.generate_result_explanation(
                strategy_description,
                {'metrics': {
                    'total_return': results['total_return_pct'],
                    'annual_return': results['annual_return'],
                    'max_drawdown': results['max_drawdown'],
                    'sharpe_ratio': results['sharpe_ratio'],
                    'total_trades': len(results['trades']),
                    'win_rate': (sum(1 for t in results['trades'] if t['action'] == 'sell' and float(t['value'].replace('$','').replace(',','')) > 0) / len(results['trades']) * 100) if results['trades'] else 0,
                    'profit_factor': 1.5  # Placeholder
                }}
            )
            
            if error:
                st.error(f"❌ {error}")
            elif explanation:
                st.session_state.ai_explanation = explanation
    
    if st.session_state.ai_explanation:
        st.markdown(st.session_state.ai_explanation)
    
    st.markdown("---")
    
    # Export options (always show)
    st.subheader("📥 Export Results")
    export_col1, export_col2 = st.columns(2)
    
    with export_col1:
        # CSV Export
        if st.button("📊 Export Trade Data (CSV)", use_container_width=True):
            if results['trades'] and len(results['trades']) > 0:
                csv_buffer = io.StringIO()
                trades_df = pd.DataFrame(results['trades'])
                trades_df.to_csv(csv_buffer, index=False)
                
                st.download_button(
                    label="⬇️ Download Trade History",
                    data=csv_buffer.getvalue(),
                    file_name=f"{symbol}_{strategy_name}_trades.csv",
                    mime="text/csv"
                )
            else:
                st.warning("No trade data available to export")
    
    with export_col2:
        # Chart Export
        if st.button("🖼️ Export Chart as PNG", use_container_width=True):
            try:
                img_bytes = fig.to_image(format="png", width=1400, height=900)
                st.download_button(
                    label="⬇️ Download Chart",
                    data=img_bytes,
                    file_name=f"{symbol}_{strategy_name}_chart.png",
                    mime="image/png"
                )
            except Exception as e:
                st.warning("PNG export failed. Generating HTML fallback...")
                html_buffer = io.StringIO()
                fig.write_html(html_buffer)
                st.download_button(
                    label="⬇️ Download Chart (HTML)",
                    data=html_buffer.getvalue(),
                    file_name=f"{symbol}_{strategy_name}_chart.html",
                    mime="text/html"
                )

def display_screening_results(screening_data):
    """Display AI stock screening results"""
    results = screening_data['results']
    strategy_name = screening_data['strategy_name']
    strategy_code = screening_data['strategy_code']
    strategy_description = screening_data['strategy_description']
    period = screening_data['period']
    category = screening_data['category']
    
    st.header(f"🔍 Stock Screening Results")
    st.markdown(f"**Strategy:** {strategy_name}")
    st.markdown(f"**Period:** {period} | **Category:** {category}")
    
    # Strategy Description
    with st.expander("📝 Screening Strategy", expanded=False):
        st.info(strategy_description)
    
    # Generated Code
    with st.expander("💻 Generated Strategy Code", expanded=False):
        st.code(strategy_code, language="python")
    
    # Results Summary
    st.subheader("📊 Screening Summary")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Stocks Screened", len(results))
    with col2:
        avg_score = sum(r['score'] for r in results) / len(results) if results else 0
        st.metric("Average Score", f"{avg_score:.2f}")
    with col3:
        buy_signals = sum(r['buy_signals'] for r in results)
        st.metric("Total Buy Signals", buy_signals)
    
    # Top Results Table
    st.subheader("🏆 Top Screened Stocks")
    
    if results:
        # Create DataFrame
        df = pd.DataFrame(results)
        
        # Format columns
        df['current_price'] = df['current_price'].apply(lambda x: f"${x:.2f}")
        df['buy_ratio'] = df['buy_ratio'].apply(lambda x: f"{x:.1f}%")
        
        # Rename columns for display
        df_display = df[['symbol', 'name', 'current_price', 'buy_signals', 'sell_signals', 'last_signal', 'buy_ratio', 'score']]
        df_display.columns = ['Symbol', 'Name', 'Price', 'Buy Signals', 'Sell Signals', 'Last Signal', 'Buy Ratio', 'Score']
        
        # Color code by score
        def highlight_score(row):
            score = float(row['Score'])
            if score >= 70:
                return ['background-color: #90EE90'] * len(row)  # Green
            elif score >= 40:
                return ['background-color: #FFFFE0'] * len(row)  # Yellow
            else:
                return ['background-color: #FFB6C1'] * len(row)  # Red
        
        try:
            styled_df = df_display.style.apply(highlight_score, axis=1)
            st.dataframe(styled_df, use_container_width=True, hide_index=True)
        except:
            st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Top 5 Recommendations
        st.subheader("⭐ Top 5 Recommendations")
        top_5 = results[:5]
        
        for i, stock in enumerate(top_5):
            with st.expander(f"#{i+1}: {stock['symbol']} - {stock['name']} (Score: {stock['score']})"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Current Price", f"${stock['current_price']:.2f}")
                with col2:
                    st.metric("Buy Signals", stock['buy_signals'])
                with col3:
                    st.metric("Last Signal", stock['last_signal'])
                
                st.markdown(f"**Buy Ratio:** {stock['buy_ratio']:.1f}%")
                st.markdown(f"**Sell Signals:** {stock['sell_signals']}")
        
        # Export Options
        st.subheader("📥 Export Results")
        col1, col2 = st.columns(2)
        
        with col1:
            # CSV Export
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)
            st.download_button(
                label="📄 Download CSV",
                data=csv_buffer.getvalue(),
                file_name=f"screening_results_{strategy_name}.csv",
                mime="text/csv",
                use_container_width=True
            )
    else:
        st.info("No stocks matched the screening criteria")

if __name__ == "__main__":
    main()
