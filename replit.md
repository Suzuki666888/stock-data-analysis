# Stock Data Analysis - Open Source Stock Analysis Platform

## Overview

**🎉 项目已升级至企业级UI/UX设计！**

This is a comprehensive, open-source Streamlit-based web application for professional stock market data analysis and visualization. The application provides advanced features including real-time stock data analysis, technical indicators, strategy backtesting, AI-powered news sentiment analysis, and professional report generation. 

**Key Achievements:**
- ✅ Complete feature implementation (6 major modules)
- ✅ Professional-grade strategy backtesting with SMA golden cross/death cross
- ✅ Custom indicator panel with persistent storage
- ✅ PowerPoint export functionality with comprehensive reports
- ✅ News sentiment analysis using Alpha Vantage AI
- ✅ **Enterprise-grade UI/UX with glassmorphism design**
- ✅ **Multi-page architecture (Home, Analysis, Investor Dashboard)**
- ✅ **Advanced animations and interactive effects**
- ✅ Full documentation and deployment guides prepared
- ✅ Docker containerization ready
- ✅ API keys removed for secure open source release
- ✅ Yahoo Finance rate limiting optimization

## User Preferences

Preferred communication style: Simple, everyday language.
Project Status: **Enterprise Edition - Ready for Investor Presentation** 🚀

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
  - `utils/chart_utils.py`: Manages chart creation and technical indicator calculations
- **Modular Design**: Clear separation of concerns between data fetching, visualization, and UI logic

### Data Processing
- **Data Validation**: Input validation for stock symbols and period selections
- **Technical Analysis**: Built-in calculation of moving averages and other technical indicators
- **Data Transformation**: Pandas-based data manipulation for chart-ready formats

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