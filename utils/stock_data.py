import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import streamlit as st
import time

class StockDataFetcher:
    """Class to handle stock data fetching from Yahoo Finance"""
    
    def __init__(self, symbol):
        self.symbol = symbol.upper()
        self.ticker = yf.Ticker(self.symbol)
    
    def get_stock_info(self):
        """Fetch basic stock information"""
        try:
            # Add delay to avoid rate limiting (increased for stricter networks)
            time.sleep(1.5)
            info = self.ticker.info
            
            # Check if the ticker is valid by looking for key fields
            if not info or info.get('regularMarketPrice') is None and info.get('currentPrice') is None:
                return None
            
            return info
        
        except Exception as e:
            error_msg = str(e)
            # Check for rate limit errors
            if "Too Many Requests" in error_msg or "429" in error_msg:
                st.warning("⏳ Yahoo Finance速率限制 - 请等待30秒后重试")
                return None
            st.error(f"获取股票信息时出错：{error_msg}")
            return None
    
    def get_historical_data(self, period="1y", max_retries=3):
        """Fetch historical stock data with retry logic"""
        for attempt in range(max_retries):
            try:
                # Add delay to avoid rate limiting
                if attempt > 0:
                    wait_time = attempt * 3  # Progressive delay (increased)
                    st.info(f"⏳ 重试中... (尝试 {attempt + 1}/{max_retries})，等待 {wait_time} 秒")
                    time.sleep(wait_time)
                else:
                    time.sleep(1.5)  # Initial delay increased
                
                # Map period to valid yfinance periods
                period_mapping = {
                    "1d": "1d",
                    "5d": "5d", 
                    "1mo": "1mo",
                    "3mo": "3mo",
                    "6mo": "6mo",
                    "1y": "1y",
                    "2y": "2y",
                    "5y": "5y",
                    "10y": "10y",
                    "ytd": "ytd",
                    "max": "max"
                }
                
                yf_period = period_mapping.get(period, "1y")
                
                # For 1 day, we need different interval
                if period == "1d":
                    data = self.ticker.history(period="1d", interval="1m")
                else:
                    data = self.ticker.history(period=yf_period)
                
                if data.empty:
                    return pd.DataFrame()
                
                # Reset index to make Date a column
                data.reset_index(inplace=True)
                
                # Ensure we have the required columns
                required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
                if not all(col in data.columns for col in required_columns):
                    return pd.DataFrame()
                
                return data
            
            except Exception as e:
                error_msg = str(e)
                # Check for rate limit errors
                if "Too Many Requests" in error_msg or "429" in error_msg:
                    if attempt < max_retries - 1:
                        continue  # Retry
                    else:
                        st.error("⚠️ Yahoo Finance速率限制 - 请等待1-2分钟后重试")
                        return pd.DataFrame()
                else:
                    st.error(f"获取历史数据时出错：{error_msg}")
                    return pd.DataFrame()
        
        return pd.DataFrame()
    
    def get_historical_data_range(self, start_date, end_date):
        """Fetch historical stock data for a specific date range"""
        try:
            data = self.ticker.history(start=start_date, end=end_date)
            
            if data.empty:
                return pd.DataFrame()
            
            # Reset index to make Date a column
            data.reset_index(inplace=True)
            
            # Ensure we have the required columns
            required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
            if not all(col in data.columns for col in required_columns):
                return pd.DataFrame()
            
            return data
        
        except Exception as e:
            st.error(f"Error fetching historical data for date range: {str(e)}")
            return pd.DataFrame()
    
    def get_financial_data(self):
        """Fetch additional financial data"""
        try:
            # Get financials
            financials = self.ticker.financials
            balance_sheet = self.ticker.balance_sheet
            cash_flow = self.ticker.cashflow
            
            return {
                'financials': financials,
                'balance_sheet': balance_sheet,
                'cash_flow': cash_flow
            }
        
        except Exception as e:
            st.error(f"Error fetching financial data: {str(e)}")
            return None
    
    def get_recommendations(self):
        """Fetch analyst recommendations"""
        try:
            recommendations = self.ticker.recommendations
            return recommendations
        
        except Exception as e:
            st.error(f"Error fetching recommendations: {str(e)}")
            return None
    
    def validate_symbol(self):
        """Validate if the stock symbol exists"""
        try:
            # Use a simpler validation method to avoid extra API calls
            time.sleep(1.0)
            data = self.ticker.history(period="5d")
            return not data.empty
        
        except:
            return False
    
    @staticmethod
    def search_symbols(query):
        """Search for stock symbols (basic implementation)"""
        # This is a basic implementation. In a production app, you might want to use
        # a more comprehensive symbol search API
        common_symbols = {
            'APPLE': 'AAPL',
            'MICROSOFT': 'MSFT', 
            'GOOGLE': 'GOOGL',
            'AMAZON': 'AMZN',
            'TESLA': 'TSLA',
            'META': 'META',
            'NETFLIX': 'NFLX',
            'NVIDIA': 'NVDA',
            'BERKSHIRE': 'BRK-B',
            'JOHNSON': 'JNJ',
            'VISA': 'V',
            'WALMART': 'WMT',
            'DISNEY': 'DIS',
            'COCA COLA': 'KO',
            'INTEL': 'INTC',
            'CISCO': 'CSCO',
            'PEPSI': 'PEP',
            'ADOBE': 'ADBE',
            'SALESFORCE': 'CRM',
            'ORACLE': 'ORCL'
        }
        
        query_upper = query.upper()
        suggestions = []
        
        for company, symbol in common_symbols.items():
            if query_upper in company or query_upper in symbol:
                suggestions.append(symbol)
        
        return suggestions[:5]  # Return top 5 suggestions

def get_market_status():
    """Get current market status"""
    try:
        # Use SPY as a proxy for market status
        spy = yf.Ticker("SPY")
        info = spy.info
        
        market_state = info.get('marketState', 'UNKNOWN')
        
        return {
            'state': market_state,
            'is_open': market_state == 'REGULAR',
            'next_open': info.get('regularMarketTime'),
            'timezone': info.get('timeZoneFullName', 'America/New_York')
        }
    
    except:
        return {
            'state': 'UNKNOWN',
            'is_open': False,
            'next_open': None,
            'timezone': 'America/New_York'
        }

def format_market_time(timestamp):
    """Format market timestamp"""
    if timestamp:
        try:
            dt = datetime.fromtimestamp(timestamp)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except:
            return "N/A"
    return "N/A"
