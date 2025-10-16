# 📊 Stock Data Analysis Platform - 产品白皮书

## 目录
1. [产品概述](#产品概述)
2. [产品架构](#产品架构)
3. [核心功能](#核心功能)
4. [技术指标详解](#技术指标详解)
5. [使用指南](#使用指南)
6. [技术架构](#技术架构)
7. [部署方案](#部署方案)
8. [未来规划](#未来规划)

---

## 产品概述

### 项目简介
**Stock Data Analysis Platform** 是一个基于 Streamlit 开发的开源股票分析平台，专为金融科技学生和散户投资者设计。该平台整合了实时数据、技术分析、AI策略生成和专业报告导出等功能，提供一站式的股票分析解决方案。

### 核心价值
- 📈 **实时数据分析**：接入 Yahoo Finance 全球股票市场数据
- 🤖 **AI 驱动策略**：使用 DeepSeek AI 自动生成交易策略代码
- 📊 **20+ 技术指标**：覆盖趋势、动量、成交量、波动率四大类别
- 🎯 **智能选股筛选**：AI 驱动的多股票批量分析
- 📄 **专业报告导出**：支持 CSV、PNG、PowerPoint 格式

### 目标用户
- 📚 **金融科技学生**：学习量化交易和技术分析
- 💼 **散户投资者**：辅助投资决策和策略验证
- 🔬 **量化研究员**：快速验证交易思路和策略原型

---

## 产品架构

### 整体架构图
```
┌─────────────────────────────────────────────────────────┐
│                   用户界面层 (Streamlit)                   │
│  ┌──────────┐  ┌──────────┐  ┌────────────────────────┐ │
│  │ 单股分析  │  │ 股票对比  │  │   策略回测 (主模块)      │ │
│  └──────────┘  └──────────┘  │  ┌──────────────────┐  │ │
│                              │  │  SMA 传统策略     │  │ │
│                              │  └──────────────────┘  │ │
│                              │  ┌──────────────────┐  │ │
│                              │  │  🤖 AI 策略       │  │ │
│                              │  │  ├─ 单股回测     │  │ │
│                              │  │  └─ 多股筛选     │  │ │
│                              │  └──────────────────┘  │ │
│                              └────────────────────────┘ │
├─────────────────────────────────────────────────────────┤
│                   业务逻辑层 (Python Modules)              │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────┐ │
│  │ 数据获取     │  │ AI 策略生成   │  │ 技术指标计算  │ │
│  │ (yfinance)   │  │ (DeepSeek)    │  │ (Pandas/NumPy)│ │
│  └──────────────┘  └──────────────┘  └───────────────┘ │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────┐ │
│  │ 策略执行     │  │ 图表生成     │  │ 报告导出      │ │
│  │ (Sandbox)    │  │ (Plotly)      │  │ (PPT/CSV/PNG) │ │
│  └──────────────┘  └──────────────┘  └───────────────┘ │
├─────────────────────────────────────────────────────────┤
│                   数据接口层 (External APIs)              │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────┐ │
│  │ Yahoo Finance│  │ DeepSeek AI  │  │ Alpha Vantage │ │
│  │ (全球股票)    │  │ (策略生成)    │  │ (新闻情绪)     │ │
│  └──────────────┘  └──────────────┘  └───────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### 三大分析模式

#### 1. **单股票分析 (Single Stock Analysis)**
- 功能：分析单只股票的价格走势和技术指标
- 支持资产类型：股票、ETF、基金、市场指数
- 核心特性：
  - 蜡烛图/折线图可视化
  - 20+ 技术指标叠加
  - 自定义指标面板保存
  - 新闻情绪分析（需 Alpha Vantage API）

#### 2. **股票对比分析 (Stock Comparison)**
- 功能：同时对比 2-4 只股票的表现
- 对比维度：
  - 价格走势归一化对比
  - 收益率对比
  - 成交量对比
  - 相关性分析

#### 3. **策略回测 (Strategy Backtesting)** ⭐ 核心模块
##### 3.1 SMA 策略（传统策略）
- 经典双均线策略（金叉/死叉）
- 参数：短期窗口、长期窗口
- 性能指标：总收益、年化收益、夏普比率、最大回撤

##### 3.2 🤖 AI 策略（AI 驱动）
**模式 A：单股票回测**
- 自然语言描述策略 → AI 生成 Python 代码
- 支持止损/止盈参数
- 交互式 AI 聊天助手优化策略
- AI 生成策略结果解释

**模式 B：多股票筛选**
- 用 AI 策略筛选股票池（科技、金融、医疗、消费等）
- 智能评分系统：基于买入信号、卖出信号、趋势强度
- Top 5 推荐股票详细分析
- 批量处理 10-100 只股票

---

## 核心功能

### 1. 实时数据分析 📈
**数据源**：Yahoo Finance API（全球覆盖）

**支持的时间周期**：
- 1天（1分钟 K 线）
- 5天、1月、3月、6月
- 1年、2年、5年、10年、最大范围

**支持的资产类型**：
| 类型 | 示例 | 说明 |
|------|------|------|
| 股票 | AAPL, GOOGL, TSLA | 美股、港股、A股等 |
| ETF | SPY, QQQ, VTI | 交易所交易基金 |
| 基金 | VFIAX, FXAIX | 共同基金 |
| 指数 | ^GSPC, ^DJI, ^IXIC | 市场指数 |

**快捷选择**：
- 热门股票：AAPL, MSFT, GOOGL, TSLA, NVDA
- 热门 ETF：SPY, QQQ, VTI, IWM
- 热门基金：VFIAX, FXAIX, SWPPX
- 主要指数：S&P 500, NASDAQ, 道琼斯

### 2. 技术指标系统 📊
**四大类别 20+ 指标**：

#### 📈 趋势类指标 (Trend Indicators)
- **MA (移动平均)**：识别价格趋势方向
- **EMA (指数移动平均)**：对近期价格更敏感
- **MACD (异同移动平均)**：动量和趋势结合
- **DMI/ADX (动向指标)**：衡量趋势强度
- **Parabolic SAR (抛物线)**：跟踪止损点
- **Ichimoku (一目均衡表)**：综合趋势分析

#### ⚡ 动量类指标 (Momentum Indicators)
- **RSI (相对强弱指数)**：超买超卖判断
- **KDJ (随机指标)**：短期买卖时机
- **ROC (变动率)**：价格动量强度
- **CCI (顺势指标)**：偏离度分析
- **MTM (动量指标)**：价格变化速度
- **Williams %R**：超买超卖振荡器

#### 📊 成交量指标 (Volume Indicators)
- **OBV (能量潮)**：资金流向分析
- **MFI (资金流量指数)**：量价结合动量
- **VPT (量价趋势)**：累积量价关系
- **VR (成交量比率)**：多空力量对比

#### 🌊 波动率指标 (Volatility Indicators)
- **Bollinger Bands (布林带)**：价格波动区间
- **ATR (真实波幅)**：波动性测量

#### ✨ 特殊指标 (Special Indicators)
- **Fibonacci Retracement (斐波那契回调)**：支撑阻力位

**指标特性**：
- ✅ 动态面板：最多同时显示 15 个指标
- ✅ 智能互斥：DMI/ADX 自动禁用 MACD（Wilder 平滑冲突）
- ✅ 快捷预设：一键加载常用组合（趋势分析、动量分析、成交量分析）
- ✅ 自定义保存：保存个人指标配置，支持导入/导出

### 3. AI 策略生成 🤖
**核心技术**：DeepSeek AI API

**工作流程**：
```
自然语言描述 → AI 解析 → 生成 Python 代码 → 安全执行 → 回测结果
                                                      ↓
                                          AI 聊天助手优化 ← 用户反馈
```

**AI 策略示例**：
1. **RSI 策略**："RSI 低于 30 买入，高于 70 卖出"
2. **MACD 策略**："MACD 金叉买入，死叉卖出"
3. **布林带策略**："价格触及下轨买入，触及上轨卖出"
4. **动量策略**："收盘价创 20 日新高且成交量放大买入"

**AI 聊天助手功能**：
- 📝 策略代码优化建议
- 🐛 代码错误诊断和修复
- 📊 回测结果深度解释
- 💡 策略改进方向建议

**安全执行沙箱**：
- ✅ 仅允许 Pandas/NumPy 操作
- ✅ 禁止文件、网络、系统调用
- ✅ 代码注入防护
- ⚠️ 教育用途原型，生产环境需加强

### 4. 策略回测引擎 🎯
**SMA 金叉死叉策略**：
- 短期均线上穿长期均线 → 买入信号（金叉）
- 短期均线下穿长期均线 → 卖出信号（死叉）
- 可调参数：短期窗口（默认 20）、长期窗口（默认 50）

**AI 自定义策略**：
- 支持任意技术指标组合
- 支持止损/止盈参数
- 支持多条件复合逻辑

**性能指标**：
| 指标 | 说明 | 计算方法 |
|------|------|----------|
| 总收益率 | 整体盈亏百分比 | (最终资产 - 初始资金) / 初始资金 |
| 年化收益率 | 标准化年度收益 | (1 + 总收益) ^ (365 / 天数) - 1 |
| 夏普比率 | 风险调整后收益 | (年化收益 - 无风险利率) / 收益波动率 |
| 最大回撤 | 最大亏损幅度 | max((峰值 - 谷底) / 峰值) |
| 胜率 | 盈利交易占比 | 盈利次数 / 总交易次数 |

**回测可视化**：
- 📈 资产曲线图：展示资金变化
- 📌 买卖信号：在价格图上标注交易点
- 📊 交易历史：详细的每笔交易记录
- 📉 回撤曲线：风险可视化

### 5. AI 选股筛选 🔍
**功能定位**：AI 策略的多股票应用模式（集成在策略回测模块）

**股票池分类**：
- 🖥️ **科技股**（16只）：AAPL, MSFT, GOOGL, META, NVDA, AMD, INTC, CSCO, ORCL, CRM, ADBE, AVGO, TXN, QCOM, IBM, ASML
- 💰 **金融股**（12只）：JPM, BAC, WFC, C, GS, MS, BLK, SCHW, AXP, USB, PNC, TFC
- 🏥 **医疗股**（10只）：JNJ, UNH, PFE, ABBV, TMO, ABT, MRK, LLY, AMGN, BMY
- 🛒 **消费股**（12只）：AMZN, TSLA, WMT, HD, MCD, NKE, SBUX, TGT, LOW, COST, PG, KO

**评分算法**：
```
股票得分 = (买入信号数量 × 10) + (买入比例 × 0.5) - (卖出信号数量 × 5)
         + (最新信号加权：最新买入 +20分 / 最新卖出 -10分)
```

**筛选结果**：
- 📊 综合得分排名
- 🏆 Top 5 推荐股票
- 📈 每只股票的详细分析（买入/卖出信号数、价格、趋势）
- 📥 CSV 导出筛选结果

**使用场景**：
- 从行业板块中快速筛选符合策略的股票
- 验证策略在不同股票上的表现
- 发现被低估或高增长潜力的股票

### 6. 专业报告导出 📄
**导出格式**：

#### CSV 数据导出
- 历史价格数据（OHLCV）
- 技术指标数值
- 回测交易记录
- 筛选结果列表

#### PNG 图表导出
- 高清图表（1400×900 像素）
- 支持所有可视化图表
- HTML 备用格式（如 PNG 失败）

#### PowerPoint 报告生成
**报告内容**：
1. **封面页**：股票代码、分析日期、报告主题
2. **股票概览**：公司信息、当前价格、市值
3. **技术分析图表**：价格走势 + 技术指标
4. **策略回测结果**：
   - 回测曲线图
   - 性能指标表格
   - 交易历史详情
5. **市场新闻摘要**：近期新闻和情绪分析（需 Alpha Vantage）

**生成特性**：
- 📐 自动排版和图表缩放
- 🎨 专业配色方案
- 📊 数据表格格式化
- 🖼️ 图表嵌入自动优化

---

## 技术指标详解

### 趋势类指标使用指南

#### 1. MA (移动平均线)
**计算方法**：过去 N 天收盘价的算术平均
```python
MA20 = data['Close'].rolling(window=20).mean()
```
**应用场景**：
- 金叉死叉策略（短期 MA 穿越长期 MA）
- 支撑/阻力位判断
- 趋势方向确认

**参数建议**：
- 短期：5日、10日、20日
- 中期：50日、60日
- 长期：120日、200日

#### 2. MACD (异同移动平均线)
**计算公式**：
```
MACD = EMA12 - EMA26
Signal = EMA9(MACD)
Histogram = MACD - Signal
```
**信号解读**：
- MACD 上穿 Signal → 买入信号
- MACD 下穿 Signal → 卖出信号
- Histogram 放大 → 趋势加强

#### 3. DMI/ADX (动向指标)
**核心组成**：
- +DI (上升动向)：多头力量
- -DI (下降动向)：空头力量
- ADX (趋势强度)：>25 表示强趋势

**Wilder 平滑法**：
```python
def wilder_smoothing(series, period):
    alpha = 1.0 / period
    return series.ewm(alpha=alpha, adjust=False).mean()
```

**策略应用**：
- +DI > -DI 且 ADX > 25 → 强多头趋势
- -DI > +DI 且 ADX > 25 → 强空头趋势
- ADX < 20 → 无明显趋势（震荡市）

### 动量类指标使用指南

#### 4. RSI (相对强弱指数)
**计算逻辑**：
```python
涨幅平均 = 过去14天正向变动的平均值
跌幅平均 = 过去14天负向变动的平均值
RS = 涨幅平均 / 跌幅平均
RSI = 100 - (100 / (1 + RS))
```
**经典策略**：
- RSI < 30 → 超卖区（买入信号）
- RSI > 70 → 超买区（卖出信号）
- RSI 背离 → 趋势反转预警

#### 5. KDJ (随机指标)
**参数**：
- K值（快线）：短期动量
- D值（慢线）：K值的移动平均
- J值（超快线）：3K - 2D

**信号规则**：
- K 上穿 D → 买入
- K 下穿 D → 卖出
- J > 100 → 超买
- J < 0 → 超卖

### 成交量指标使用指南

#### 6. OBV (能量潮)
**累积逻辑**：
```
价格上涨 → OBV += 当天成交量
价格下跌 → OBV -= 当天成交量
```
**应用技巧**：
- OBV 上升 + 价格上升 → 确认上涨
- OBV 下降 + 价格上升 → 背离警告
- OBV 领先价格变化 → 预测信号

#### 7. MFI (资金流量指数)
**类比**：成交量版的 RSI
**范围**：0-100
**策略**：
- MFI < 20 → 超卖
- MFI > 80 → 超买

### 波动率指标使用指南

#### 8. Bollinger Bands (布林带)
**组成**：
```
中轨 = 20日SMA
上轨 = 中轨 + 2×标准差
下轨 = 中轨 - 2×标准差
```
**策略**：
- 价格触及下轨 → 超卖买入
- 价格触及上轨 → 超买卖出
- 布林带收窄 → 即将突破（变盘）
- 布林带扩张 → 趋势加速

#### 9. ATR (平均真实波幅)
**用途**：衡量波动性，设置止损位
```
止损距离 = 当前价格 ± (ATR × 倍数)
```

---

## 使用指南

### 快速开始

#### 1. 单股票分析流程
```
步骤1：选择"单股票分析"模式
步骤2：输入股票代码（如 AAPL）
步骤3：选择时间周期（如 1年）
步骤4：配置技术指标
  - 展开"趋势类指标"，勾选 MA、BOLL
  - 展开"动量类指标"，勾选 RSI、MACD
步骤5：点击"获取数据"按钮
步骤6：查看图表和指标分析
步骤7：（可选）导出 PNG/CSV 或生成 PPT 报告
```

#### 2. 策略回测流程（SMA）
```
步骤1：选择"策略回测"模式
步骤2：选择"SMA 策略"
步骤3：输入股票代码
步骤4：设置参数
  - 短期窗口：20（日）
  - 长期窗口：50（日）
  - 初始资金：10000（美元）
  - 手续费率：0.1%
步骤5：点击"运行回测"
步骤6：查看回测结果
  - 总收益率、年化收益率
  - 夏普比率、最大回撤
  - 资产曲线图
  - 交易历史明细
```

#### 3. AI 策略回测流程（单股票）
```
步骤1：选择"策略回测" → "🤖 AI 策略"
步骤2：选择"单股票回测"模式
步骤3：配置参数
  - 资产类型：股票
  - 股票代码：AAPL
  - 时间周期：1年
  - 初始资金：10000
步骤4：描述策略（自然语言）
  示例："当 RSI 低于 30 时买入，高于 70 时卖出"
步骤5：（可选）使用快捷示例
  - 点击"RSI 策略"快捷按钮自动填充
步骤6：点击"生成并运行策略"
步骤7：等待 AI 生成代码（5-10秒）
步骤8：查看生成的 Python 代码
步骤9：查看回测结果和 AI 解释
步骤10：（可选）使用 AI 聊天助手优化
  - 输入："如何提高夏普比率？"
  - AI 提供优化建议和代码
```

#### 4. AI 多股票筛选流程
```
步骤1：选择"策略回测" → "🤖 AI 策略"
步骤2：选择"多股票筛选"模式
步骤3：选择股票池
  - 预设类别：科技股、金融股、医疗股、消费股
  - 或自定义股票列表（逗号分隔）
步骤4：配置参数
  - 时间周期：6个月
  - 初始资金：10000
步骤5：描述筛选策略
  示例："RSI > 60 且价格在 20 日均线上方时买入"
步骤6：点击"筛选股票"
步骤7：等待批量回测（30-60秒）
步骤8：查看筛选结果
  - 股票排名（按得分）
  - Top 5 推荐详情
  - 买入/卖出信号统计
步骤9：导出 CSV 结果
```

### 高级技巧

#### 技巧 1：自定义指标组合保存
```
场景：你经常使用 MA + RSI + MACD + BOLL 组合
操作：
1. 勾选这些指标
2. 点击"保存当前配置"
3. 输入名称"我的趋势策略"
4. 下次使用时，从下拉菜单选择即可一键加载
```

#### 技巧 2：指标快捷预设
```
趋势分析预设：
  ✅ MA (移动平均)
  ✅ BOLL (布林带)
  ✅ MACD
  ✅ ADX (趋势强度)

动量分析预设：
  ✅ RSI
  ✅ KDJ
  ✅ ROC
  ✅ Williams %R

成交量分析预设：
  ✅ OBV
  ✅ MFI
  ✅ Volume (成交量)
```

#### 技巧 3：策略优化流程
```
第一次回测：
  策略："RSI < 30 买入，RSI > 70 卖出"
  结果：收益率 15%，但交易次数少

AI 助手优化对话：
  你："如何增加交易次数？"
  AI："可以放宽 RSI 阈值为 35/65，或结合 MACD 信号"
  
修改后策略：
  "RSI < 35 且 MACD > Signal 时买入，RSI > 65 时卖出"
  结果：收益率 22%，交易次数增加 2 倍
```

#### 技巧 4：多时间周期验证
```
验证策略稳健性：
1. 先在 1 年数据上回测
2. 再在 2 年数据上验证
3. 最后在 5 年数据上确认
4. 如果 3 个周期都盈利 → 策略较稳健
```

---

## 技术架构

### 技术栈
| 层级 | 技术 | 版本 | 用途 |
|------|------|------|------|
| 前端框架 | Streamlit | 1.50+ | Web UI 和交互 |
| 数据处理 | Pandas | Latest | 数据操作和分析 |
| 数值计算 | NumPy | Latest | 高性能计算 |
| 数据可视化 | Plotly | Latest | 交互式图表 |
| 图表导出 | Kaleido | Latest | 静态图片生成 |
| 数据源 | yfinance | Latest | Yahoo Finance 接口 |
| AI 引擎 | DeepSeek API | v1 | 策略代码生成 |
| 新闻分析 | Alpha Vantage | Optional | 情绪分析 |
| 报告生成 | python-pptx | Latest | PowerPoint 导出 |

### 项目结构
```
stock-data-analysis/
├── app.py                              # 主应用入口
├── utils/                              # 工具模块目录
│   ├── stock_data.py                   # 股票数据获取
│   ├── multi_asset_fetcher.py          # 多资产数据获取
│   ├── chart_utils.py                  # 基础图表工具
│   ├── chart_utils_enhanced.py         # 增强图表功能
│   ├── strategy_backtesting.py         # SMA 策略回测
│   ├── ai_strategy_generator.py        # AI 策略生成器
│   ├── ai_chat_assistant.py            # AI 聊天助手
│   ├── strategy_executor.py            # 策略执行沙箱
│   ├── stock_screener.py               # 多股票筛选引擎
│   ├── custom_indicators.py            # 自定义指标管理
│   ├── news_sentiment.py               # 新闻情绪分析
│   └── ppt_generator.py                # PPT 报告生成
├── .streamlit/
│   └── config.toml                     # Streamlit 配置
├── pyproject.toml                      # 项目依赖（uv 管理）
├── Dockerfile                          # Docker 镜像
├── docker-compose.yml                  # Docker 编排
├── .env.example                        # 环境变量模板
├── README.md                           # 项目说明（中文）
├── README_EN.md                        # 项目说明（英文）
└── PRODUCT_WHITEPAPER.md               # 本文档
```

### 核心模块详解

#### 1. `app.py` - 主应用程序
**职责**：
- Streamlit UI 布局和路由
- 用户输入处理和状态管理
- 模块协调和数据流控制

**核心逻辑**：
```python
# 分析模式选择
analysis_mode = st.radio(
    "Analysis Mode",
    ["Single Stock", "Stock Comparison", "Strategy Backtesting"]
)

if analysis_mode == "Strategy Backtesting":
    strategy_type = st.radio(
        "Strategy Type",
        ["SMA Strategy", "🤖 AI Strategy"]
    )
    
    if strategy_type == "🤖 AI Strategy":
        ai_mode = st.radio(
            "Application Mode",
            ["Single Stock Backtesting", "Multi-Stock Screening"]
        )
```

#### 2. `utils/ai_strategy_generator.py` - AI 策略生成
**核心类**：`AIStrategyGenerator`

**关键方法**：
```python
def generate_strategy(self, description: str, period: str) -> Tuple[str, str, str]:
    """
    将自然语言描述转换为策略代码
    
    参数:
        description: 策略描述（如 "RSI < 30 买入"）
        period: 数据周期
    
    返回:
        (strategy_code, strategy_name, error_message)
    """
```

**系统提示词特点**：
- 强制函数签名：`def strategy(data: pd.DataFrame) -> pd.Series`
- 仅允许 Pandas/NumPy 操作
- 禁止文件、网络、import
- 必须处理 NaN 边界情况
- 返回信号：1=买入，-1=卖出，0=持有

**API 调用**：
```python
response = requests.post(
    self.api_url,
    headers={"Authorization": f"Bearer {self.api_key}"},
    json={
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.7
    }
)
```

#### 3. `utils/strategy_executor.py` - 策略执行沙箱
**核心函数**：`execute_strategy_safe()`

**安全机制**：
```python
# 白名单检查
allowed_imports = {'pd', 'np', 'pandas', 'numpy'}
forbidden_patterns = [
    r'\bimport\b', r'\bexec\b', r'\beval\b',
    r'\bopen\b', r'\b__import__\b', r'\bcompile\b'
]

# 受限执行环境
safe_globals = {
    'pd': pd,
    'np': np,
    '__builtins__': {}  # 禁用内置函数
}
```

**回测逻辑**：
```python
def backtest_strategy(data, signals, initial_capital=10000, 
                     commission=0.001, stop_loss=None, take_profit=None):
    """
    执行策略回测
    
    参数:
        data: OHLCV 数据
        signals: 交易信号序列
        initial_capital: 初始资金
        commission: 手续费率
        stop_loss: 止损比例（可选）
        take_profit: 止盈比例（可选）
    
    返回:
        包含交易记录、资产曲线、性能指标的字典
    """
```

#### 4. `utils/stock_screener.py` - 多股票筛选引擎
**核心函数**：`screen_stocks_with_strategy()`

**批量处理流程**：
```python
1. 遍历股票池
2. 逐个获取历史数据
3. 执行 AI 策略代码
4. 统计买入/卖出信号
5. 计算综合得分
6. 排序并返回 Top N
```

**评分算法实现**：
```python
def calculate_score(signals, current_price):
    buy_signals = (signals == 1).sum()
    sell_signals = (signals == -1).sum()
    buy_ratio = (buy_signals / len(signals)) * 100
    
    # 基础分数
    score = (buy_signals * 10) + (buy_ratio * 0.5) - (sell_signals * 5)
    
    # 最新信号加权
    if signals.iloc[-1] == 1:
        score += 20  # 最新买入信号加分
    elif signals.iloc[-1] == -1:
        score -= 10  # 最新卖出信号减分
    
    return max(0, min(100, score))  # 限制在 0-100
```

#### 5. `utils/chart_utils.py` & `chart_utils_enhanced.py` - 图表系统
**技术指标计算**：
```python
def calculate_technical_indicators(data):
    indicators = {}
    
    # 趋势指标
    indicators['SMA_20'] = data['Close'].rolling(20).mean()
    indicators['EMA_12'] = data['Close'].ewm(span=12).mean()
    
    # 动量指标
    delta = data['Close'].diff()
    gain = delta.where(delta > 0, 0).rolling(14).mean()
    loss = -delta.where(delta < 0, 0).rolling(14).mean()
    indicators['RSI'] = 100 - (100 / (1 + gain / loss))
    
    # 成交量指标
    indicators['OBV'] = (data['Volume'] * 
                        np.where(data['Close'] > data['Close'].shift(1), 1, -1)).cumsum()
    
    return indicators
```

**动态图表面板**：
```python
def create_dynamic_technical_chart(data, symbol, indicators, indicators_config):
    # 根据用户选择的指标动态创建子图
    panels = ['price']  # 价格面板始终存在
    
    if indicators_config.get('macd'):
        panels.append('macd')
    if indicators_config.get('rsi'):
        panels.append('rsi')
    # ... 更多指标
    
    # 创建多面板布局
    fig = make_subplots(
        rows=len(panels), cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=panel_titles
    )
    
    # 逐面板添加数据
    for i, panel in enumerate(panels):
        add_panel_data(fig, panel, data, indicators, row=i+1)
    
    return fig
```

### API 集成

#### DeepSeek AI API
**端点**：`https://api.deepseek.com/v1/chat/completions`

**请求格式**：
```json
{
  "model": "deepseek-chat",
  "messages": [
    {"role": "system", "content": "系统提示词..."},
    {"role": "user", "content": "用户策略描述..."}
  ],
  "temperature": 0.7,
  "max_tokens": 2000
}
```

**响应处理**：
```python
response_data = response.json()
content = response_data['choices'][0]['message']['content']

# 提取代码块
code_match = re.search(r'```python\n(.*?)\n```', content, re.DOTALL)
strategy_code = code_match.group(1) if code_match else None
```

#### Yahoo Finance API (yfinance)
**数据获取**：
```python
import yfinance as yf

# 获取历史数据
ticker = yf.Ticker("AAPL")
data = ticker.history(period="1y")  # 1年数据

# 获取公司信息
info = ticker.info
company_name = info.get('longName')
market_cap = info.get('marketCap')
```

**支持的周期**：
- 1d, 5d, 1mo, 3mo, 6mo
- 1y, 2y, 5y, 10y
- ytd (年初至今), max (最大范围)

#### Alpha Vantage API (可选)
**新闻情绪分析**：
```python
url = f"https://www.alphavantage.co/query"
params = {
    "function": "NEWS_SENTIMENT",
    "tickers": symbol,
    "apikey": API_KEY
}

response = requests.get(url, params=params)
news_data = response.json()
```

### 数据流架构

```
用户输入 (Streamlit UI)
    ↓
控制层 (app.py)
    ↓
┌───────────────────────────────────────┐
│         业务逻辑层 (utils/)             │
├───────────────────────────────────────┤
│ 数据获取 → 策略生成 → 策略执行 → 可视化 │
│    ↓           ↓          ↓         ↓  │
│ yfinance   DeepSeek   Sandbox    Plotly│
└───────────────────────────────────────┘
    ↓
结果展示 (Streamlit Components)
    ↓
导出输出 (CSV/PNG/PPTX)
```

**单股票分析数据流**：
```
1. 用户输入股票代码 (AAPL)
2. StockDataFetcher.get_historical_data(period="1y")
3. calculate_technical_indicators(data)
4. create_stock_chart(data, indicators)
5. st.plotly_chart(fig) → 展示给用户
```

**AI 策略回测数据流**：
```
1. 用户输入策略描述 ("RSI < 30 买入")
2. AIStrategyGenerator.generate_strategy(description)
   → DeepSeek API 调用
   → 返回 Python 代码
3. execute_strategy_safe(code, data)
   → 安全沙箱执行
   → 返回交易信号
4. backtest_strategy(data, signals)
   → 模拟交易
   → 计算性能指标
5. create_backtest_chart(result) → 可视化
6. AI 助手生成结果解释
```

**多股票筛选数据流**：
```
1. 用户选择股票池 (科技股 16 只)
2. 用户输入筛选策略
3. AIStrategyGenerator.generate_strategy()
4. for symbol in stock_pool:
     - 获取数据
     - 执行策略
     - 统计信号
     - 计算得分
5. 排序并返回 Top N
6. 展示详细分析 + CSV 导出
```

### 性能优化

**数据缓存**：
```python
@st.cache_data(ttl=3600)  # 缓存 1 小时
def fetch_stock_data(symbol, period):
    return StockDataFetcher(symbol).get_historical_data(period)
```

**批量请求优化**：
```python
# 多股票筛选时的速率限制
for i, symbol in enumerate(symbols):
    if i > 0:
        time.sleep(1.5)  # 避免 API 限流
    data = fetch_data(symbol)
```

**指标计算并行化**：
```python
# 技术指标并行计算（可使用 multiprocessing）
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=4) as executor:
    futures = [executor.submit(calculate_indicator, data, ind) 
               for ind in indicators]
    results = [f.result() for f in futures]
```

---

## 部署方案

### 本地开发环境

#### 1. 环境准备
```bash
# 克隆项目
git clone https://github.com/Suzuki666888/stock-data-analysis.git
cd stock-data-analysis

# 创建虚拟环境（推荐使用 uv）
curl -LsSf https://astral.sh/uv/install.sh | sh
uv venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# 安装依赖
uv pip install streamlit yfinance plotly pandas numpy kaleido python-pptx
```

#### 2. 配置 API 密钥
```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件
# DEEPSEEK_API_KEY=your_deepseek_key_here
# ALPHA_VANTAGE_API_KEY=your_alphavantage_key_here (可选)
```

**获取 API 密钥**：
- DeepSeek：访问 https://platform.deepseek.com/api_keys
- Alpha Vantage：访问 https://www.alphavantage.co/support/#api-key

#### 3. 启动应用
```bash
streamlit run app.py --server.port 5000
```

访问：http://localhost:5000

### Docker 部署

#### 1. 使用 Docker Compose（推荐）
```yaml
# docker-compose.yml
version: '3.8'

services:
  stock-analysis:
    build: .
    ports:
      - "5000:5000"
    environment:
      - DEEPSEEK_API_KEY=${DEEPSEEK_API_KEY}
      - ALPHA_VANTAGE_API_KEY=${ALPHA_VANTAGE_API_KEY}
    volumes:
      - ./data:/app/data
    restart: unless-stopped
```

**启动命令**：
```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

#### 2. 直接使用 Docker
```bash
# 构建镜像
docker build -t stock-analysis .

# 运行容器
docker run -d \
  -p 5000:5000 \
  -e DEEPSEEK_API_KEY=your_key \
  --name stock-analysis-app \
  stock-analysis
```

### Replit 部署

**优势**：
- 零配置，自动环境管理
- 内置秘钥管理（Secrets）
- 一键发布（Publish）

**部署步骤**：
1. Fork 项目到 Replit
2. 在 Secrets 中添加 `DEEPSEEK_API_KEY`
3. 运行 `streamlit run app.py --server.port 5000`
4. 点击 "Publish" 获得公开访问链接

**Replit 配置文件**：
```toml
# .streamlit/config.toml
[server]
headless = true
address = "0.0.0.0"
port = 5000
```

### 云平台部署

#### Streamlit Cloud（免费）
1. 连接 GitHub 仓库
2. 选择 `app.py` 作为主文件
3. 在 Settings → Secrets 中添加 API 密钥
4. 自动部署，获得 `.streamlit.app` 域名

#### Heroku
```bash
# 创建 Procfile
echo "web: streamlit run app.py --server.port=$PORT" > Procfile

# 部署
heroku create stock-analysis-app
heroku config:set DEEPSEEK_API_KEY=your_key
git push heroku main
```

#### AWS/GCP/Azure
- 使用 Docker 容器部署
- 配置负载均衡器
- 设置环境变量和秘钥管理服务

### 性能和扩展性

**推荐配置**：
- CPU: 2 核心以上
- 内存: 2GB 以上
- 存储: 1GB（用于缓存和日志）

**并发处理**：
- 单实例：10-20 并发用户
- 多实例：使用 Nginx/Traefik 负载均衡

**监控和日志**：
```python
# 添加日志记录
import logging

logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 记录关键操作
logging.info(f"User fetched data for {symbol}")
logging.error(f"API call failed: {error}")
```

---

## 未来规划

### 短期计划（1-3个月）

#### 功能增强
- [ ] **实时数据推送**：WebSocket 实时价格更新
- [ ] **更多 AI 模型**：支持 GPT-4、Claude 等多模型选择
- [ ] **策略回测优化**：
  - [ ] 滑点模拟
  - [ ] 多头空头双向交易
  - [ ] 期权策略支持
- [ ] **社区策略库**：用户分享和下载策略代码

#### 技术优化
- [ ] **性能提升**：
  - [ ] Redis 缓存数据
  - [ ] 异步数据获取
  - [ ] 指标计算并行化
- [ ] **用户体验**：
  - [ ] 深色模式支持
  - [ ] 自定义主题配色
  - [ ] 移动端适配

### 中期计划（3-6个月）

#### 高级功能
- [ ] **组合管理**：
  - [ ] 多股票组合构建
  - [ ] 风险分散分析
  - [ ] 组合再平衡建议
- [ ] **机器学习预测**：
  - [ ] LSTM 价格预测
  - [ ] 随机森林特征分析
  - [ ] 强化学习策略优化
- [ ] **量化研究工具**：
  - [ ] 因子分析模块
  - [ ] 事件驱动策略
  - [ ] 高频交易模拟

#### 数据扩展
- [ ] **更多数据源**：
  - [ ] 期货数据（CME, CBOE）
  - [ ] 加密货币（Binance, Coinbase）
  - [ ] 宏观经济指标（FRED）
- [ ] **另类数据**：
  - [ ] 社交媒体情绪（Twitter, Reddit）
  - [ ] 卫星图像分析（停车场客流）
  - [ ] 供应链数据（航运、物流）

### 长期愿景（6-12个月）

#### 平台化
- [ ] **多用户系统**：
  - [ ] 用户注册/登录
  - [ ] 个人策略库
  - [ ] 历史分析记录
- [ ] **协作功能**：
  - [ ] 团队工作空间
  - [ ] 策略评论和评分
  - [ ] 实时协作编辑

#### 商业化探索
- [ ] **增值服务**：
  - [ ] 高级数据订阅
  - [ ] 实盘交易接口
  - [ ] 专业咨询服务
- [ ] **API 开放平台**：
  - [ ] RESTful API 接口
  - [ ] Webhook 通知
  - [ ] 第三方集成

#### 教育生态
- [ ] **课程体系**：
  - [ ] 技术分析基础
  - [ ] 量化策略开发
  - [ ] Python 金融编程
- [ ] **认证系统**：
  - [ ] 策略开发者认证
  - [ ] 量化分析师认证

---

## 常见问题（FAQ）

### Q1: 如何获取 DeepSeek API 密钥？
**A**: 访问 https://platform.deepseek.com/ → 注册账号 → API Keys → 创建新密钥

### Q2: 数据是实时的吗？
**A**: 数据来自 Yahoo Finance，有约 15 分钟延迟。实时数据需要付费数据源。

### Q3: AI 生成的策略安全吗？
**A**: 
- ✅ 代码在沙箱环境执行，禁止文件/网络操作
- ⚠️ 教育原型，生产环境需人工审核
- 💡 建议：先在小资金上测试，验证后再放大

### Q4: 如何提高策略收益率？
**A**: 
1. 多周期验证（1年、2年、5年）
2. 结合多个指标（如 RSI + MACD + 成交量）
3. 设置合理止损/止盈
4. 使用 AI 助手优化参数

### Q5: 支持哪些股票市场？
**A**: 
- 美股：AAPL, GOOGL（主要）
- 港股：0700.HK（腾讯）
- A股：000001.SS（上证指数）
- 加密货币：BTC-USD（比特币）

### Q6: 如何导出完整报告？
**A**: 
1. 完成数据分析和回测
2. 点击侧边栏"生成 PowerPoint 报告"
3. 等待 5-10 秒生成
4. 自动下载 `.pptx` 文件

### Q7: 指标太多，如何选择？
**A**: 
- **趋势分析**：MA + BOLL + ADX
- **短线交易**：RSI + KDJ + MACD
- **成交量分析**：OBV + MFI + Volume
- **波动率交易**：ATR + Bollinger Bands

### Q8: AI 策略生成失败怎么办？
**A**: 
1. 检查 API 密钥是否正确
2. 简化策略描述（避免复杂逻辑）
3. 使用快捷示例作为模板
4. 查看错误提示，调整描述

### Q9: 如何贡献代码？
**A**: 
1. Fork GitHub 仓库
2. 创建功能分支（`git checkout -b feature/amazing-feature`）
3. 提交代码（`git commit -m 'Add amazing feature'`）
4. 推送分支（`git push origin feature/amazing-feature`）
5. 创建 Pull Request

### Q10: 项目开源协议？
**A**: MIT License - 可自由使用、修改、商业化，保留版权声明即可

---

## 联系方式

### 项目信息
- **GitHub**: https://github.com/Suzuki666888/stock-data-analysis
- **作者**: Suzuki (SimonQiu123@outlook.com)
- **版本**: v2.0 (2025-10-16)
- **开源协议**: MIT License

### 获取支持
- 📧 **邮件**: SimonQiu123@outlook.com
- 💬 **Issues**: GitHub Issues 提交 Bug 或功能请求
- 📚 **文档**: 查看 README.md 和代码注释
- 🌟 **Star**: 如果项目对你有帮助，请在 GitHub 上 Star 支持！

### 社区贡献
欢迎提交：
- 🐛 Bug 修复
- ✨ 新功能开发
- 📝 文档完善
- 🌍 多语言翻译
- 🎨 UI/UX 改进

---

## 致谢

感谢以下开源项目和服务：
- **Streamlit** - 优雅的 Python Web 框架
- **Plotly** - 强大的交互式图表库
- **yfinance** - 便捷的 Yahoo Finance 接口
- **DeepSeek AI** - 高性能 AI 模型
- **Pandas & NumPy** - Python 数据科学基石

特别感谢所有贡献者和用户的支持！

---

**最后更新时间**: 2025-10-16  
**文档版本**: v2.0

© 2025 Stock Data Analysis Platform. All rights reserved.
