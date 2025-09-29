# Stock Data Analysis Application

## Overview

This is a Streamlit-based web application for stock market data analysis and visualization. The application allows users to analyze stock performance through interactive charts, technical indicators, and historical data visualization. It leverages Yahoo Finance as the primary data source and provides real-time stock information with customizable time periods and technical analysis tools.

## User Preferences

Preferred communication style: Simple, everyday language.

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