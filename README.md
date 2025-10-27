# 📈 Deep Quant AI - 专业股票分析系统

<div align="center">

**🚀 一个功能强大的股票数据分析和可视化平台**

*由大二金融科技学生独立开发的专业级股票分析工具*

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.50+-red.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub Stars](https://img.shields.io/github/stars/Suzuki666888/stock-data-analysis?style=social)](https://github.com/Suzuki666888/stock-data-analysis)
[![GitHub Forks](https://img.shields.io/github/forks/Suzuki666888/stock-data-analysis?style=social)](https://github.com/Suzuki666888/stock-data-analysis)

</div>

---

## 👨‍💼 关于作者

<div align="center">

**👋 Hi，我是Simon Qiu！**

🎓 **金融科技专业大二学生** | 💻 **全栈开发爱好者** | 📊 **量化分析研究者**

</div>

> *"作为一名金融科技专业的学生，我深知现代金融市场对于数据分析和可视化工具的迫切需求。这个项目是我将课堂所学的金融理论与编程技能相结合的实践成果。我希望通过这个开源平台，为更多的投资者、研究者和同学们提供一个专业、易用、功能强大的股票分析工具。"*

### 💡 创作初衷
- 📚 **学以致用**: 将金融课程知识与编程技能结合实践
- 🌟 **开源精神**: 相信开源能让更多人受益于技术进步  
- 📈 **专业工具**: 为个人投资者提供机构级别的分析能力
- 🤝 **知识分享**: 帮助更多同学和朋友学习金融科技

### 🛠️ 技术背景
- **编程语言**: Python, JavaScript, SQL
- **数据科学**: Pandas, NumPy, Plotly, Streamlit
- **金融知识**: 技术分析、量化交易、风险管理
- **学习方向**: 机器学习、算法交易、区块链技术

---

## 💪 核心优势

基于Streamlit构建的专业股票分析平台，集成实时数据获取、技术指标计算、策略回测、**AI智能策略生成**和专业报告生成于一体。无论您是金融专业学生、个人投资者还是量化研究者，都能在这里找到所需的分析工具。

## 🌟 主要特性

### 📊 核心功能
- **实时股票数据**: 通过Yahoo Finance API获取全球股票实时价格和历史数据
- **多资产支持**: 支持股票、ETF、基金、指数等多种资产类型分析
- **多股票对比**: 支持同时分析和对比多只股票的表现
- **交互式图表**: 基于Plotly的高质量蜡烛图和技术指标可视化
- **技术指标分析**: 内置20多种技术指标（MA、MACD、RSI、布林带等）
- **数据导出**: 支持CSV、PNG、PowerPoint格式导出

### 🤖 高级功能
- **AI策略生成**: 使用DeepSeek API将自然语言转换为交易策略代码
- **AI交互优化**: 通过对话界面优化策略代码
- **多股筛选**: 应用AI策略批量筛选股票池
- **策略回测**: SMA金叉死叉策略自动回测，包含夏普比率、最大回撤等专业指标
- **自定义指标面板**: 保存和管理个人技术指标组合配置
- **专业报告生成**: 一键生成包含图表和分析的PowerPoint演示文稿
- **多时间周期**: 支持1天到5年的灵活时间范围分析

### 🎨 用户体验
- **响应式设计**: 适配各种屏幕尺寸的现代化界面
- **简洁白色主题**: 专业的白色背景设计
- **英文界面**: 完整的英文语言支持
- **实时更新**: 数据和图表实时刷新
- **错误处理**: 完善的错误提示和用户引导
- **配置持久化**: 用户偏好和配置自动保存

## 🏗️ 技术架构

### 核心技术栈
- **前端框架**: Streamlit 1.50+
- **数据处理**: Pandas, NumPy
- **数据可视化**: Plotly, Kaleido
- **数据源**: Yahoo Finance (yfinance)
- **AI集成**: DeepSeek API用于策略生成
- **文档生成**: python-pptx
- **运行环境**: Python 3.11+

### 项目结构
```
stock-data-analysis/
├── app.py                          # 主应用程序入口
├── utils/                          # 工具模块
│   ├── stock_data.py              # 股票数据获取
│   ├── multi_asset_fetcher.py     # 多资产数据获取器
│   ├── chart_utils.py             # 基础图表工具
│   ├── chart_utils_enhanced.py    # 高级图表功能
│   ├── strategy_backtesting.py    # 策略回测引擎
│   ├── custom_indicators.py       # 自定义指标管理
│   ├── ai_strategy_generator.py   # AI策略代码生成
│   ├── ai_chat_assistant.py       # AI对话优化助手
│   ├── strategy_executor.py       # 安全策略执行沙箱
│   ├── stock_screener.py          # 多股筛选引擎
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
git clone https://github.com/Suzuki666888/stock-data-analysis.git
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
项目需要DeepSeek API密钥来实现AI策略生成功能（可选但推荐用于完整功能）。

**获取DeepSeek API密钥:**
1. 访问 [DeepSeek](https://platform.deepseek.com/)
2. 注册账户
3. 获取API密钥

**配置方法:**

**方法1: 环境变量 (推荐)**
```bash
# Windows
set DEEPSEEK_API_KEY=your_api_key_here

# macOS/Linux
export DEEPSEEK_API_KEY=your_api_key_here
```

**方法2: .env文件**
在项目根目录创建`.env`文件：
```env
DEEPSEEK_API_KEY=your_api_key_here
```

**方法3: Streamlit Secrets (部署推荐)**
创建`.streamlit/secrets.toml`文件：
```toml
DEEPSEEK_API_KEY = "your_api_key_here"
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
   - 以及15+种其他指标
3. **自定义配置**: 使用自定义指标面板保存常用配置

### AI策略回测
1. **选择"Strategy Backtesting"模式**
2. **选择AI Strategy**
3. **描述策略**: 使用自然语言描述您的交易策略
4. **单股或多股**: 选择单个资产回测或多股筛选
5. **查看结果**:
   - 总收益率和年化收益率
   - 夏普比率
   - 最大回撤
   - 交易信号图表
   - AI生成的结果解释

### 多股筛选
1. **选择股票类别**: 科技、金融、医疗或消费
2. **描述筛选策略**: 用自然语言描述筛选标准
3. **查看结果**: 带买入信号和评分的股票排名
4. **导出**: 下载CSV或PNG格式结果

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
| `DEEPSEEK_API_KEY` | 可选 | DeepSeek API密钥，用于AI策略生成 | 无 |

## 🐳 Docker部署

### 使用Docker运行
```bash
# 构建镜像
docker build -t stock-analysis .

# 运行容器
docker run -p 5000:5000 -e DEEPSEEK_API_KEY=your_api_key stock-analysis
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
      - DEEPSEEK_API_KEY=your_api_key_here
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

### AI策略回测
- 自然语言策略描述
- 自动化代码生成
- 交易信号生成
- 详细的性能指标计算
- 回测结果可视化
- 风险评估报告
- AI驱动的结果解释

### 多股筛选
- AI驱动的股票过滤
- 批量处理股票池
- 算法排名和评分
- 导出功能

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

### 🎯 短期目标 (2025 Q1-Q2)
- [x] ✅ 添加更多技术指标 (已实现20+种指标)
- [x] ✅ AI智能策略生成
- [x] ✅ 多资产支持 (股票、ETF、基金、指数)
- [ ] 📱 移动端响应式优化
- [ ] ⚡ 性能优化和缓存机制
- [ ] 📊 更多图表类型支持

### 🚀 中期目标 (2025 Q3-Q4)  
- [ ] 🤖 机器学习价格预测模型
- [ ] 💼 投资组合优化工具
- [ ] 🔔 实时价格告警系统
- [ ] 📡 RESTful API接口开发
- [ ] 🏦 期货和期权数据支持

### 🌟 长期愿景 (2026+)
- [ ] 📱 原生移动应用开发
- [ ] ☁️ 云服务SaaS版本
- [ ] 🏢 企业级功能和权限管理
- [ ] 🎯 算法交易信号接口
- [ ] 🎓 教学版本和课程配套

## 🔧 故障排除

### 常见问题

**Q: 无法获取股票数据**
A: 检查网络连接和股票代码是否正确，确保Yahoo Finance服务可用

**Q: AI策略生成不工作**
A: 确认DeepSeek API密钥已正确配置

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
git log --all -S "DEEPSEEK_API_KEY" --source --all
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
- [DeepSeek](https://www.deepseek.com/) - AI策略生成模型
- [Pandas](https://pandas.pydata.org/) - 数据处理核心工具

## 📞 联系与支持

<div align="center">

### 🤝 欢迎交流与咨询！

**作者**: Simon Qiu  
**邮箱**: [SimonQiu123@outlook.com](mailto:SimonQiu123@outlook.com)  
**专业**: 金融科技专业大二学生

</div>

**💌 欢迎您联系我：**
- 🔧 **技术问题**: 项目使用、代码问题、功能建议
- 📚 **学术交流**: 金融科技、量化分析、编程学习  
- 🚀 **合作机会**: 开源贡献、项目合作、实习机会
- 💡 **创意想法**: 新功能构思、产品改进建议

**🌟 其他支持渠道:**
- **GitHub Issues**: [提交问题](https://github.com/Suzuki666888/stock-data-analysis/issues)
- **GitHub Discussions**: [社区讨论](https://github.com/Suzuki666888/stock-data-analysis/discussions)
- **项目文档**: [完整文档](https://github.com/Suzuki666888/stock-data-analysis/wiki)

> *"作为一名学生开发者，我深知持续学习和交流的重要性。如果您在使用过程中有任何问题或建议，请不要犹豫联系我！我会尽快回复并协助解决。同时，也非常欢迎同行的朋友们一起交流技术和学习心得！"*

---

<div align="center">

## 🌟 支持这个项目

**如果这个项目对您有帮助，请考虑：**

⭐ **给个星标** - 点击右上角的星标按钮支持项目  
🐛 **反馈问题** - 通过Issues帮助改进项目  
🤝 **参与贡献** - Fork项目并提交Pull Request  
📧 **联系作者** - 发邮件分享您的使用体验  

**您的支持是我继续改进的动力！**

</div>

---

## ⚖️ 免责声明

> **重要提醒**: 本软件完全开源且仅用于**教育和研究目的**。  
> 
> - 📚 **教育工具**: 适合金融、计算机专业学生学习使用  
> - 🔬 **研究平台**: 支持学术研究和量化分析实验  
> - ⚠️ **投资风险**: 所有投资决策应基于您自己的研究和专业判断  
> - 🚫 **责任限制**: 作者不对任何投资损失或决策结果承担责任  
> 
> **股票投资有风险，入市需谨慎！**

---

<div align="center">

**📧 开发者**: [Simon Qiu](mailto:SimonQiu123@outlook.com) | **🎓 金融科技专业** | **💻 开源爱好者**

*Built with ❤️ by a FinTech Student*

</div>
