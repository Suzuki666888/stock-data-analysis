import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

def create_stock_chart(data, symbol, period, include_ma=True):
    """Create an interactive stock price chart with volume"""
    
    # Create subplots with secondary y-axis for volume
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.1,
        subplot_titles=(f'{symbol} Stock Price', 'Volume'),
        row_width=[0.7, 0.3]
    )
    
    # Add candlestick chart - 科技风配色
    fig.add_trace(
        go.Candlestick(
            x=data['Date'],
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name=f'{symbol} Price',
            increasing_line_color='#00FFB3',  # 霓虹绿
            decreasing_line_color='#FF006E'   # 霓虹粉红
        ),
        row=1, col=1
    )
    
    # Add moving averages if requested and we have enough data
    if include_ma:
        if len(data) >= 20:
            data['MA20'] = data['Close'].rolling(window=20).mean()
            fig.add_trace(
                go.Scatter(
                    x=data['Date'],
                    y=data['MA20'],
                    name='MA 20',
                    line=dict(color='#00D9FF', width=2),  # 霓虹蓝
                    opacity=0.7
                ),
                row=1, col=1
            )
        
        if len(data) >= 50:
            data['MA50'] = data['Close'].rolling(window=50).mean()
            fig.add_trace(
                go.Scatter(
                    x=data['Date'],
                    y=data['MA50'],
                    name='MA 50',
                    line=dict(color='#FFB800', width=2),  # 科技橙
                    opacity=0.7
                ),
                row=1, col=1
            )
    
    # Add volume bar chart - 科技风配色
    colors = ['#FF006E' if close < open else '#00FFB3' 
              for close, open in zip(data['Close'], data['Open'])]
    
    fig.add_trace(
        go.Bar(
            x=data['Date'],
            y=data['Volume'],
            name='Volume',
            marker_color=colors,
            opacity=0.6
        ),
        row=2, col=1
    )
    
    # Update layout - 深色科技主题
    fig.update_layout(
        title=f'{symbol} Stock Analysis - {period}',
        xaxis_title='Date',
        yaxis_title='Price ($)',
        template='plotly_dark',
        showlegend=True,
        height=700,
        xaxis_rangeslider_visible=False,
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(20, 27, 61, 0.5)',
        font=dict(color='#E8F1FF'),
        title_font=dict(size=20, color='#00D9FF')
    )
    
    # Update y-axis for volume
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    
    # Add hover information for candlestick
    fig.update_traces(
        hoverinfo='x+y',
        selector=dict(type='candlestick')
    )
    
    return fig

def create_price_chart(data, symbol, chart_type='line'):
    """Create a simple price chart"""
    
    fig = go.Figure()
    
    if chart_type == 'candlestick':
        fig.add_trace(
            go.Candlestick(
                x=data['Date'],
                open=data['Open'],
                high=data['High'],
                low=data['Low'],
                close=data['Close'],
                name=symbol
            )
        )
    else:
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=data['Close'],
                mode='lines',
                name=f'{symbol} Close Price',
                line=dict(color='#00D9FF', width=2)  # 霓虹蓝
            )
        )
    
    fig.update_layout(
        title=f'{symbol} Price Chart',
        xaxis_title='Date',
        yaxis_title='Price ($)',
        template='plotly_dark',
        showlegend=True,
        height=500,
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(20, 27, 61, 0.5)',
        font=dict(color='#E8F1FF'),
        title_font=dict(size=20, color='#00D9FF')
    )
    
    return fig

def create_volume_chart(data, symbol):
    """Create a volume chart"""
    
    colors = ['#FF006E' if close < open else '#00FFB3' 
              for close, open in zip(data['Close'], data['Open'])]
    
    fig = go.Figure()
    
    fig.add_trace(
        go.Bar(
            x=data['Date'],
            y=data['Volume'],
            name='Volume',
            marker_color=colors,
            opacity=0.7
        )
    )
    
    fig.update_layout(
        title=f'{symbol} Trading Volume',
        xaxis_title='Date',
        yaxis_title='Volume',
        template='plotly_dark',
        height=400,
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(20, 27, 61, 0.5)',
        font=dict(color='#E8F1FF'),
        title_font=dict(size=20, color='#00D9FF')
    )
    
    return fig

def create_returns_chart(data, symbol):
    """Create a returns chart"""
    
    # Calculate daily returns
    data['Returns'] = data['Close'].pct_change() * 100
    
    fig = go.Figure()
    
    fig.add_trace(
        go.Scatter(
            x=data['Date'],
            y=data['Returns'],
            mode='lines',
            name='Daily Returns (%)',
            line=dict(color='purple', width=1),
            fill='tonexty'
        )
    )
    
    # Add zero line
    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="black",
        opacity=0.5
    )
    
    fig.update_layout(
        title=f'{symbol} Daily Returns',
        xaxis_title='Date',
        yaxis_title='Returns (%)',
        template='plotly_dark',
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(20, 27, 61, 0.5)',
        font=dict(color='#E8F1FF'),
        title_font=dict(size=20, color='#00D9FF'),
        height=400
    )
    
    return fig

def calculate_technical_indicators(data):
    """Calculate various technical indicators"""
    
    indicators = {}
    
    # Simple Moving Averages
    indicators['SMA_20'] = data['Close'].rolling(window=20).mean()
    indicators['SMA_50'] = data['Close'].rolling(window=50).mean()
    indicators['SMA_200'] = data['Close'].rolling(window=200).mean()
    
    # Exponential Moving Averages
    indicators['EMA_12'] = data['Close'].ewm(span=12).mean()
    indicators['EMA_26'] = data['Close'].ewm(span=26).mean()
    
    # MACD
    indicators['MACD'] = indicators['EMA_12'] - indicators['EMA_26']
    indicators['MACD_Signal'] = indicators['MACD'].ewm(span=9).mean()
    indicators['MACD_Histogram'] = indicators['MACD'] - indicators['MACD_Signal']
    
    # RSI
    delta = data['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    indicators['RSI'] = 100 - (100 / (1 + rs))
    
    # Bollinger Bands
    sma_20 = data['Close'].rolling(window=20).mean()
    std_20 = data['Close'].rolling(window=20).std()
    indicators['BB_Upper'] = sma_20 + (std_20 * 2)
    indicators['BB_Lower'] = sma_20 - (std_20 * 2)
    indicators['BB_Middle'] = sma_20
    
    # DMI / ADX (动向指标)
    dmi_adx = calculate_dmi_adx(data)
    indicators.update(dmi_adx)
    
    # Parabolic SAR (抛物线指标)
    indicators['SAR'] = calculate_parabolic_sar(data)
    
    # KDJ (随机指标)
    kdj = calculate_kdj(data)
    indicators.update(kdj)
    
    # ROC (变动率指标)
    indicators['ROC'] = calculate_roc(data)
    
    # CCI (顺势指标)
    indicators['CCI'] = calculate_cci(data)
    
    # MTM (动量指标)
    mtm = calculate_mtm(data)
    indicators.update(mtm)
    
    # OBV (能量潮)
    indicators['OBV'] = calculate_obv(data)
    
    # MFI (资金流量指数)
    indicators['MFI'] = calculate_mfi(data)
    
    # VPT (量价趋势)
    indicators['VPT'] = calculate_vpt(data)
    
    # VR (成交量比率)
    indicators['VR'] = calculate_vr(data)
    
    # ATR (平均真实波幅)
    indicators['ATR'] = calculate_atr(data)
    
    # Ichimoku Cloud (一目均衡表)
    ichimoku = calculate_ichimoku(data)
    indicators.update(ichimoku)
    
    # Williams %R (威廉指标)
    indicators['Williams_R'] = calculate_williams_r(data)
    
    # Fibonacci Retracement (斐波那契回调)
    fib = calculate_fibonacci(data)
    indicators.update(fib)
    
    return indicators


def calculate_dmi_adx(data, n=14):
    """Calculate DMI and ADX indicators using Wilder's method"""
    high = data['High']
    low = data['Low']
    close = data['Close']
    
    # Calculate directional movements with mutual exclusivity
    up_move = high.diff()
    down_move = -low.diff()
    
    # Apply Wilder's directional movement rules
    plus_dm = pd.Series(0.0, index=data.index)
    minus_dm = pd.Series(0.0, index=data.index)
    
    # +DM is valid only when up_move > down_move AND up_move > 0
    # -DM is valid only when down_move > up_move AND down_move > 0
    plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0)
    minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0)
    
    plus_dm = pd.Series(plus_dm, index=data.index)
    minus_dm = pd.Series(minus_dm, index=data.index)
    
    # Calculate True Range
    tr1 = high - low
    tr2 = abs(high - close.shift(1))
    tr3 = abs(low - close.shift(1))
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    
    # Wilder's smoothing (similar to EMA with alpha = 1/n)
    def wilder_smooth(series, n):
        result = pd.Series(index=series.index, dtype='float64')
        
        # Handle short series: return NaN series if not enough data
        if len(series) < n:
            return result
        
        # Initialize with first n values average
        first_val = series.iloc[:n].mean()
        result.iloc[n-1] = first_val
        
        # Apply Wilder's smoothing from position n onwards
        for i in range(n, len(series)):
            if pd.notna(result.iloc[i-1]) and pd.notna(series.iloc[i]):
                result.iloc[i] = (result.iloc[i-1] * (n - 1) + series.iloc[i]) / n
        return result
    
    # Smooth TR, +DM, -DM using Wilder's method
    smoothed_tr = wilder_smooth(tr, n)
    smoothed_plus_dm = wilder_smooth(plus_dm, n)
    smoothed_minus_dm = wilder_smooth(minus_dm, n)
    
    # Calculate +DI and -DI
    plus_di = 100 * (smoothed_plus_dm / smoothed_tr)
    minus_di = 100 * (smoothed_minus_dm / smoothed_tr)
    
    # Calculate DX and ADX
    dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
    adx = wilder_smooth(dx, n)
    
    return {
        'Plus_DI': plus_di,
        'Minus_DI': minus_di,
        'ADX': adx
    }


def calculate_parabolic_sar(data, af_start=0.02, af_max=0.2, af_increment=0.02):
    """Calculate Parabolic SAR with proper initialization and SAR clamping"""
    high = data['High'].values
    low = data['Low'].values
    close = data['Close'].values
    
    n = len(data)
    sar = np.zeros(n)
    ep = np.zeros(n)
    af = np.zeros(n)
    trend = np.zeros(n)
    
    # Determine initial trend from first 5 bars
    if n < 5:
        return pd.Series(low if close[-1] > close[0] else high, index=data.index)
    
    # Initial trend: bullish if close is rising
    initial_trend = 1 if close[4] > close[0] else -1
    
    if initial_trend == 1:  # Start in uptrend
        sar[0] = low[0]
        ep[0] = high[0]
    else:  # Start in downtrend
        sar[0] = high[0]
        ep[0] = low[0]
    
    af[0] = af_start
    trend[0] = initial_trend
    
    for i in range(1, n):
        # Calculate new SAR
        sar[i] = sar[i-1] + af[i-1] * (ep[i-1] - sar[i-1])
        
        if trend[i-1] == 1:  # Uptrend
            # Clamp SAR to not exceed prior two lows
            if i >= 1:
                sar[i] = min(sar[i], low[i-1])
            if i >= 2:
                sar[i] = min(sar[i], low[i-2])
            
            # Check for trend reversal
            if low[i] < sar[i]:
                trend[i] = -1
                sar[i] = ep[i-1]  # SAR becomes the prior EP
                ep[i] = low[i]
                af[i] = af_start
            else:
                trend[i] = 1
                # Update EP and AF if new high
                if high[i] > ep[i-1]:
                    ep[i] = high[i]
                    af[i] = min(af[i-1] + af_increment, af_max)
                else:
                    ep[i] = ep[i-1]
                    af[i] = af[i-1]
        else:  # Downtrend
            # Clamp SAR to not go below prior two highs
            if i >= 1:
                sar[i] = max(sar[i], high[i-1])
            if i >= 2:
                sar[i] = max(sar[i], high[i-2])
            
            # Check for trend reversal
            if high[i] > sar[i]:
                trend[i] = 1
                sar[i] = ep[i-1]  # SAR becomes the prior EP
                ep[i] = high[i]
                af[i] = af_start
            else:
                trend[i] = -1
                # Update EP and AF if new low
                if low[i] < ep[i-1]:
                    ep[i] = low[i]
                    af[i] = min(af[i-1] + af_increment, af_max)
                else:
                    ep[i] = ep[i-1]
                    af[i] = af[i-1]
    
    return pd.Series(sar, index=data.index)


def calculate_kdj(data, n=9):
    """Calculate KDJ indicator"""
    low_n = data['Low'].rolling(window=n).min()
    high_n = data['High'].rolling(window=n).max()
    
    rsv = 100 * (data['Close'] - low_n) / (high_n - low_n)
    
    k = rsv.ewm(com=2, adjust=False).mean()
    d = k.ewm(com=2, adjust=False).mean()
    j = 3 * k - 2 * d
    
    return {'K': k, 'D': d, 'J': j}


def calculate_roc(data, n=12):
    """Calculate Rate of Change"""
    roc = 100 * (data['Close'] - data['Close'].shift(n)) / data['Close'].shift(n)
    return roc


def calculate_cci(data, n=20):
    """Calculate Commodity Channel Index"""
    tp = (data['High'] + data['Low'] + data['Close']) / 3
    ma_tp = tp.rolling(window=n).mean()
    md = tp.rolling(window=n).apply(lambda x: np.abs(x - x.mean()).mean())
    
    cci = (tp - ma_tp) / (0.015 * md)
    return cci


def calculate_mtm(data, n=12):
    """Calculate Momentum indicator"""
    mtm = data['Close'] - data['Close'].shift(n)
    mtmma = mtm.rolling(window=n).mean()
    
    return {'MTM': mtm, 'MTMMA': mtmma}


def calculate_obv(data):
    """Calculate On Balance Volume"""
    obv = np.where(data['Close'] > data['Close'].shift(1), data['Volume'],
           np.where(data['Close'] < data['Close'].shift(1), -data['Volume'], 0))
    obv = pd.Series(obv, index=data.index).cumsum()
    return obv


def calculate_mfi(data, n=14):
    """Calculate Money Flow Index"""
    tp = (data['High'] + data['Low'] + data['Close']) / 3
    mf = tp * data['Volume']
    
    positive_mf = np.where(tp > tp.shift(1), mf, 0)
    negative_mf = np.where(tp < tp.shift(1), mf, 0)
    
    positive_mf_sum = pd.Series(positive_mf, index=data.index).rolling(window=n).sum()
    negative_mf_sum = pd.Series(negative_mf, index=data.index).rolling(window=n).sum()
    
    mfi = 100 - (100 / (1 + positive_mf_sum / negative_mf_sum))
    return mfi


def calculate_vpt(data):
    """Calculate Volume Price Trend"""
    vpt = (data['Volume'] * (data['Close'] - data['Close'].shift(1)) / data['Close'].shift(1)).cumsum()
    return vpt


def calculate_vr(data, n=26):
    """Calculate Volume Ratio"""
    up_volume = np.where(data['Close'] > data['Close'].shift(1), data['Volume'], 0)
    down_volume = np.where(data['Close'] < data['Close'].shift(1), data['Volume'], 0)
    
    avs = pd.Series(up_volume, index=data.index).rolling(window=n).sum()
    avd = pd.Series(down_volume, index=data.index).rolling(window=n).sum()
    
    vr = 100 * avs / avd
    return vr


def calculate_atr(data, n=14):
    """Calculate Average True Range"""
    high = data['High']
    low = data['Low']
    close = data['Close']
    
    tr1 = high - low
    tr2 = abs(high - close.shift(1))
    tr3 = abs(low - close.shift(1))
    
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.ewm(span=n, adjust=False).mean()
    
    return atr


def calculate_ichimoku(data):
    """Calculate Ichimoku Cloud"""
    # Tenkan-sen (转换线): 9期
    high_9 = data['High'].rolling(window=9).max()
    low_9 = data['Low'].rolling(window=9).min()
    tenkan = (high_9 + low_9) / 2
    
    # Kijun-sen (基准线): 26期
    high_26 = data['High'].rolling(window=26).max()
    low_26 = data['Low'].rolling(window=26).min()
    kijun = (high_26 + low_26) / 2
    
    # Senkou Span A (先行带A): 向前移26期
    senkou_a = ((tenkan + kijun) / 2).shift(26)
    
    # Senkou Span B (先行带B): 向前移26期
    high_52 = data['High'].rolling(window=52).max()
    low_52 = data['Low'].rolling(window=52).min()
    senkou_b = ((high_52 + low_52) / 2).shift(26)
    
    # Chikou Span (滞后线): 向后移26期
    chikou = data['Close'].shift(-26)
    
    return {
        'Ichimoku_Tenkan': tenkan,
        'Ichimoku_Kijun': kijun,
        'Ichimoku_SenkouA': senkou_a,
        'Ichimoku_SenkouB': senkou_b,
        'Ichimoku_Chikou': chikou
    }


def calculate_williams_r(data, n=14):
    """Calculate Williams %R"""
    high_n = data['High'].rolling(window=n).max()
    low_n = data['Low'].rolling(window=n).min()
    
    williams_r = -100 * (high_n - data['Close']) / (high_n - low_n)
    return williams_r


def calculate_fibonacci(data):
    """Calculate Fibonacci Retracement Levels"""
    high = data['High'].max()
    low = data['Low'].min()
    diff = high - low
    
    levels = {
        'Fib_0': high,
        'Fib_236': high - diff * 0.236,
        'Fib_382': high - diff * 0.382,
        'Fib_500': high - diff * 0.5,
        'Fib_618': high - diff * 0.618,
        'Fib_786': high - diff * 0.786,
        'Fib_1': low
    }
    
    # Convert to Series with constant values
    for key, value in levels.items():
        levels[key] = pd.Series([value] * len(data), index=data.index)
    
    return levels

def create_technical_chart(data, symbol, indicators):
    """Create a chart with technical indicators"""
    
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=(f'{symbol} Price with Bollinger Bands', 'MACD', 'RSI'),
        row_heights=[0.6, 0.2, 0.2]
    )
    
    # Price chart with Bollinger Bands
    fig.add_trace(
        go.Candlestick(
            x=data['Date'],
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name=symbol
        ),
        row=1, col=1
    )
    
    # Bollinger Bands
    fig.add_trace(
        go.Scatter(
            x=data['Date'],
            y=indicators['BB_Upper'],
            name='BB Upper',
            line=dict(color='red', width=1),
            opacity=0.5
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=data['Date'],
            y=indicators['BB_Lower'],
            name='BB Lower',
            line=dict(color='red', width=1),
            fill='tonexty',
            opacity=0.2
        ),
        row=1, col=1
    )
    
    # MACD
    fig.add_trace(
        go.Scatter(
            x=data['Date'],
            y=indicators['MACD'],
            name='MACD',
            line=dict(color='blue', width=2)
        ),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=data['Date'],
            y=indicators['MACD_Signal'],
            name='Signal',
            line=dict(color='red', width=1)
        ),
        row=2, col=1
    )
    
    # RSI
    fig.add_trace(
        go.Scatter(
            x=data['Date'],
            y=indicators['RSI'],
            name='RSI',
            line=dict(color='purple', width=2)
        ),
        row=3, col=1
    )
    
    # RSI reference lines
    fig.add_hline(y=70, line_dash="dash", line_color="red", opacity=0.5, row=3, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", opacity=0.5, row=3, col=1)
    
    fig.update_layout(
        title=f'{symbol} Technical Analysis',
        template='plotly_dark',
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(20, 27, 61, 0.5)',
        font=dict(color='#E8F1FF'),
        title_font=dict(size=20, color='#00D9FF'),
        height=800,
        showlegend=True,
        xaxis_rangeslider_visible=False
    )
    
    return fig
