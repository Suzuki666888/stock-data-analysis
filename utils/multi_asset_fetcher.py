"""
Multi-Asset Data Fetcher
支持股票、ETF、基金等多种资产类型的数据获取
"""

import yfinance as yf
import pandas as pd
from typing import Dict, Optional, Tuple, List
from datetime import datetime


class MultiAssetFetcher:
    """多资产数据获取器"""
    
    # 资产类型映射
    ASSET_TYPES = {
        "stock": "股票",
        "etf": "ETF",
        "fund": "基金",
        "index": "指数"
    }
    
    def __init__(self, symbol: str, asset_type: str = "stock"):
        """
        初始化多资产获取器
        
        Args:
            symbol: 资产代码（如 AAPL, SPY, VFIAX）
            asset_type: 资产类型（stock, etf, fund, index）
        """
        self.symbol = symbol.upper()
        self.asset_type = asset_type
        self.ticker = yf.Ticker(symbol)
    
    def detect_asset_type(self) -> str:
        """
        自动检测资产类型
        
        Returns:
            资产类型字符串
        """
        try:
            info = self.ticker.info
            
            # 检测ETF
            if info.get('quoteType') == 'ETF':
                return 'etf'
            
            # 检测基金
            if info.get('quoteType') in ['MUTUALFUND', 'FUND']:
                return 'fund'
            
            # 检测指数
            if info.get('quoteType') == 'INDEX':
                return 'index'
            
            # 默认为股票
            return 'stock'
            
        except Exception:
            return 'stock'
    
    def get_asset_info(self) -> Optional[Dict]:
        """
        获取资产信息
        
        Returns:
            资产信息字典
        """
        try:
            info = self.ticker.info
            
            # 基础信息
            asset_data = {
                'symbol': self.symbol,
                'name': info.get('longName', info.get('shortName', self.symbol)),
                'type': self.asset_type,
                'type_cn': self.ASSET_TYPES.get(self.asset_type, '未知'),
                'currency': info.get('currency', 'USD'),
                'exchange': info.get('exchange', 'N/A')
            }
            
            # 价格信息
            asset_data['current_price'] = info.get('currentPrice', info.get('regularMarketPrice', 0))
            asset_data['previous_close'] = info.get('previousClose', 0)
            asset_data['open'] = info.get('open', info.get('regularMarketOpen', 0))
            asset_data['day_high'] = info.get('dayHigh', info.get('regularMarketDayHigh', 0))
            asset_data['day_low'] = info.get('dayLow', info.get('regularMarketDayLow', 0))
            
            # 市值信息（股票和ETF）
            if self.asset_type in ['stock', 'etf']:
                asset_data['market_cap'] = info.get('marketCap', 0)
                asset_data['volume'] = info.get('volume', info.get('regularMarketVolume', 0))
                asset_data['avg_volume'] = info.get('averageVolume', 0)
            
            # ETF特定信息
            if self.asset_type == 'etf':
                asset_data['total_assets'] = info.get('totalAssets', 0)
                asset_data['yield'] = info.get('yield', 0)
                asset_data['ytd_return'] = info.get('ytdReturn', 0)
            
            # 基金特定信息
            if self.asset_type == 'fund':
                asset_data['category'] = info.get('category', 'N/A')
                asset_data['fund_family'] = info.get('fundFamily', 'N/A')
                asset_data['three_year_avg_return'] = info.get('threeYearAverageReturn', 0)
                asset_data['five_year_avg_return'] = info.get('fiveYearAverageReturn', 0)
            
            # 股票特定信息
            if self.asset_type == 'stock':
                asset_data['sector'] = info.get('sector', 'N/A')
                asset_data['industry'] = info.get('industry', 'N/A')
                asset_data['pe_ratio'] = info.get('trailingPE', 0)
                asset_data['forward_pe'] = info.get('forwardPE', 0)
                asset_data['dividend_yield'] = info.get('dividendYield', 0)
            
            return asset_data
            
        except Exception as e:
            print(f"Error fetching asset info: {str(e)}")
            return None
    
    def get_historical_data(self, period: str = "1y") -> pd.DataFrame:
        """
        获取历史数据
        
        Args:
            period: 时间周期（1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max）
            
        Returns:
            历史数据DataFrame
        """
        try:
            data = self.ticker.history(period=period)
            
            if data.empty:
                return pd.DataFrame()
            
            # 确保索引是datetime类型
            if not isinstance(data.index, pd.DatetimeIndex):
                data.index = pd.to_datetime(data.index)
            
            return data
            
        except Exception as e:
            print(f"Error fetching historical data: {str(e)}")
            return pd.DataFrame()
    
    def get_historical_data_range(self, start_date: str, end_date: str) -> pd.DataFrame:
        """
        获取指定日期范围的历史数据
        
        Args:
            start_date: 开始日期（YYYY-MM-DD）
            end_date: 结束日期（YYYY-MM-DD）
            
        Returns:
            历史数据DataFrame
        """
        try:
            data = self.ticker.history(start=start_date, end=end_date)
            
            if data.empty:
                return pd.DataFrame()
            
            # 确保索引是datetime类型
            if not isinstance(data.index, pd.DatetimeIndex):
                data.index = pd.to_datetime(data.index)
            
            return data
            
        except Exception as e:
            print(f"Error fetching historical data: {str(e)}")
            return pd.DataFrame()
    
    @staticmethod
    def validate_symbol(symbol: str) -> Tuple[bool, str]:
        """
        验证资产代码
        
        Args:
            symbol: 资产代码
            
        Returns:
            (是否有效, 错误信息)
        """
        if not symbol or len(symbol) < 1:
            return False, "资产代码不能为空"
        
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # 检查是否有基本信息
            if not info or len(info) < 5:
                return False, f"无法找到资产 {symbol}"
            
            return True, ""
            
        except Exception as e:
            return False, f"验证失败: {str(e)}"
    
    @staticmethod
    def get_popular_assets() -> Dict[str, List[str]]:
        """
        获取热门资产列表
        
        Returns:
            按类型分类的热门资产字典
        """
        return {
            "stock": [
                "AAPL - Apple Inc.",
                "GOOGL - Alphabet Inc.",
                "MSFT - Microsoft Corp.",
                "TSLA - Tesla Inc.",
                "AMZN - Amazon.com Inc.",
                "NVDA - NVIDIA Corp.",
                "META - Meta Platforms",
                "JPM - JPMorgan Chase"
            ],
            "etf": [
                "SPY - SPDR S&P 500 ETF",
                "QQQ - Invesco QQQ Trust",
                "VOO - Vanguard S&P 500 ETF",
                "IWM - iShares Russell 2000 ETF",
                "VTI - Vanguard Total Stock Market ETF",
                "DIA - SPDR Dow Jones Industrial Average ETF",
                "EEM - iShares MSCI Emerging Markets ETF",
                "GLD - SPDR Gold Shares"
            ],
            "fund": [
                "VFIAX - Vanguard 500 Index Fund",
                "VTSAX - Vanguard Total Stock Market Index Fund",
                "FXAIX - Fidelity 500 Index Fund",
                "VTIAX - Vanguard Total International Stock Index Fund"
            ],
            "index": [
                "^GSPC - S&P 500",
                "^DJI - Dow Jones Industrial Average",
                "^IXIC - NASDAQ Composite",
                "^RUT - Russell 2000"
            ]
        }
