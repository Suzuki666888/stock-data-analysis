import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

def create_stock_chart(data, symbol, period):
    """Create an interactive stock price chart with volume"""
    
    # Create subplots with secondary y-axis for volume
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.1,
        subplot_titles=(f'{symbol} Stock Price', 'Volume'),
        row_width=[0.7, 0.3]
    )
    
    # Add candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=data['Date'],
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name=f'{symbol} Price',
            increasing_line_color='#00ff00',
            decreasing_line_color='#ff0000'
        ),
        row=1, col=1
    )
    
    # Add moving averages if we have enough data
    if len(data) >= 20:
        data['MA20'] = data['Close'].rolling(window=20).mean()
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=data['MA20'],
                name='MA 20',
                line=dict(color='blue', width=1),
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
                line=dict(color='orange', width=1),
                opacity=0.7
            ),
            row=1, col=1
        )
    
    # Add volume bar chart
    colors = ['red' if close < open else 'green' 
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
    
    # Update layout
    fig.update_layout(
        title=f'{symbol} Stock Analysis - {period}',
        xaxis_title='Date',
        yaxis_title='Price ($)',
        template='plotly_white',
        showlegend=True,
        height=700,
        xaxis_rangeslider_visible=False
    )
    
    # Update y-axis for volume
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    
    # Add hover information
    fig.update_traces(
        hovertemplate='<b>%{fullData.name}</b><br>' +
                      'Date: %{x}<br>' +
                      'Open: $%{open:.2f}<br>' +
                      'High: $%{high:.2f}<br>' +
                      'Low: $%{low:.2f}<br>' +
                      'Close: $%{close:.2f}<br>' +
                      '<extra></extra>',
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
                line=dict(color='blue', width=2)
            )
        )
    
    fig.update_layout(
        title=f'{symbol} Price Chart',
        xaxis_title='Date',
        yaxis_title='Price ($)',
        template='plotly_white',
        showlegend=True,
        height=500
    )
    
    return fig

def create_volume_chart(data, symbol):
    """Create a volume chart"""
    
    colors = ['red' if close < open else 'green' 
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
        template='plotly_white',
        height=400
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
        template='plotly_white',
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
    
    return indicators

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
        template='plotly_white',
        height=800,
        showlegend=True,
        xaxis_rangeslider_visible=False
    )
    
    return fig
