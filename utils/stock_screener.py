"""
Stock Screener - AI-powered stock selection strategy
支持基于AI策略的多股票筛选
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
from utils.multi_asset_fetcher import MultiAssetFetcher
from utils.strategy_executor import StrategyExecutor


class StockScreener:
    """AI驱动的股票筛选器"""
    
    def __init__(self):
        self.executor = StrategyExecutor()
    
    def screen_stocks(
        self, 
        symbols: List[str], 
        strategy_code: str,
        period: str = "1y",
        asset_type: str = "stock"
    ) -> Tuple[List[Dict], Optional[str]]:
        """
        使用策略筛选股票
        
        Args:
            symbols: 股票代码列表
            strategy_code: 策略代码
            period: 时间周期
            asset_type: 资产类型
            
        Returns:
            (符合条件的股票列表, 错误信息)
        """
        results = []
        errors = []
        
        for symbol in symbols:
            try:
                # 获取历史数据
                fetcher = MultiAssetFetcher(symbol, asset_type)
                historical = fetcher.get_historical_data(period)
                
                if historical.empty:
                    errors.append(f"{symbol}: 无法获取数据")
                    continue
                
                # 准备数据（设置datetime索引）
                historical_copy = historical.copy()
                if 'Date' in historical_copy.columns:
                    historical_copy.set_index('Date', inplace=True)
                
                # 执行策略
                signals, error = self.executor.execute_strategy(strategy_code, historical_copy)
                
                if error:
                    errors.append(f"{symbol}: {error}")
                    continue
                
                if signals is None:
                    errors.append(f"{symbol}: 策略执行无结果")
                    continue
                
                # 分析信号
                buy_signals = len(signals[signals == 1])
                sell_signals = len(signals[signals == -1])
                
                # 获取最后一个信号
                last_signal = signals.iloc[-1] if len(signals) > 0 else 0
                last_signal_type = "买入" if last_signal == 1 else "卖出" if last_signal == -1 else "持有"
                
                # 获取资产信息
                asset_info = fetcher.get_asset_info()
                asset_name = asset_info['name'] if asset_info else symbol
                current_price = asset_info['current_price'] if asset_info else historical['Close'].iloc[-1]
                
                # 计算简单的得分（基于买入信号频率）
                total_signals = buy_signals + sell_signals
                buy_ratio = (buy_signals / total_signals * 100) if total_signals > 0 else 0
                
                results.append({
                    'symbol': symbol,
                    'name': asset_name,
                    'current_price': current_price,
                    'buy_signals': buy_signals,
                    'sell_signals': sell_signals,
                    'last_signal': last_signal_type,
                    'buy_ratio': buy_ratio,
                    'score': self._calculate_score(signals, historical_copy)
                })
                
            except Exception as e:
                errors.append(f"{symbol}: {str(e)}")
                continue
        
        # 按分数排序
        results.sort(key=lambda x: x['score'], reverse=True)
        
        error_msg = "\n".join(errors) if errors else None
        return results, error_msg
    
    def _calculate_score(self, signals: pd.Series, data: pd.DataFrame) -> float:
        """
        计算股票得分
        
        策略：
        - 最近有买入信号：+50分
        - 买入信号多于卖出信号：+30分
        - 价格趋势向上：+20分
        """
        score = 0.0
        
        # 最近10天有买入信号
        recent_signals = signals.tail(10)
        if 1 in recent_signals.values:
            score += 50
        
        # 买入信号数量
        buy_count = len(signals[signals == 1])
        sell_count = len(signals[signals == -1])
        if buy_count > sell_count:
            score += 30
        
        # 价格趋势（最近30天）
        if len(data) >= 30:
            recent_close = data['Close'].tail(30)
            if recent_close.iloc[-1] > recent_close.iloc[0]:
                price_change = (recent_close.iloc[-1] - recent_close.iloc[0]) / recent_close.iloc[0] * 100
                score += min(price_change, 20)  # 最多加20分
        
        return round(score, 2)
    
    @staticmethod
    def get_stock_universe(category: str = "sp500") -> List[str]:
        """
        获取股票池
        
        Args:
            category: 股票池类别（sp500, nasdaq100, dow30, popular）
            
        Returns:
            股票代码列表
        """
        stock_universes = {
            "popular": [
                "AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "NVDA", "META", "JPM",
                "V", "WMT", "JNJ", "PG", "DIS", "NFLX", "ADBE", "CRM"
            ],
            "tech": [
                "AAPL", "GOOGL", "MSFT", "AMZN", "NVDA", "META", "TSLA", "NFLX",
                "ADBE", "CRM", "ORCL", "INTC", "AMD", "QCOM", "CSCO", "IBM"
            ],
            "finance": [
                "JPM", "BAC", "WFC", "C", "GS", "MS", "AXP", "BLK",
                "SCHW", "USB", "PNC", "TFC", "BK", "STT", "COF", "CME"
            ],
            "healthcare": [
                "JNJ", "UNH", "PFE", "ABBV", "TMO", "MRK", "ABT", "LLY",
                "DHR", "BMY", "AMGN", "GILD", "CVS", "CI", "HUM", "ISRG"
            ],
            "consumer": [
                "AMZN", "WMT", "HD", "NKE", "SBUX", "MCD", "TGT", "LOW",
                "COST", "TJX", "DG", "DLTR", "ROST", "BBY", "ULTA", "GPS"
            ]
        }
        
        return stock_universes.get(category, stock_universes["popular"])
