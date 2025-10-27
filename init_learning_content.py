"""
Initialize learning content - courses and lessons.
Run this script to populate the database with educational content.
"""
from utils.database import Database

def init_learning_content():
    """Initialize courses and lessons"""
    db = Database()
    
    print("🔧 Initializing learning content...")
    
    # Create "Quantitative Trading Fundamentals" course
    course_query = """
    INSERT INTO learning_courses 
    (title, title_zh, description, description_zh, difficulty, total_lessons, estimated_hours, category, display_order)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT DO NOTHING
    RETURNING id
    """
    
    course_data = (
        "Quantitative Trading Fundamentals",
        "量化交易基础",
        "Master the fundamentals of quantitative trading, from basic concepts to advanced strategies.",
        "掌握量化交易的基础知识，从基本概念到高级策略。",
        "beginner",
        10,
        15.0,
        "fundamentals",
        1
    )
    
    result = db.execute_query(course_query, course_data, fetch_one=True)
    
    if result:
        course_id = result['id']
        print(f"✅ Course created: ID {course_id}")
        
        # Create lessons
        lessons = [
            {
                'lesson_number': 1,
                'title': 'Introduction to Quantitative Trading',
                'title_zh': '量化交易简介',
                'content': '''# Introduction to Quantitative Trading

## What is Quantitative Trading?

Quantitative trading uses mathematical models and algorithms to identify trading opportunities. It removes emotional decision-making and relies on data-driven strategies.

## Key Concepts:
- **Algorithmic Trading**: Using computer programs to execute trades
- **Backtesting**: Testing strategies on historical data
- **Risk Management**: Protecting capital through systematic rules
- **Technical Analysis**: Using price and volume data to predict movements

## Why Learn Quantitative Trading?
1. Systematic approach to markets
2. Removes emotional bias
3. Scalable strategies
4. Data-driven decisions

## Next Steps
In the following lessons, you'll learn about technical indicators, strategy development, and risk management.
''',
                'content_zh': '''# 量化交易简介

## 什么是量化交易？

量化交易使用数学模型和算法来识别交易机会。它消除了情绪化决策，依赖于数据驱动的策略。

## 关键概念：
- **算法交易**：使用计算机程序执行交易
- **回测**：在历史数据上测试策略
- **风险管理**：通过系统规则保护资本
- **技术分析**：使用价格和成交量数据预测走势

## 为什么学习量化交易？
1. 系统化的市场方法
2. 消除情绪偏见
3. 可扩展的策略
4. 数据驱动的决策

## 下一步
在接下来的课程中，您将学习技术指标、策略开发和风险管理。
''',
                'difficulty': 'beginner',
                'estimated_minutes': 30,
                'is_locked': False
            },
            {
                'lesson_number': 2,
                'title': 'Understanding Technical Indicators',
                'title_zh': '理解技术指标',
                'content': '''# Understanding Technical Indicators

## What are Technical Indicators?

Technical indicators are mathematical calculations based on price, volume, or open interest. They help identify trends, momentum, and potential reversals.

## Common Indicator Categories:

### 1. Trend Indicators
- **Moving Averages (MA)**: Smoothed price averages
- **MACD**: Momentum and trend indicator
- **ADX**: Trend strength indicator

### 2. Momentum Indicators
- **RSI**: Measures overbought/oversold conditions
- **Stochastic**: Compares closing price to price range
- **ROC**: Rate of change

### 3. Volatility Indicators
- **Bollinger Bands**: Price envelope based on standard deviation
- **ATR**: Average True Range

### 4. Volume Indicators
- **OBV**: On-Balance Volume
- **MFI**: Money Flow Index

## Practical Example: Moving Average

A simple moving average (SMA) smooths price data:
- **Golden Cross**: Short MA crosses above long MA (bullish)
- **Death Cross**: Short MA crosses below long MA (bearish)

## Key Takeaways
1. No indicator is perfect
2. Use multiple indicators for confirmation
3. Understand what each indicator measures
4. Backtest before using in live trading
''',
                'content_zh': '''# 理解技术指标

## 什么是技术指标？

技术指标是基于价格、成交量或持仓量的数学计算。它们帮助识别趋势、动量和潜在反转。

## 常见指标类别：

### 1. 趋势指标
- **移动平均线 (MA)**：平滑的价格平均值
- **MACD**：动量和趋势指标
- **ADX**：趋势强度指标

### 2. 动量指标
- **RSI**：衡量超买/超卖状况
- **随机指标**：比较收盘价与价格区间
- **ROC**：变化率

### 3. 波动性指标
- **布林带**：基于标准差的价格包络线
- **ATR**：平均真实范围

### 4. 成交量指标
- **OBV**：能量潮
- **MFI**：资金流量指数

## 实践例子：移动平均线

简单移动平均线（SMA）平滑价格数据：
- **金叉**：短期MA上穿长期MA（看涨）
- **死叉**：短期MA下穿长期MA（看跌）

## 关键要点
1. 没有完美的指标
2. 使用多个指标进行确认
3. 理解每个指标的含义
4. 在实盘交易前进行回测
''',
                'difficulty': 'beginner',
                'estimated_minutes': 45
            },
            {
                'lesson_number': 3,
                'title': 'Building Your First Strategy',
                'title_zh': '构建你的第一个策略',
                'content': '''# Building Your First Strategy

## Strategy Development Process

### 1. Define Your Hypothesis
Example: "Stocks that cross above their 50-day MA tend to continue upward"

### 2. Choose Your Indicators
For a simple moving average strategy:
- Short-term MA (20 days)
- Long-term MA (50 days)

### 3. Set Entry and Exit Rules

**Entry Rules:**
- BUY when short MA crosses above long MA
- Price is above both MAs

**Exit Rules:**
- SELL when short MA crosses below long MA
- Stop loss at -5%
- Take profit at +10%

### 4. Backtest the Strategy
Test on historical data to evaluate:
- Win rate
- Average profit/loss
- Maximum drawdown
- Sharpe ratio

### 5. Optimize Parameters
Test different MA periods to find optimal values

### 6. Forward Test
Paper trade with real-time data before using real money

## Example Strategy Code

```python
def sma_crossover_strategy(data, short_period=20, long_period=50):
    # Calculate moving averages
    data['SMA_short'] = data['Close'].rolling(short_period).mean()
    data['SMA_long'] = data['Close'].rolling(long_period).mean()
    
    # Generate signals
    data['Signal'] = 0
    data.loc[data['SMA_short'] > data['SMA_long'], 'Signal'] = 1  # Buy
    data.loc[data['SMA_short'] < data['SMA_long'], 'Signal'] = -1  # Sell
    
    return data
```

## Best Practices
1. Keep strategies simple
2. Always use stop losses
3. Test thoroughly before live trading
4. Monitor performance regularly
5. Adjust as market conditions change
''',
                'content_zh': '''# 构建你的第一个策略

## 策略开发流程

### 1. 定义你的假设
例如："突破50日均线的股票往往会继续上涨"

### 2. 选择你的指标
对于简单的移动平均策略：
- 短期MA（20天）
- 长期MA（50天）

### 3. 设置进出场规则

**入场规则：**
- 当短期MA上穿长期MA时买入
- 价格在两条MA之上

**出场规则：**
- 当短期MA下穿长期MA时卖出
- 止损-5%
- 止盈+10%

### 4. 回测策略
在历史数据上测试以评估：
- 胜率
- 平均盈亏
- 最大回撤
- 夏普比率

### 5. 优化参数
测试不同的MA周期以找到最优值

### 6. 前向测试
在使用真钱之前，用实时数据进行模拟交易

## 示例策略代码

```python
def sma_crossover_strategy(data, short_period=20, long_period=50):
    # 计算移动平均线
    data['SMA_short'] = data['Close'].rolling(short_period).mean()
    data['SMA_long'] = data['Close'].rolling(long_period).mean()
    
    # 生成信号
    data['Signal'] = 0
    data.loc[data['SMA_short'] > data['SMA_long'], 'Signal'] = 1  # 买入
    data.loc[data['SMA_short'] < data['SMA_long'], 'Signal'] = -1  # 卖出
    
    return data
```

## 最佳实践
1. 保持策略简单
2. 始终使用止损
3. 在实盘交易前彻底测试
4. 定期监控表现
5. 根据市场条件调整
''',
                'difficulty': 'intermediate',
                'estimated_minutes': 60
            }
        ]
        
        lesson_query = """
        INSERT INTO learning_lessons 
        (course_id, lesson_number, title, title_zh, content, content_zh, difficulty, estimated_minutes, is_locked, display_order)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (course_id, lesson_number) DO NOTHING
        """
        
        for lesson in lessons:
            is_locked = lesson['lesson_number'] > 1  # Lock all except first lesson
            
            db.execute_query(
                lesson_query,
                (
                    course_id,
                    lesson['lesson_number'],
                    lesson['title'],
                    lesson['title_zh'],
                    lesson['content'],
                    lesson['content_zh'],
                    lesson['difficulty'],
                    lesson['estimated_minutes'],
                    is_locked,
                    lesson['lesson_number']
                )
            )
        
        print(f"✅ Created {len(lessons)} lessons")
        
        # Update course total_lessons
        db.execute_query(
            "UPDATE learning_courses SET total_lessons = %s WHERE id = %s",
            (len(lessons), course_id)
        )
    else:
        print("ℹ️  Course already exists")
    
    print("\n✅ Learning content initialization complete!")
    print("\n📚 Available content:")
    print("  - Quantitative Trading Fundamentals (3 lessons)")
    print("\nNote: More lessons will be added as course content is developed.")


if __name__ == "__main__":
    init_learning_content()
