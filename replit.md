# Stock Data Analysis - Hybrid Financial Analysis Platform

## Overview

This is a comprehensive, open-source Streamlit-based hybrid financial analysis platform combining traditional stock market analysis with Web3/blockchain data analysis. The platform serves as a dual-track analytical tool for FinTech students and retail traders.

**Core Capabilities:**
- **Traditional Finance**: Real-time stock data analysis, 20+ technical indicators, AI-powered strategy backtesting (DeepSeek API), news sentiment analysis, professional report generation
- **Web3/Blockchain**: Multi-chain wallet analysis, NFT portfolio tracking, transaction history analysis, DeFi data (Alchemy API integration)
- **Education**: Complete Learning Management System for quantitative trading education
- **Business Model**: Freemium SaaS with Free, Pro, and Premium tiers

## User Preferences

Preferred communication style: Simple, everyday language.
Project Status: Production-ready dual-track analysis platform 🚀
Target Users: FinTech students and retail traders
Platform Philosophy: Data analysis and visualization focused (not a trading/transaction platform)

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
- **Core Modules**: `app.py` as the entry point, supported by modular utilities for:
  - **Stock Analysis**: `stock_data.py`, `multi_asset_fetcher.py`, `chart_utils.py`
  - **AI Capabilities**: `ai_strategy_generator.py`, `ai_chat_assistant.py`, `stock_screener.py`, `strategy_executor.py`
  - **Web3 Analysis**: `alchemy_client.py`, `web3_wallet_analyzer.py`, `pages/web3_analysis.py`
  - **System**: `auth.py`, `subscription.py`, `payment.py`, `learning_system.py`, `env.py`
- **Modular Design**: Emphasizes clear separation of concerns with dedicated utility modules
- **Environment Management**: Centralized `utils/env.py` ensures consistent environment variable loading across all Streamlit pages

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
- **Yahoo Finance API**: Primary source for real-time and historical stock data via `yfinance` library
- **Alchemy API**: Multi-chain blockchain data (wallet balances, NFT metadata, transaction history, DeFi analytics)
- **DeepSeek API**: AI-powered strategy generation and analysis
- **Stripe API**: Payment processing and subscription management

### Python Libraries
- **Streamlit**: Web application development framework
- **yfinance**: Yahoo Finance API wrapper
- **alchemy-sdk**: Alchemy blockchain data API client
- **Pandas**: Data manipulation and analysis
- **Plotly**: Interactive charting and visualizations
- **NumPy**: Numerical operations
- **werkzeug**: Secure password hashing (PBKDF2-SHA256)
- **python-dotenv**: Environment variable management

### Database
- **PostgreSQL**: User authentication, subscription data, learning system content, and progress tracking

## Recent Architecture Changes (November 2025)

### Web3 Integration Implementation
**Decision**: Implemented as data analysis platform (not DApp)
- **Rationale**: Streamlit is a Python backend framework incompatible with browser-based wallet connections (MetaMask requires JavaScript)
- **Solution**: Focus on blockchain data analysis and visualization using Alchemy API
- **Scope**: Read-only analytics (wallet balances, NFT portfolios, transaction history, DeFi data)
- **Out of Scope**: Wallet connection, transaction signing, on-chain interactions

### Environment Variable Loading
**Challenge**: Streamlit multi-page apps execute each page independently, causing environment variables to not load
**Solution**: Created `utils/env.py` with idempotent `ensure_env_loaded()` function
**Implementation**: Called at the top of both `app.py` and `pages/web3_analysis.py`
**Result**: All pages now correctly access environment variables (ALCHEMY_API_KEY, DEEPSEEK_API_KEY, etc.)

### Web3 Features
**Implemented Capabilities:**
- Multi-chain support (Ethereum, Polygon, Arbitrum, Optimism, Base + testnets)
- Wallet asset analysis (native tokens, ERC-20, NFT counts)
- ERC-20 token portfolio with balance tracking
- NFT portfolio analysis with spam filtering and collection distribution
- Transaction history (dual-direction queries, multi-type filtering)
- Wallet activity scoring and visualization
- NFT floor price queries (via OpenSea integration)
- Token metadata queries (name, symbol, decimals)
- NFT holder queries and contract information

**Data Handling Robustness:**
- Smart value formatting supporting hex strings, scientific notation, decimals metadata
- DataFrame column validation preventing access errors
- Comprehensive error handling with user-friendly messages
- ENS domain name resolution