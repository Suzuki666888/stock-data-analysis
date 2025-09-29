"""
策略回测工具模块
实现SMA金叉死叉策略回测，包括收益曲线和风险指标计算
"""
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime

def calculate_sma_signals(data, short_window=20, long_window=50):
    """
    计算SMA金叉死叉信号
    
    参数:
    data: DataFrame with OHLC data
    short_window: 短期移动平均线周期
    long_window: 长期移动平均线周期
    
    返回:
    DataFrame with signals
    """
    df = data.copy()
    
    # 计算移动平均线
    df[f'SMA_{short_window}'] = df['Close'].rolling(window=short_window).mean()
    df[f'SMA_{long_window}'] = df['Close'].rolling(window=long_window).mean()
    
    # 生成交易信号
    # 1 = 买入信号 (金叉), -1 = 卖出信号 (死叉), 0 = 持有
    df['Signal'] = 0
    df['Signal'][short_window:] = np.where(
        df[f'SMA_{short_window}'][short_window:] > df[f'SMA_{long_window}'][short_window:], 1, 0
    )
    
    # 计算信号变化点
    df['Position'] = df['Signal'].diff()
    
    return df

def backtest_sma_strategy(data, short_window=20, long_window=50, initial_capital=10000, commission=0.001):
    """
    SMA策略回测
    
    参数:
    data: 股票数据
    short_window: 短期MA
    long_window: 长期MA
    initial_capital: 初始资金
    commission: 手续费率
    
    返回:
    回测结果字典
    """
    df = calculate_sma_signals(data, short_window, long_window)
    
    # 初始化回测变量
    capital = initial_capital
    shares = 0
    cash = initial_capital
    portfolio_value = []
    trades = []
    positions = []
    
    for i, row in df.iterrows():
        current_price = row['Close']
        current_value = cash + shares * current_price
        portfolio_value.append(current_value)
        
        # 买入信号
        if row['Position'] == 1 and cash > current_price * (1 + commission):
            shares_to_buy = int(cash / (current_price * (1 + commission)))
            if shares_to_buy > 0:
                cost = shares_to_buy * current_price * (1 + commission)
                cash -= cost
                shares += shares_to_buy
                trades.append({
                    'Date': row['Date'],
                    'Type': 'Buy',
                    'Price': current_price,
                    'Shares': shares_to_buy,
                    'Value': cost
                })
        
        # 卖出信号
        elif row['Position'] == -1 and shares > 0:
            proceeds = shares * current_price * (1 - commission)
            cash += proceeds
            trades.append({
                'Date': row['Date'],
                'Type': 'Sell',
                'Price': current_price,
                'Shares': shares,
                'Value': proceeds
            })
            shares = 0
        
        positions.append({
            'Date': row['Date'],
            'Cash': cash,
            'Shares': shares,
            'Portfolio_Value': current_value,
            'Price': current_price
        })
    
    # 计算收益指标
    df['Portfolio_Value'] = portfolio_value
    
    # 计算日收益率
    df['Daily_Return'] = df['Portfolio_Value'].pct_change()
    df['Cumulative_Return'] = (df['Portfolio_Value'] / initial_capital - 1) * 100
    
    # 买入持有策略收益
    df['Buy_Hold_Value'] = initial_capital * (df['Close'] / df['Close'].iloc[0])
    df['Buy_Hold_Return'] = (df['Buy_Hold_Value'] / initial_capital - 1) * 100
    
    return {
        'data': df,
        'trades': trades,
        'positions': positions,
        'final_value': portfolio_value[-1],
        'total_return': (portfolio_value[-1] / initial_capital - 1) * 100,
        'initial_capital': initial_capital
    }

def calculate_performance_metrics(backtest_results):
    """
    计算策略表现指标
    """
    df = backtest_results['data']
    daily_returns = df['Daily_Return'].dropna()
    
    # 基础指标
    total_return = backtest_results['total_return']
    final_value = backtest_results['final_value']
    initial_capital = backtest_results['initial_capital']
    
    # 买入持有收益
    buy_hold_return = df['Buy_Hold_Return'].iloc[-1]
    
    # 年化收益率 (假设252个交易日)
    trading_days = len(df)
    years = trading_days / 252
    annual_return = (final_value / initial_capital) ** (1/years) - 1 if years > 0 else 0
    
    # 波动率
    volatility = daily_returns.std() * np.sqrt(252)
    
    # 夏普比率 (假设无风险利率为2%)
    risk_free_rate = 0.02
    sharpe_ratio = (annual_return - risk_free_rate) / volatility if volatility > 0 else 0
    
    # 最大回撤
    cumulative = (1 + daily_returns).cumprod()
    rolling_max = cumulative.expanding().max()
    drawdown = (cumulative - rolling_max) / rolling_max
    max_drawdown = drawdown.min() * 100
    
    # 胜率
    winning_days = len(daily_returns[daily_returns > 0])
    total_trading_days = len(daily_returns)
    win_rate = (winning_days / total_trading_days * 100) if total_trading_days > 0 else 0
    
    # 交易次数
    num_trades = len(backtest_results['trades'])
    buy_trades = len([t for t in backtest_results['trades'] if t['Type'] == 'Buy'])
    
    return {
        'total_return': total_return,
        'annual_return': annual_return * 100,
        'buy_hold_return': buy_hold_return,
        'volatility': volatility * 100,
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown': max_drawdown,
        'win_rate': win_rate,
        'num_trades': num_trades,
        'num_buy_trades': buy_trades,
        'final_value': final_value
    }

def create_backtest_chart(backtest_results, symbol):
    """
    创建回测结果图表
    """
    df = backtest_results['data']
    trades = backtest_results['trades']
    
    # 创建子图
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=[
            f'{symbol} 价格与移动平均线',
            '策略vs买入持有收益对比',
            '回撤曲线'
        ],
        row_heights=[0.5, 0.3, 0.2]
    )
    
    # 价格图
    fig.add_trace(go.Scatter(
        x=df['Date'], y=df['Close'],
        mode='lines', name='收盘价',
        line=dict(color='black', width=1)
    ), row=1, col=1)
    
    # 移动平均线
    if 'SMA_20' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['Date'], y=df['SMA_20'],
            mode='lines', name='SMA 20',
            line=dict(color='blue', width=1)
        ), row=1, col=1)
    
    if 'SMA_50' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['Date'], y=df['SMA_50'],
            mode='lines', name='SMA 50',
            line=dict(color='red', width=1)
        ), row=1, col=1)
    
    # 交易信号标记
    buy_trades = [t for t in trades if t['Type'] == 'Buy']
    sell_trades = [t for t in trades if t['Type'] == 'Sell']
    
    if buy_trades:
        fig.add_trace(go.Scatter(
            x=[t['Date'] for t in buy_trades],
            y=[t['Price'] for t in buy_trades],
            mode='markers', name='买入',
            marker=dict(symbol='triangle-up', color='green', size=10)
        ), row=1, col=1)
    
    if sell_trades:
        fig.add_trace(go.Scatter(
            x=[t['Date'] for t in sell_trades],
            y=[t['Price'] for t in sell_trades],
            mode='markers', name='卖出',
            marker=dict(symbol='triangle-down', color='red', size=10)
        ), row=1, col=1)
    
    # 收益对比图
    fig.add_trace(go.Scatter(
        x=df['Date'], y=df['Cumulative_Return'],
        mode='lines', name='策略收益',
        line=dict(color='green', width=2)
    ), row=2, col=1)
    
    fig.add_trace(go.Scatter(
        x=df['Date'], y=df['Buy_Hold_Return'],
        mode='lines', name='买入持有',
        line=dict(color='blue', width=2)
    ), row=2, col=1)
    
    # 回撤图
    daily_returns = df['Daily_Return'].dropna()
    if not daily_returns.empty:
        cumulative = (1 + daily_returns).cumprod()
        rolling_max = cumulative.expanding().max()
        drawdown = (cumulative - rolling_max) / rolling_max * 100
        
        fig.add_trace(go.Scatter(
            x=df['Date'][1:], y=drawdown,
            mode='lines', name='回撤',
            fill='tonexty', line=dict(color='red', width=1)
        ), row=3, col=1)
    
    # 更新布局
    fig.update_xaxes(title_text="日期", row=3, col=1)
    fig.update_yaxes(title_text="价格 ($)", row=1, col=1)
    fig.update_yaxes(title_text="累计收益 (%)", row=2, col=1)
    fig.update_yaxes(title_text="回撤 (%)", row=3, col=1)
    
    fig.update_layout(
        height=800,
        title=f'{symbol} SMA策略回测结果',
        showlegend=True,
        hovermode='x unified'
    )
    
    return fig