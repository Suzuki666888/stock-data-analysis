# Stock Data Analysis - Open Source Stock Analysis Platform

## Overview

**🎉 项目已准备开源发布！**

This is a comprehensive, open-source Streamlit-based web application for professional stock market data analysis and visualization. The application provides advanced features including real-time stock data analysis, technical indicators, strategy backtesting, **AI-powered strategy creation with DeepSeek**, AI-powered news sentiment analysis, and professional report generation. 

**Key Achievements:**
- ✅ Complete feature implementation (7 major modules)
- ✅ **NEW: Interactive AI Chat Assistant** for iterative strategy optimization
- ✅ **NEW: AI Stock Screener** with multi-asset batch processing
- ✅ **NEW: Multi-Asset Support** (Stocks, ETFs, Funds, Indices)
- ✅ AI-powered strategy creation using DeepSeek API
- ✅ AI-generated strategy result explanations
- ✅ Professional-grade strategy backtesting with SMA golden cross/death cross
- ✅ Custom indicator panel with persistent storage
- ✅ PowerPoint export functionality with comprehensive reports
- ✅ Full documentation and deployment guides prepared
- ✅ Docker containerization ready
- ✅ API keys removed for secure open source release

## User Preferences

Preferred communication style: Simple, everyday language.
Project Status: **Ready for GitHub publication** 🚀

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web framework for rapid prototyping and deployment
- **UI Components**: Wide layout with expandable sidebar for controls and main content area for visualizations
- **State Management**: Streamlit session state to persist user selections and fetched data across interactions
- **Page Configuration**: Optimized for wide layout with stock market emoji branding

### Data Layer
- **Data Source**: Yahoo Finance API through the `yfinance` Python library
- **Data Fetching**: Modular `StockDataFetcher` class that handles:
  - Stock symbol validation and normalization
  - Historical data retrieval with configurable time periods
  - Basic company information and metadata fetching
  - Error handling for invalid symbols and API failures

### Visualization Architecture
- **Charting Library**: Plotly for interactive financial charts
- **Chart Types**: 
  - Candlestick charts for OHLC data
  - Volume charts as subplots
  - Moving averages overlays (MA20, MA50)
  - Technical indicator visualizations
- **Chart Utilities**: Dedicated module for chart creation and technical analysis calculations

### Application Structure
- **Main Application**: `app.py` serves as the entry point with UI layout and user interaction logic
- **Utility Modules**:
  - `utils/stock_data.py`: Handles all data fetching operations
  - `utils/multi_asset_fetcher.py`: Multi-asset data fetcher (stocks, ETFs, funds, indices)
  - `utils/chart_utils.py`: Manages chart creation and technical indicator calculations
  - `utils/ai_strategy_generator.py`: AI-powered strategy code generation
  - `utils/ai_chat_assistant.py`: Interactive AI chat for code optimization and result explanation
  - `utils/strategy_executor.py`: Secure strategy execution sandbox
  - `utils/stock_screener.py`: AI-driven multi-stock screening engine
- **Modular Design**: Clear separation of concerns between data fetching, visualization, AI processing, and UI logic

### Data Processing
- **Data Validation**: Input validation for stock symbols and period selections
- **Technical Analysis**: Comprehensive suite of 20+ technical indicators across 5 categories:
  - **Trend Indicators**: MA, EMA, MACD, DMI/ADX, Parabolic SAR, Ichimoku Cloud
  - **Momentum Indicators**: RSI, KDJ, ROC, CCI, MTM, Williams %R
  - **Volume Indicators**: OBV, MFI, VPT, VR
  - **Volatility Indicators**: Bollinger Bands, ATR
  - **Special Indicators**: Fibonacci Retracement
- **Data Transformation**: Pandas-based data manipulation for chart-ready formats

### Recent Updates (October 2025)

**🎨 UI/UX Redesign - Modern Tech Theme (October 16, 2025):**

Deep Quant AI现已采用全新的现代科技风格界面！

**视觉升级亮点：**
- ✅ **深色主题配色**：深空蓝背景 (#0A0E27) + 次级深蓝 (#141B3D)
- ✅ **霓虹色彩系统**：
  - 主色调：霓虹蓝 (#00D9FF)
  - 涨跌配色：霓虹绿 (#00FFB3) / 霓虹粉红 (#FF006E)
  - 辅助色：科技橙 (#FFB800)、科技紫 (#B24BF3)
- ✅ **渐变动效**：标题发光动画、按钮悬停渐变效果
- ✅ **毛玻璃效果**：卡片和容器采用半透明背景 + 模糊效果
- ✅ **图表主题**：Plotly深色模板 + 自定义霓虹配色
- ✅ **品牌升级**：
  - 新Logo：🚀 Deep Quant AI
  - 英文标语：INTELLIGENT QUANTITATIVE ANALYSIS PLATFORM
  - 中文特色：实时数据 • AI策略 • 专业回测 • 智能分析

**技术实现：**
- Streamlit自定义CSS样式系统
- Plotly图表深色主题配置
- 响应式渐变色方案
- 优化的视觉层次结构



**🆕 Major Architecture Refactoring (October 14, 2025):**

**New Unified Strategy Backtesting Architecture:**
The application now uses a hierarchical structure where all strategy-related features are organized under a single "Strategy Backtesting" module:

**Strategy Backtesting (Main Module):**
- **SMA Strategy**: Traditional moving average crossover strategy (single stock)
- **AI Strategy**: AI-powered strategy generation with two modes:
  - **Single Stock Backtesting**: Apply AI-generated strategy to individual stocks/ETFs/funds/indices
  - **Multi-Stock Screening**: Apply AI strategy to screen multiple stocks simultaneously

**Key Architectural Changes:**
- ✅ **Consolidated Structure**: Removed standalone "AI Strategy Backtesting" and "AI Stock Screener" modes
- ✅ **Hierarchical Design**: AI features are now properly nested within Strategy Backtesting
- ✅ **Integrated Workflow**: Stock screening is now part of AI strategy backtesting, not a separate feature
- ✅ **Improved UX**: Users select strategy type first, then choose between single stock or multi-stock application

**AI Strategy Features (Integrated):**
- ✅ **Interactive AI Chat Assistant**: Real-time code optimization through conversational interface
- ✅ **AI-Generated Result Explanations**: Automated analysis and insights for strategy performance
- ✅ **Multi-Asset Support**: Stocks, ETFs, Funds, and Indices (for single stock mode)
- ✅ **Multi-Stock Screening**: Apply AI strategies to screen stock universes (Tech, Finance, Healthcare, Consumer)
- ✅ **Smart Scoring System**: Algorithmic ranking based on strategy signals
- ✅ **Comprehensive Backtesting**: Support for stop-loss/take-profit parameters
- ✅ **Export Capabilities**: CSV/PNG export for results

⚠️ **Note**: Prototype implementation for educational use; see security notes in code

**Technical Indicators Expansion:**
- ✅ Added 15 new professional-grade technical indicators
- ✅ Implemented Wilder's smoothing method for DMI/ADX with mutual exclusivity rules
- ✅ Proper Parabolic SAR with trend initialization and SAR clamping to prior highs/lows
- ✅ Enhanced UI with categorized indicator selection (Trend/Momentum/Volume/Volatility)
- ✅ Dynamic chart panels supporting 15+ simultaneous indicators
- ✅ Quick preset buttons for common analysis scenarios

**Critical Bug Fixes:**
- ✅ Fixed indicators_config real-time update: users can now toggle indicators after fetching data
- ✅ Fixed Wilder smoothing function: added length check to handle datasets shorter than smoothing window
- ✅ Fixed show_technical logic: technical chart displays regardless of chart type when enabled
- ✅ Fixed Quick Examples auto-population using on_change callback (final solution)
- ✅ Fixed Trade History/Export display: always visible even with 0 trades
- ✅ All features tested and verified working correctly with comprehensive end-to-end tests

## External Dependencies

### APIs and Data Sources
- **Yahoo Finance API**: Primary data source accessed through `yfinance` library for real-time and historical stock data
- **Data Coverage**: Supports global stock markets with symbol-based lookup

### Python Libraries
- **Streamlit**: Web application framework and UI components
- **yfinance**: Yahoo Finance data wrapper for stock market data
- **Pandas**: Data manipulation and analysis
- **Plotly**: Interactive charting and visualization
- **NumPy**: Numerical computing for technical indicator calculations

### Deployment Requirements
- **Runtime**: Python 3.7+ environment
- **Package Management**: Standard pip-based dependency management
- **Web Server**: Streamlit's built-in development server for local deployment