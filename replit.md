# Stock Data Analysis - Open Source Stock Analysis Platform

## Overview

This is a comprehensive, open-source Streamlit-based web application for professional stock market data analysis and visualization. The platform offers real-time stock data analysis, advanced technical indicators, strategy backtesting, AI-powered strategy creation and news sentiment analysis, professional report generation, and a complete Learning Management System for quantitative trading education. It is designed as a Freemium SaaS platform targeting FinTech students and retail traders, aiming to provide an intelligent quantitative analysis platform.

## User Preferences

Preferred communication style: Simple, everyday language.
Project Status: Freemium SaaS Platform with Learning System 🚀
Target Users: FinTech students and retail traders

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit for rapid prototyping and deployment
- **UI Components**: Wide layout with expandable sidebar, main content area for visualizations. Features a modern tech-themed UI with a dark theme, neon color system, gradient animations, and glassmorphism effects.
- **State Management**: Streamlit session state for persisting user selections and data.
- **Page Configuration**: Optimized for wide layout with stock market emoji branding.

### Data Layer
- **Data Source**: Yahoo Finance API via `yfinance` Python library.
- **Data Fetching**: Modular `StockDataFetcher` handles symbol validation, historical data retrieval, and metadata fetching for multi-asset support (Stocks, ETFs, Funds, Indices).

### Visualization Architecture
- **Charting Library**: Plotly for interactive financial charts with a dark theme and custom neon配色.
- **Chart Types**: Candlestick charts, volume charts, moving averages, and extensive technical indicator visualizations.

### Application Structure
- **Core Modules**: `app.py` as the entry point, supported by modular utilities for data fetching (`stock_data.py`, `multi_asset_fetcher.py`), charting (`chart_utils.py`), AI capabilities (`ai_strategy_generator.py`, `ai_chat_assistant.py`, `stock_screener.py`), strategy execution (`strategy_executor.py`), authentication (`auth.py`), subscription management (`subscription.py`, `payment.py`), and the Learning Management System (`learning_system.py`).
- **Modular Design**: Emphasizes clear separation of concerns.

### Data Processing
- **Data Validation**: Input validation for stock symbols and periods.
- **Technical Analysis**: Comprehensive suite of 20+ technical indicators across Trend, Momentum, Volume, Volatility, and Special categories.
- **Data Transformation**: Pandas for data manipulation.

### Key Features and Implementations
- **Learning Management System**: Offers courses, sequential lessons, quizzes, and an achievement/badge system (six milestone types). Tracks user progress and supports bilingual content.
- **Authentication & Subscription**: Secure user registration/login with PBKDF2-SHA256 hashing. Freemium SaaS model with Free, Pro, and Premium tiers, integrated with Stripe for payment processing.
- **Strategy Backtesting**: Unified architecture for SMA strategies and AI-powered strategies. AI strategies support single-stock backtesting and multi-stock screening with interactive AI chat for optimization and explanation.
- **Onboarding Flow**: 3-step guided tutorial with platform introduction, interactive demo, and strategy templates.

## External Dependencies

### APIs and Data Sources
- **Yahoo Finance API**: Primary source for real-time and historical stock data via `yfinance` library.
- **Stripe API**: For payment processing and subscription management.

### Python Libraries
- **Streamlit**: Web application development.
- **yfinance**: Yahoo Finance API wrapper.
- **Pandas**: Data manipulation and analysis.
- **Plotly**: Interactive charting.
- **NumPy**: Numerical operations.
- **werkzeug**: For secure password hashing (PBKDF2-SHA256).

### Database
- **PostgreSQL**: Used for user authentication, subscription data, learning management system content, and user progress tracking.