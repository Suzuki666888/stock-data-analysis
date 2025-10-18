# 📈 Deep Quant AI - Professional Stock Analysis System

<div align="center">

**🚀 A Powerful Stock Data Analysis and Visualization Platform**

*Professional-grade stock analysis tool developed by a sophomore FinTech student*

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.50+-red.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub Stars](https://img.shields.io/github/stars/Suzuki666888/stock-data-analysis?style=social)](https://github.com/Suzuki666888/stock-data-analysis)
[![GitHub Forks](https://img.shields.io/github/forks/Suzuki666888/stock-data-analysis?style=social)](https://github.com/Suzuki666888/stock-data-analysis)

</div>

---

## 👨‍💼 About the Author

<div align="center">

**👋 Hi, I'm Simon Qiu!**

🎓 **Sophomore FinTech Student** | 💻 **Full-Stack Developer** | 📊 **Quantitative Analysis Researcher**

</div>

> *"As a Financial Technology student, I deeply understand the urgent need for data analysis and visualization tools in modern financial markets. This project is a practical achievement that combines financial theory learned in class with programming skills. I hope this open-source platform will provide investors, researchers, and fellow students with a professional, user-friendly, and powerful stock analysis tool."*

### 💡 Motivation
- 📚 **Learning by Doing**: Combining financial knowledge with programming skills
- 🌟 **Open Source Spirit**: Believing that open source benefits more people through technological progress
- 📈 **Professional Tools**: Providing institutional-level analysis capabilities for individual investors
- 🤝 **Knowledge Sharing**: Helping more students and friends learn FinTech

### 🛠️ Technical Background
- **Programming Languages**: Python, JavaScript, SQL
- **Data Science**: Pandas, NumPy, Plotly, Streamlit
- **Finance Knowledge**: Technical analysis, quantitative trading, risk management
- **Learning Focus**: Machine learning, algorithmic trading, blockchain technology

---

## 💪 Core Advantages

A professional stock analysis platform built on Streamlit, integrating real-time data acquisition, technical indicator calculations, strategy backtesting, **AI-powered strategy generation**, and professional report generation. Whether you're a finance student, individual investor, or quantitative researcher, you'll find the analytical tools you need here.

## 🌟 Key Features

### 📊 Core Functionality
- **Real-time Stock Data**: Fetch global stock real-time prices and historical data via Yahoo Finance API
- **Multi-Asset Support**: Analyze stocks, ETFs, funds, and indices
- **Stock Comparison**: Simultaneously analyze and compare multiple stocks
- **Interactive Charts**: High-quality candlestick charts and technical indicator visualization based on Plotly
- **Technical Indicator Analysis**: 20+ built-in technical indicators (MA, MACD, RSI, Bollinger Bands, etc.)
- **Data Export**: Support for CSV, PNG, and PowerPoint export formats

### 🤖 Advanced Features
- **AI Strategy Generation**: Natural language to trading strategy code using DeepSeek API
- **Interactive AI Chat**: Optimize strategy code through conversational interface
- **Multi-Stock Screening**: Apply AI strategies to screen stock universes
- **Strategy Backtesting**: SMA golden cross/death cross automatic backtesting with Sharpe ratio, max drawdown, and other professional metrics
- **Custom Indicator Panel**: Save and manage personal technical indicator configurations
- **Professional Report Generation**: One-click generation of PowerPoint presentations with charts and analysis
- **Multiple Time Periods**: Flexible time range analysis from 1 day to 5 years

### 🎨 User Experience
- **Responsive Design**: Modern interface adapted to various screen sizes
- **Clean White Theme**: Professional white background design
- **English Interface**: Complete English language support
- **Real-time Updates**: Data and charts refresh in real-time
- **Error Handling**: Comprehensive error prompts and user guidance
- **Configuration Persistence**: User preferences and configurations automatically saved

## 🏗️ Technical Architecture

### Core Technology Stack
- **Frontend Framework**: Streamlit 1.50+
- **Data Processing**: Pandas, NumPy
- **Data Visualization**: Plotly, Kaleido
- **Data Sources**: Yahoo Finance (yfinance)
- **AI Integration**: DeepSeek API for strategy generation
- **Document Generation**: python-pptx
- **Runtime Environment**: Python 3.11+

### Project Structure
```
stock-data-analysis/
├── app.py                          # Main application entry
├── utils/                          # Utility modules
│   ├── stock_data.py              # Stock data fetching
│   ├── multi_asset_fetcher.py     # Multi-asset data fetcher
│   ├── chart_utils.py             # Basic chart utilities
│   ├── chart_utils_enhanced.py    # Advanced chart features
│   ├── strategy_backtesting.py    # Strategy backtesting engine
│   ├── custom_indicators.py       # Custom indicator management
│   ├── ai_strategy_generator.py   # AI strategy code generation
│   ├── ai_chat_assistant.py       # AI chat optimization assistant
│   ├── strategy_executor.py       # Secure strategy execution sandbox
│   ├── stock_screener.py          # Multi-stock screening engine
│   └── ppt_generator.py           # PowerPoint generator
├── .streamlit/
│   └── config.toml                # Streamlit configuration
├── pyproject.toml                 # Project dependencies
├── Dockerfile                     # Docker image build
├── docker-compose.yml             # Docker compose configuration
├── .env.example                   # Environment variable template
└── README.md                      # Project documentation
```

## 🚀 Quick Start

### System Requirements
- Python 3.11 or higher
- 8GB+ RAM (recommended)
- Stable internet connection (for fetching stock data)

### Installation Steps

#### 1. Clone the Repository
```bash
git clone https://github.com/Suzuki666888/stock-data-analysis.git
cd stock-data-analysis
```

#### 2. Create Virtual Environment (Recommended)
```bash
# Using venv
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

#### 3. Install Dependencies
```bash
# Install project using pip (recommended)
pip install -e .

# Or use uv (faster package manager)
pip install uv
uv pip install --system -e .
```

#### 4. API Key Configuration
The project requires DeepSeek API key for AI strategy generation (optional but recommended for full features).

**Get DeepSeek API Key:**
1. Visit [DeepSeek](https://platform.deepseek.com/)
2. Register an account
3. Get API key

**Configuration Methods:**

**Method 1: Environment Variables (Recommended)**
```bash
# Windows
set DEEPSEEK_API_KEY=your_api_key_here

# macOS/Linux
export DEEPSEEK_API_KEY=your_api_key_here
```

**Method 2: .env File**
Create a `.env` file in the project root:
```env
DEEPSEEK_API_KEY=your_api_key_here
```

**Method 3: Streamlit Secrets (Deployment Recommended)**
Create `.streamlit/secrets.toml` file:
```toml
DEEPSEEK_API_KEY = "your_api_key_here"
```

#### 5. Launch Application
```bash
# Default launch (uses repository config file, port 5000)
streamlit run app.py

# If you need to run on port 8501 (traditional Streamlit port)
streamlit run app.py --server.port 8501

# Or modify port settings in .streamlit/config.toml
```

- Default port (repository config): `http://localhost:5000`
- Traditional dev port: `http://localhost:8501` (requires manual specification)

## 📱 User Guide

### Basic Stock Analysis
1. **Select Analysis Mode**: Single Stock, Stock Comparison, or Strategy Backtesting
2. **Enter Stock Symbol**: e.g., AAPL, GOOGL, TSLA, etc.
3. **Select Time Period**: 1 day to 5 years
4. **Click "Fetch Data"**: Retrieve data and generate charts

### Technical Indicator Analysis
1. **Enable Technical Analysis**: Check "Show Technical Analysis"
2. **Select Indicators**: 
   - Moving Averages (MA20, MA50)
   - MACD Indicator
   - RSI Relative Strength Index
   - Bollinger Bands
   - And 15+ more indicators
3. **Custom Configuration**: Use custom indicator panel to save commonly used configurations

### AI Strategy Backtesting
1. **Select "Strategy Backtesting" mode**
2. **Choose AI Strategy**
3. **Describe Strategy**: Use natural language to describe your trading strategy
4. **Single Stock or Multi-Stock**: Choose between backtesting on single asset or screening multiple stocks
5. **View Results**:
   - Total return and annualized return
   - Sharpe ratio
   - Maximum drawdown
   - Trade signal charts
   - AI-generated result explanations

### Multi-Stock Screening
1. **Select Stock Category**: Tech, Finance, Healthcare, or Consumer
2. **Describe Screening Strategy**: Natural language description of criteria
3. **View Results**: Ranked stocks with buy signals and scores
4. **Export**: Download results as CSV or PNG

### Data Export
- **CSV Export**: Complete stock data and indicators
- **PNG Export**: High-resolution chart images
- **PPT Export**: Professional analysis report presentations

## ⚙️ Advanced Configuration

### Streamlit Configuration
Edit `.streamlit/config.toml` file to customize application behavior:

**Production/Docker Configuration (Recommended):**
```toml
[server]
port = 5000
address = "0.0.0.0"
headless = true

[theme]
primaryColor = "#FF6B6B"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"

[browser]
gatherUsageStats = false
```

**Local Development Configuration:**
```toml
[server]
port = 8501
address = "localhost"
headless = false
```

### Environment Variables
| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `DEEPSEEK_API_KEY` | Optional | DeepSeek API key for AI strategy generation | None |

## 🐳 Docker Deployment

### Using Docker
```bash
# Build image
docker build -t stock-analysis .

# Run container
docker run -p 5000:5000 -e DEEPSEEK_API_KEY=your_api_key stock-analysis
```

Access: `http://localhost:5000`

### Docker Compose
```bash
# Using docker-compose
docker-compose up -d
```

Access: `http://localhost:5000`

**docker-compose.yml Configuration:**
```yaml
version: '3.8'
services:
  stock-analysis:
    build: .
    ports:
      - "5000:5000"  # Production port
    environment:
      - DEEPSEEK_API_KEY=your_api_key_here
    volumes:
      - ./data:/app/data
```

## 📊 Feature Demonstrations

### Single Stock Analysis
- Real-time price display and historical trends
- Complete financial metrics table
- Interactive candlestick charts
- Technical indicator overlays

### Stock Comparison
- Side-by-side performance comparison
- Return comparison charts
- Correlation analysis
- Risk metrics comparison

### AI Strategy Backtesting
- Natural language strategy description
- Automated code generation
- Trading signal generation
- Detailed performance metrics
- Backtest result visualization
- Risk assessment reports
- AI-powered result explanations

### Multi-Stock Screening
- AI-driven stock filtering
- Batch processing of stock universes
- Algorithmic ranking and scoring
- Export capabilities

## 🤝 Contribution Guidelines

We welcome community contributions! Please follow these steps:

### Development Environment Setup
1. Fork this project
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Install project dependencies: `pip install -e .`
4. Install development tools: `pip install pytest black flake8 mypy`
5. Run tests: `pytest`
6. Commit changes: `git commit -m 'Add amazing feature'`
7. Push branch: `git push origin feature/amazing-feature`
8. Create Pull Request

### Code Standards
- Follow PEP 8 Python code standards
- Use Black for code formatting
- Add type annotations
- Write unit tests
- Update relevant documentation

### Feature Suggestions
We especially welcome the following types of contributions:
- New technical indicator implementations
- More strategy backtesting algorithms
- User interface improvements
- Performance optimizations
- Documentation improvements

## 📋 Roadmap

### 🎯 Short-term Goals (2025 Q1-Q2)
- [x] ✅ Add more technical indicators (20+ indicators implemented)
- [x] ✅ AI-powered strategy generation
- [x] ✅ Multi-asset support (stocks, ETFs, funds, indices)
- [ ] 📱 Mobile responsive optimization
- [ ] ⚡ Performance optimization and caching mechanism
- [ ] 📊 More chart type support

### 🚀 Mid-term Goals (2025 Q3-Q4)  
- [ ] 🤖 Machine learning price prediction models
- [ ] 💼 Portfolio optimization tools
- [ ] 🔔 Real-time price alert system
- [ ] 📡 RESTful API interface development
- [ ] 🏦 Futures and options data support

### 🌟 Long-term Vision (2026+)
- [ ] 📱 Native mobile app development
- [ ] ☁️ Cloud service SaaS version
- [ ] 🏢 Enterprise-level features and permission management
- [ ] 🎯 Algorithmic trading signal interface
- [ ] 🎓 Educational version and course materials

## 🔧 Troubleshooting

### Common Issues

**Q: Cannot fetch stock data**
A: Check network connection and verify stock symbol is correct; ensure Yahoo Finance service is available

**Q: AI strategy generation not working**
A: Confirm DeepSeek API key is correctly configured

**Q: Charts display abnormally**
A: Try clearing browser cache or using incognito mode

**Q: High memory usage**
A: Reduce number of stocks analyzed simultaneously or shorten time range

### Performance Optimization Tips
- Use SSD storage to improve startup speed
- Increase RAM to improve large dataset processing capability
- Use proxy server to improve API access speed
- Regularly clean cache files

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details

## 🔒 Pre-release Security Check

Before releasing to GitHub, perform the following security checks:

```bash
# Use professional tools to scan for keys (recommended)
pip install trufflehog
trufflehog git file://. --since-commit HEAD~50

# Or use gitleaks
docker run --rm -v "$PWD:/path" zricethezav/gitleaks:latest detect --source="/path" -v

# Manually check git history
git log --all --full-history -- "*secrets*" "*key*" "*.env" | head -20
git log --all -S "DEEPSEEK_API_KEY" --source --all
```

**Important Reminder**: If any API keys are found in git history, please:
1. Immediately revoke all exposed API keys
2. Regenerate new keys
3. Consider cleaning git history or creating a new repository

## 🙏 Acknowledgments

Thanks to the following open source projects and services:
- [Streamlit](https://streamlit.io/) - Excellent Python web application framework
- [yfinance](https://github.com/ranaroussi/yfinance) - Yahoo Finance API wrapper
- [Plotly](https://plotly.com/) - Powerful data visualization library
- [DeepSeek](https://www.deepseek.com/) - AI model for strategy generation
- [Pandas](https://pandas.pydata.org/) - Core data processing tool

## 📞 Contact & Support

<div align="center">

### 🤝 Welcome to Connect!

**Author**: Simon Qiu  
**Email**: [SimonQiu123@outlook.com](mailto:SimonQiu123@outlook.com)  
**Major**: Sophomore Financial Technology Student

</div>

**💌 Feel free to contact me for:**
- 🔧 **Technical Questions**: Project usage, code issues, feature suggestions
- 📚 **Academic Exchange**: FinTech, quantitative analysis, programming learning
- 🚀 **Collaboration Opportunities**: Open source contributions, project collaboration, internship opportunities
- 💡 **Creative Ideas**: New feature concepts, product improvement suggestions

**🌟 Other Support Channels:**
- **GitHub Issues**: [Submit Issues](https://github.com/Suzuki666888/stock-data-analysis/issues)
- **GitHub Discussions**: [Community Discussions](https://github.com/Suzuki666888/stock-data-analysis/discussions)
- **Project Documentation**: [Full Documentation](https://github.com/Suzuki666888/stock-data-analysis/wiki)

> *"As a student developer, I deeply understand the importance of continuous learning and communication. If you have any questions or suggestions while using this project, please don't hesitate to contact me! I will respond as soon as possible and help resolve issues. I also warmly welcome fellow developers to exchange technical insights and learning experiences!"*

---

<div align="center">

## 🌟 Support This Project

**If this project helps you, please consider:**

⭐ **Star the Repository** - Click the star button in the upper right corner to support the project  
🐛 **Report Issues** - Help improve the project through Issues  
🤝 **Contribute** - Fork the project and submit Pull Requests  
📧 **Contact Author** - Email to share your user experience  

**Your support motivates me to keep improving!**

</div>

---

## ⚖️ Disclaimer

> **Important Notice**: This software is completely open source and is for **educational and research purposes only**.  
> 
> - 📚 **Educational Tool**: Suitable for finance and computer science students to learn and use
> - 🔬 **Research Platform**: Supports academic research and quantitative analysis experiments
> - ⚠️ **Investment Risk**: All investment decisions should be based on your own research and professional judgment
> - 🚫 **Liability Limitation**: The author is not responsible for any investment losses or decision outcomes
> 
> **Stock investment carries risks. Enter the market with caution!**

---

<div align="center">

**📧 Developer**: [Simon Qiu](mailto:SimonQiu123@outlook.com) | **🎓 FinTech Student** | **💻 Open Source Enthusiast**

*Built with ❤️ by a FinTech Student*

</div>
