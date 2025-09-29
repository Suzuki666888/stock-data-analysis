# 📈 Stock Data Analysis - 专业股票分析系统

一个功能强大的股票数据分析和可视化工具，基于Streamlit构建，提供实时股票数据分析、技术指标计算、策略回测、新闻情绪分析和专业报告生成功能。

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.50+-red.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🌟 主要特性

### 📊 核心功能
- **实时股票数据**: 通过Yahoo Finance API获取全球股票实时价格和历史数据
- **多股票对比**: 支持同时分析和对比多只股票的表现
- **交互式图表**: 基于Plotly的高质量蜡烛图和技术指标可视化
- **技术指标分析**: 内置20多种技术指标（MA、MACD、RSI、布林带等）
- **数据导出**: 支持CSV、PNG、PowerPoint格式导出

### 🤖 高级功能
- **策略回测**: SMA金叉死叉策略自动回测，包含夏普比率、最大回撤等专业指标
- **新闻情绪分析**: 基于Alpha Vantage AI的实时股票新闻情绪分析
- **自定义指标面板**: 保存和管理个人技术指标组合配置
- **专业报告生成**: 一键生成包含图表和分析的PowerPoint演示文稿
- **多时间周期**: 支持1天到5年的灵活时间范围分析

### 🎨 用户体验
- **响应式设计**: 适配各种屏幕尺寸的现代化界面
- **中英文双语**: 完整的中文本地化支持
- **实时更新**: 数据和图表实时刷新
- **错误处理**: 完善的错误提示和用户引导
- **配置持久化**: 用户偏好和配置自动保存

## 🏗️ 技术架构

### 核心技术栈
- **前端框架**: Streamlit 1.50+
- **数据处理**: Pandas, NumPy
- **数据可视化**: Plotly, Kaleido
- **数据源**: Yahoo Finance (yfinance), Alpha Vantage API
- **文档生成**: python-pptx
- **运行环境**: Python 3.11+

### 项目结构
```
stock-data-analysis/
├── app.py                          # 主应用程序入口
├── utils/                          # 工具模块
│   ├── stock_data.py              # 股票数据获取
│   ├── chart_utils.py             # 基础图表工具
│   ├── chart_utils_enhanced.py    # 高级图表功能
│   ├── strategy_backtesting.py    # 策略回测引擎
│   ├── custom_indicators.py       # 自定义指标管理
│   ├── news_sentiment.py          # 新闻情绪分析
│   └── ppt_generator.py           # PowerPoint生成器
├── .streamlit/
│   └── config.toml                # Streamlit配置
├── pyproject.toml                 # 项目依赖配置
├── Dockerfile                     # Docker镜像构建
├── docker-compose.yml             # Docker编排配置
├── .env.example                   # 环境变量模板
└── README.md                      # 项目文档
```

## 🚀 快速开始

### 环境要求
- Python 3.11 或更高版本
- 8GB+ RAM （推荐）
- 稳定的网络连接（用于获取股票数据）

### 安装步骤

#### 1. 克隆项目
```bash
git clone https://github.com/yourusername/stock-data-analysis.git
cd stock-data-analysis
```

#### 2. 创建虚拟环境 (推荐)
```bash
# 使用venv
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

#### 3. 安装依赖
```bash
# 使用pip安装项目 (推荐)
pip install -e .

# 或使用uv (更快的包管理器)
pip install uv
uv pip install --system -e .
```

#### 4. API密钥配置
项目需要Alpha Vantage API密钥来获取新闻情绪数据（可选）。

**获取Alpha Vantage API密钥:**
1. 访问 [Alpha Vantage](https://www.alphavantage.co/)
2. 免费注册账户
3. 获取API密钥（免费版每天500次调用）

**配置方法:**

**方法1: 环境变量 (推荐)**
```bash
# Windows
set ALPHA_VANTAGE_API_KEY=your_api_key_here

# macOS/Linux
export ALPHA_VANTAGE_API_KEY=your_api_key_here
```

**方法2: .env文件**
在项目根目录创建`.env`文件：
```env
ALPHA_VANTAGE_API_KEY=your_api_key_here
```

**方法3: Streamlit Secrets (部署推荐)**
创建`.streamlit/secrets.toml`文件：
```toml
ALPHA_VANTAGE_API_KEY = "your_api_key_here"
```

#### 5. 启动应用
```bash
# 默认启动 (使用仓库配置文件，端口5000)
streamlit run app.py

# 如果需要在8501端口运行 (传统Streamlit端口)
streamlit run app.py --server.port 8501

# 或者修改 .streamlit/config.toml 中的端口设置
```

- 默认端口 (仓库配置): `http://localhost:5000`
- 传统开发端口: `http://localhost:8501` (需手动指定)

## 📱 使用指南

### 基础股票分析
1. **选择分析模式**: Single Stock（单股分析）、Stock Comparison（多股对比）、Strategy Backtesting（策略回测）
2. **输入股票代码**: 如 AAPL、GOOGL、TSLA等
3. **选择时间周期**: 1天到5年
4. **点击"Fetch Data"**: 获取数据并生成图表

### 技术指标分析
1. **启用技术分析**: 勾选"Show Technical Analysis"
2. **选择指标**: 
   - 移动平均线 (MA20, MA50)
   - MACD指标
   - RSI相对强弱指标
   - 布林带
3. **自定义配置**: 使用自定义指标面板保存常用配置

### 策略回测功能
1. **选择"Strategy Backtesting"模式**
2. **配置回测参数**:
   - 短期MA周期 (默认5天)
   - 长期MA周期 (默认20天)
   - 初始资金 (默认$10,000)
3. **查看回测结果**:
   - 总收益率和年化收益率
   - 夏普比率
   - 最大回撤
   - 交易信号图表

### 新闻情绪分析
1. **获取API密钥**: 配置Alpha Vantage API
2. **选择时间范围**: 1-30天
3. **分析结果查看**:
   - 情绪分布图表
   - 新闻文章列表
   - 来源统计

### 数据导出
- **CSV导出**: 完整的股票数据和指标
- **PNG导出**: 高清图表图像
- **PPT导出**: 专业分析报告演示文稿

## ⚙️ 高级配置

### Streamlit配置
编辑`.streamlit/config.toml`文件自定义应用行为：

**生产/Docker配置 (推荐):**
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

**本地开发配置:**
```toml
[server]
port = 8501
address = "localhost"
headless = false
```

### 环境变量说明
| 变量名 | 必需 | 说明 | 默认值 |
|--------|------|------|---------|
| `ALPHA_VANTAGE_API_KEY` | 可选 | Alpha Vantage API密钥，用于新闻情绪分析 | 无 |

## 🐳 Docker部署

### 使用Docker运行
```bash
# 构建镜像
docker build -t stock-analysis .

# 运行容器
docker run -p 5000:5000 -e ALPHA_VANTAGE_API_KEY=your_api_key stock-analysis
```

访问: `http://localhost:5000`

### Docker Compose
```bash
# 使用docker-compose
docker-compose up -d
```

访问: `http://localhost:5000`

**docker-compose.yml配置:**
```yaml
version: '3.8'
services:
  stock-analysis:
    build: .
    ports:
      - "5000:5000"  # 生产端口
    environment:
      - ALPHA_VANTAGE_API_KEY=your_api_key_here
    volumes:
      - ./data:/app/data
```

## 📊 功能演示

### 单股票分析
- 实时价格显示和历史走势
- 完整的财务指标表格
- 交互式蜡烛图表
- 技术指标叠加显示

### 多股票对比
- 并排性能对比
- 收益率比较图表
- 相关性分析
- 风险指标对比

### 策略回测
- 自动化交易信号生成
- 详细的性能指标计算
- 回测结果可视化
- 风险评估报告

### 新闻情绪分析
- AI驱动的情绪评分
- 实时新闻聚合
- 情绪趋势分析
- 新闻来源统计

## 🤝 贡献指南

我们欢迎社区贡献！请遵循以下步骤：

### 开发环境设置
1. Fork 这个项目
2. 创建功能分支: `git checkout -b feature/amazing-feature`
3. 安装项目依赖: `pip install -e .`
4. 安装开发工具: `pip install pytest black flake8 mypy`
5. 运行测试: `pytest`
6. 提交更改: `git commit -m 'Add amazing feature'`
7. 推送分支: `git push origin feature/amazing-feature`
8. 创建Pull Request

### 代码规范
- 遵循PEP 8 Python代码规范
- 使用Black进行代码格式化
- 添加类型注解
- 编写单元测试
- 更新相关文档

### 功能建议
我们特别欢迎以下类型的贡献：
- 新的技术指标实现
- 更多策略回测算法
- 用户界面改进
- 性能优化
- 文档完善

## 📋 路线图

### 短期目标 (Q1 2024)
- [ ] 添加更多技术指标 (KDJ、威廉指标等)
- [ ] 支持期货和期权数据
- [ ] 移动端优化
- [ ] 多语言支持扩展

### 中期目标 (Q2-Q3 2024)
- [ ] 机器学习价格预测
- [ ] 投资组合优化工具
- [ ] 实时告警系统
- [ ] API接口开发

### 长期目标 (Q4 2024)
- [ ] 移动应用开发
- [ ] 云服务版本
- [ ] 企业级功能
- [ ] 算法交易接口

## 🔧 故障排除

### 常见问题

**Q: 无法获取股票数据**
A: 检查网络连接和股票代码是否正确，确保Yahoo Finance服务可用

**Q: 新闻情绪分析不工作**
A: 确认Alpha Vantage API密钥已正确配置且有剩余调用次数

**Q: 图表显示异常**
A: 尝试清除浏览器缓存或使用无痕模式

**Q: 内存占用过高**
A: 减少同时分析的股票数量或缩短时间范围

### 性能优化建议
- 使用SSD存储提高启动速度
- 增加RAM提高大数据集处理能力
- 使用代理服务器提高API访问速度
- 定期清理缓存文件

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🔒 发布前安全检查

在发布到GitHub前，请进行以下安全检查：

```bash
# 使用专业工具扫描密钥 (推荐)
pip install trufflehog
trufflehog git file://. --since-commit HEAD~50

# 或使用gitleaks
docker run --rm -v "$PWD:/path" zricethezav/gitleaks:latest detect --source="/path" -v

# 手动检查git历史
git log --all --full-history -- "*secrets*" "*key*" "*.env" | head -20
git log --all -S "ALPHA_VANTAGE_API_KEY" --source --all
```

**重要提醒**: 如果在git历史中发现了任何API密钥，请：
1. 立即撤销所有暴露的API密钥
2. 重新生成新的密钥
3. 考虑清理git历史或创建新的仓库

## 🙏 致谢

感谢以下开源项目和服务：
- [Streamlit](https://streamlit.io/) - 优秀的Python Web应用框架
- [yfinance](https://github.com/ranaroussi/yfinance) - Yahoo Finance API包装器
- [Plotly](https://plotly.com/) - 强大的数据可视化库
- [Alpha Vantage](https://www.alphavantage.co/) - 金融数据和新闻API
- [Pandas](https://pandas.pydata.org/) - 数据处理核心工具

## 📞 支持

- **GitHub Issues**: [提交问题](https://github.com/yourusername/stock-data-analysis/issues)
- **文档**: [完整文档](https://github.com/yourusername/stock-data-analysis/wiki)
- **社区讨论**: [GitHub Discussions](https://github.com/yourusername/stock-data-analysis/discussions)

## ⭐ 如果这个项目对您有帮助，请给我们一个星标！

---

**免责声明**: 本软件仅用于教育和研究目的。所有投资决策应基于您自己的研究和判断。我们不对任何投资损失承担责任。股票投资有风险，入市需谨慎。