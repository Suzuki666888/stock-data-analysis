"""
Strategy Executor - 策略代码执行引擎
在受限环境中执行AI生成的策略代码

⚠️ SECURITY NOTE (For Educational/Demo Use Only):
This is a prototype implementation with known limitations:
1. Sandbox escape possible via pandas/numpy __globals__ access
2. Timeout mechanism is currently disabled for cross-platform compatibility
3. Not suitable for production or multi-user environments

For production use, consider:
- Using subprocess with proper isolation
- Implementing AST-based code validation
- Adding proper timeout mechanisms
- Running in containerized environment
"""

import pandas as pd
import numpy as np
from typing import Optional, Tuple
import multiprocessing
import time
from contextlib import contextmanager


class TimeoutException(Exception):
    """执行超时异常"""
    pass


@contextmanager
def time_limit(seconds: int):
    """执行时间限制上下文管理器 (简化版，跳过超时检查)"""
    # Note: 为了跨平台兼容性，暂时禁用超时检查
    # 在实际部署时可以使用multiprocessing或其他跨平台方案
    yield


class StrategyExecutor:
    """策略执行引擎 - 安全沙箱环境"""
    
    def __init__(self):
        self.max_execution_time = 30  # 最大执行时间（秒）
        
    def execute_strategy(self, strategy_code: str, data: pd.DataFrame) -> Tuple[Optional[pd.Series], Optional[str]]:
        """
        在安全环境中执行策略代码
        
        Args:
            strategy_code: AI生成的策略代码
            data: 股票历史数据
            
        Returns:
            Tuple[交易信号Series, 错误信息]
        """
        # 移除import语句（因为pd和np已经在环境中）
        import re
        cleaned_code = re.sub(r'^\s*import\s+.*$', '', strategy_code, flags=re.MULTILINE)
        cleaned_code = re.sub(r'^\s*from\s+.*import\s+.*$', '', cleaned_code, flags=re.MULTILINE)
        
        # 准备安全的执行环境
        safe_globals = {
            'pd': pd,
            'np': np,
            '__builtins__': {
                'range': range,
                'len': len,
                'abs': abs,
                'max': max,
                'min': min,
                'sum': sum,
                'round': round,
                'int': int,
                'float': float,
                'bool': bool,
                'str': str,
                'list': list,
                'dict': dict,
                'tuple': tuple,
                'set': set,
                'True': True,
                'False': False,
                'None': None,
            }
        }
        
        safe_locals = {}
        
        try:
            # 使用超时控制执行代码
            with time_limit(self.max_execution_time):
                # 编译并执行代码
                exec(cleaned_code, safe_globals, safe_locals)
                
                # 检查是否定义了strategy函数
                if 'strategy' not in safe_locals:
                    return None, "错误：未找到strategy函数定义"
                
                strategy_func = safe_locals['strategy']
                
                # 执行策略函数
                signals = strategy_func(data)
                
                # 验证返回值
                if not isinstance(signals, pd.Series):
                    return None, "错误：策略函数必须返回pd.Series类型"
                
                if len(signals) != len(data):
                    return None, "错误：返回的信号长度与数据长度不匹配"
                
                # 验证信号值（只允许-1, 0, 1）
                unique_values = signals.dropna().unique()
                valid_values = {-1, 0, 1, -1.0, 0.0, 1.0}
                if not all(v in valid_values for v in unique_values):
                    return None, f"错误：信号值必须为-1（卖出）、0（持有）或1（买入），当前包含：{unique_values}"
                
                return signals, None
                
        except TimeoutException as e:
            return None, f"执行超时：策略代码运行超过{self.max_execution_time}秒"
        except NameError as e:
            return None, f"变量未定义错误：{str(e)}"
        except AttributeError as e:
            return None, f"属性错误：{str(e)}"
        except KeyError as e:
            return None, f"键错误：{str(e)}"
        except Exception as e:
            return None, f"执行错误：{type(e).__name__} - {str(e)}"
    
    def backtest_strategy(self, 
                         signals: pd.Series, 
                         data: pd.DataFrame,
                         initial_capital: float = 100000,
                         commission_rate: float = 0.001,
                         stop_loss: Optional[float] = None,
                         take_profit: Optional[float] = None) -> dict:
        """
        执行策略回测
        
        Args:
            signals: 交易信号Series
            data: 股票历史数据
            initial_capital: 初始资金
            commission_rate: 手续费率
            stop_loss: 止损比例（例如0.05表示5%）
            take_profit: 止盈比例
            
        Returns:
            回测结果字典
        """
        capital = initial_capital
        position = 0  # 持仓数量
        buy_price = 0  # 买入价格
        trades = []  # 交易记录
        equity_curve = []  # 权益曲线
        
        for i in range(len(data)):
            current_price = data['Close'].iloc[i]
            signal = signals.iloc[i] if pd.notna(signals.iloc[i]) else 0
            current_equity = capital + position * current_price
            
            # 检查止损止盈
            if position > 0:
                price_change_pct = (current_price - buy_price) / buy_price
                
                # 止损
                if stop_loss and price_change_pct <= -stop_loss:
                    sell_value = position * current_price * (1 - commission_rate)
                    capital += sell_value
                    trades.append({
                        'date': data.index[i],
                        'type': 'SELL (止损)',
                        'price': current_price,
                        'quantity': position,
                        'value': sell_value
                    })
                    position = 0
                    continue
                
                # 止盈
                if take_profit and price_change_pct >= take_profit:
                    sell_value = position * current_price * (1 - commission_rate)
                    capital += sell_value
                    trades.append({
                        'date': data.index[i],
                        'type': 'SELL (止盈)',
                        'price': current_price,
                        'quantity': position,
                        'value': sell_value
                    })
                    position = 0
                    continue
            
            # 处理交易信号
            if signal == 1 and position == 0:  # 买入信号且当前无持仓
                # 全仓买入
                position = int(capital / current_price)
                buy_price = current_price
                cost = position * current_price * (1 + commission_rate)
                capital -= cost
                trades.append({
                    'date': data.index[i],
                    'type': 'BUY',
                    'price': current_price,
                    'quantity': position,
                    'value': cost
                })
            
            elif signal == -1 and position > 0:  # 卖出信号且当前有持仓
                # 全部卖出
                sell_value = position * current_price * (1 - commission_rate)
                capital += sell_value
                trades.append({
                    'date': data.index[i],
                    'type': 'SELL',
                    'price': current_price,
                    'quantity': position,
                    'value': sell_value
                })
                position = 0
            
            # 记录当前权益
            equity_curve.append({
                'date': data.index[i],
                'equity': current_equity,
                'position': position
            })
        
        # 如果最后还有持仓，按最后价格平仓
        if position > 0:
            final_price = data['Close'].iloc[-1]
            sell_value = position * final_price * (1 - commission_rate)
            capital += sell_value
            trades.append({
                'date': data.index[-1],
                'type': 'SELL (平仓)',
                'price': final_price,
                'quantity': position,
                'value': sell_value
            })
        
        # 计算性能指标
        final_equity = equity_curve[-1]['equity'] if equity_curve else initial_capital
        total_return = (final_equity - initial_capital) / initial_capital
        
        # 计算最大回撤
        equity_values = [e['equity'] for e in equity_curve]
        peak = equity_values[0]
        max_drawdown = 0
        for value in equity_values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        # 计算夏普比率（简化版，假设无风险利率为0）
        equity_df = pd.DataFrame(equity_curve)
        if len(equity_df) > 1:
            daily_returns = equity_df['equity'].pct_change().dropna()
            if len(daily_returns) > 0 and daily_returns.std() > 0:
                sharpe_ratio = (daily_returns.mean() / daily_returns.std()) * np.sqrt(252)
            else:
                sharpe_ratio = 0
        else:
            sharpe_ratio = 0
        
        # 计算年化收益率
        trading_days = len(data)
        years = trading_days / 252
        annualized_return = ((final_equity / initial_capital) ** (1 / years) - 1) if years > 0 else 0
        
        return {
            'initial_capital': initial_capital,
            'final_equity': final_equity,
            'total_return': total_return,
            'total_return_pct': total_return * 100,
            'annualized_return': annualized_return,
            'annualized_return_pct': annualized_return * 100,
            'max_drawdown': max_drawdown,
            'max_drawdown_pct': max_drawdown * 100,
            'sharpe_ratio': sharpe_ratio,
            'total_trades': len(trades),
            'trades': trades,
            'equity_curve': equity_curve
        }
