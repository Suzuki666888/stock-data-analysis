import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

def create_dynamic_technical_chart(data, symbol, indicators, indicators_config, chart_style="Candlestick", show_volume=False):
    """Create a technical analysis chart with dynamic panels based on user selections"""
    
    # Determine which panels to show
    panels = []
    panel_titles = []
    
    # Price panel is always included
    panels.append('price')
    panel_titles.append(f'{symbol} Stock Price')
    
    # Volume panel if requested
    if show_volume:
        panels.append('volume')
        panel_titles.append('Volume')
    
    if indicators_config.get('macd', False):
        panels.append('macd')
        panel_titles.append('MACD')
    
    if indicators_config.get('rsi', False):
        panels.append('rsi')
        panel_titles.append('RSI')
    
    num_panels = len(panels)
    
    # Create dynamic subplot layout
    if num_panels == 1:
        row_heights = [1.0]
    elif num_panels == 2:
        row_heights = [0.7, 0.3]
    elif num_panels == 3:
        row_heights = [0.5, 0.3, 0.2]
    else:  # 4 panels
        row_heights = [0.5, 0.2, 0.15, 0.15]
    
    fig = make_subplots(
        rows=num_panels, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=panel_titles,
        row_heights=row_heights
    )
    
    # Add price chart (always first)
    current_row = 1
    
    # Add price chart based on style
    if chart_style == "Candlestick":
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
            row=current_row, col=1
        )
    else:  # Line chart
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=data['Close'],
                mode='lines',
                name=f'{symbol} Price',
                line=dict(color='#1f77b4', width=2)
            ),
            row=current_row, col=1
        )
    
    # Add Bollinger Bands if selected
    if indicators_config.get('bollinger', False):
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=indicators['BB_Upper'],
                name='BB Upper',
                line=dict(color='red', width=1),
                opacity=0.5
            ),
            row=current_row, col=1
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
            row=current_row, col=1
        )
    
    # Add moving averages if selected
    if indicators_config.get('ma', False):
        if len(data) >= 20:
            fig.add_trace(
                go.Scatter(
                    x=data['Date'],
                    y=indicators['SMA_20'],
                    name='SMA 20',
                    line=dict(color='blue', width=2),
                    opacity=0.8
                ),
                row=current_row, col=1
            )
        
        if len(data) >= 50:
            fig.add_trace(
                go.Scatter(
                    x=data['Date'],
                    y=indicators['SMA_50'],
                    name='SMA 50',
                    line=dict(color='orange', width=2),
                    opacity=0.8
                ),
                row=current_row, col=1
            )
    
    current_row += 1
    
    # Add volume panel if requested
    if show_volume:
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
            row=current_row, col=1
        )
        current_row += 1
    
    # Add MACD panel if selected
    if indicators_config.get('macd', False):
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=indicators['MACD'],
                name='MACD',
                line=dict(color='blue', width=2)
            ),
            row=current_row, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=indicators['MACD_Signal'],
                name='Signal',
                line=dict(color='red', width=1)
            ),
            row=current_row, col=1
        )
        
        current_row += 1
    
    # Add RSI panel if selected
    if indicators_config.get('rsi', False):
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=indicators['RSI'],
                name='RSI',
                line=dict(color='purple', width=2)
            ),
            row=current_row, col=1
        )
        
        # RSI reference lines
        fig.add_hline(y=70, line_dash="dash", line_color="red", opacity=0.5, row=current_row, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", opacity=0.5, row=current_row, col=1)
    
    # Update layout
    fig.update_layout(
        title=f'{symbol} Technical Analysis',
        template='plotly_white',
        showlegend=True,
        height=200 + (num_panels * 200),  # Dynamic height based on panels
        xaxis_rangeslider_visible=False
    )
    
    # Update y-axis labels for specific panels
    panel_index = 1
    if indicators_config.get('macd', False):
        macd_row = 2 if num_panels >= 2 else None
        if macd_row:
            fig.update_yaxes(title_text="MACD", row=macd_row, col=1)
            panel_index += 1
    
    if indicators_config.get('rsi', False):
        rsi_row = panel_index + 1 if panel_index < num_panels else None
        if rsi_row:
            fig.update_yaxes(title_text="RSI", row=rsi_row, col=1)
    
    return fig