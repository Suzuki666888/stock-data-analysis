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
    
    # Add oscillator/indicator panels
    if indicators_config.get('macd', False):
        panels.append('macd')
        panel_titles.append('MACD')
    
    if indicators_config.get('rsi', False):
        panels.append('rsi')
        panel_titles.append('RSI')
    
    if indicators_config.get('kdj', False):
        panels.append('kdj')
        panel_titles.append('KDJ')
    
    if indicators_config.get('adx', False):
        panels.append('adx')
        panel_titles.append('DMI/ADX')
    
    if indicators_config.get('roc', False):
        panels.append('roc')
        panel_titles.append('ROC')
    
    if indicators_config.get('cci', False):
        panels.append('cci')
        panel_titles.append('CCI')
    
    if indicators_config.get('mtm', False):
        panels.append('mtm')
        panel_titles.append('MTM')
    
    if indicators_config.get('williams', False):
        panels.append('williams')
        panel_titles.append('Williams %R')
    
    # Volume indicators
    if indicators_config.get('obv', False):
        panels.append('obv')
        panel_titles.append('OBV')
    
    if indicators_config.get('mfi', False):
        panels.append('mfi')
        panel_titles.append('MFI')
    
    if indicators_config.get('vpt', False):
        panels.append('vpt')
        panel_titles.append('VPT')
    
    if indicators_config.get('vr', False):
        panels.append('vr')
        panel_titles.append('VR')
    
    if indicators_config.get('atr', False):
        panels.append('atr')
        panel_titles.append('ATR')
    
    num_panels = len(panels)
    
    # Create dynamic subplot layout with adjusted row heights
    if num_panels == 1:
        row_heights = [1.0]
    elif num_panels == 2:
        row_heights = [0.7, 0.3]
    elif num_panels == 3:
        row_heights = [0.5, 0.3, 0.2]
    elif num_panels == 4:
        row_heights = [0.45, 0.25, 0.15, 0.15]
    elif num_panels == 5:
        row_heights = [0.4, 0.2, 0.15, 0.15, 0.1]
    elif num_panels == 6:
        row_heights = [0.35, 0.2, 0.15, 0.12, 0.1, 0.08]
    else:
        # For 7+ panels, distribute height more evenly
        price_height = 0.35
        other_height = (1 - price_height) / (num_panels - 1)
        row_heights = [price_height] + [other_height] * (num_panels - 1)
    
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
                increasing_line_color='#00FFB3',  # 霓虹绿
                decreasing_line_color='#FF006E'   # 霓虹粉红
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
                    line=dict(color='#00D9FF', width=2),  # 霓虹蓝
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
                    line=dict(color='#FFB800', width=2),  # 科技橙
                    opacity=0.8
                ),
                row=current_row, col=1
            )
    
    # Add Parabolic SAR if selected
    if indicators_config.get('sar', False):
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=indicators['SAR'],
                name='SAR',
                mode='markers',
                marker=dict(size=3, color='purple'),
                opacity=0.8
            ),
            row=current_row, col=1
        )
    
    # Add Ichimoku Cloud if selected
    if indicators_config.get('ichimoku', False):
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=indicators['Ichimoku_Tenkan'],
                name='Tenkan-sen',
                line=dict(color='red', width=1),
                opacity=0.7
            ),
            row=current_row, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=indicators['Ichimoku_Kijun'],
                name='Kijun-sen',
                line=dict(color='blue', width=1),
                opacity=0.7
            ),
            row=current_row, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=indicators['Ichimoku_SenkouA'],
                name='Senkou A',
                line=dict(color='green', width=1),
                fill=None,
                opacity=0.3
            ),
            row=current_row, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=indicators['Ichimoku_SenkouB'],
                name='Senkou B',
                line=dict(color='red', width=1),
                fill='tonexty',
                opacity=0.2
            ),
            row=current_row, col=1
        )
    
    # Add Fibonacci Retracement if selected
    if indicators_config.get('fibonacci', False):
        fib_levels = ['Fib_0', 'Fib_236', 'Fib_382', 'Fib_500', 'Fib_618', 'Fib_786', 'Fib_1']
        fib_colors = ['red', 'orange', 'yellow', 'green', 'blue', 'purple', 'red']
        fib_names = ['0%', '23.6%', '38.2%', '50%', '61.8%', '78.6%', '100%']
        
        for i, (level, color, name) in enumerate(zip(fib_levels, fib_colors, fib_names)):
            fig.add_trace(
                go.Scatter(
                    x=data['Date'],
                    y=indicators[level],
                    name=f'Fib {name}',
                    line=dict(color=color, width=1, dash='dash'),
                    opacity=0.5
                ),
                row=current_row, col=1
            )
    
    current_row += 1
    
    # Add volume panel if requested
    if show_volume:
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
                line=dict(color='#B24BF3', width=2)  # 科技紫
            ),
            row=current_row, col=1
        )
        
        # RSI reference lines
        fig.add_hline(y=70, line_dash="dash", line_color="red", opacity=0.5, row=current_row, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", opacity=0.5, row=current_row, col=1)
        current_row += 1
    
    # Add KDJ panel if selected
    if indicators_config.get('kdj', False):
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['K'], name='K', line=dict(color='blue', width=2)), row=current_row, col=1)
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['D'], name='D', line=dict(color='orange', width=2)), row=current_row, col=1)
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['J'], name='J', line=dict(color='purple', width=2)), row=current_row, col=1)
        fig.add_hline(y=80, line_dash="dash", line_color="red", opacity=0.5, row=current_row, col=1)
        fig.add_hline(y=20, line_dash="dash", line_color="green", opacity=0.5, row=current_row, col=1)
        current_row += 1
    
    # Add ADX panel if selected
    if indicators_config.get('adx', False):
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['Plus_DI'], name='+DI', line=dict(color='green', width=2)), row=current_row, col=1)
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['Minus_DI'], name='-DI', line=dict(color='red', width=2)), row=current_row, col=1)
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['ADX'], name='ADX', line=dict(color='purple', width=2)), row=current_row, col=1)
        fig.add_hline(y=25, line_dash="dash", line_color="gray", opacity=0.5, row=current_row, col=1)
        current_row += 1
    
    # Add ROC panel if selected
    if indicators_config.get('roc', False):
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['ROC'], name='ROC', line=dict(color='blue', width=2)), row=current_row, col=1)
        fig.add_hline(y=0, line_dash="dash", line_color="black", opacity=0.5, row=current_row, col=1)
        current_row += 1
    
    # Add CCI panel if selected
    if indicators_config.get('cci', False):
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['CCI'], name='CCI', line=dict(color='purple', width=2)), row=current_row, col=1)
        fig.add_hline(y=100, line_dash="dash", line_color="red", opacity=0.5, row=current_row, col=1)
        fig.add_hline(y=-100, line_dash="dash", line_color="green", opacity=0.5, row=current_row, col=1)
        current_row += 1
    
    # Add MTM panel if selected
    if indicators_config.get('mtm', False):
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['MTM'], name='MTM', line=dict(color='blue', width=2)), row=current_row, col=1)
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['MTMMA'], name='MTM MA', line=dict(color='red', width=1)), row=current_row, col=1)
        fig.add_hline(y=0, line_dash="dash", line_color="black", opacity=0.5, row=current_row, col=1)
        current_row += 1
    
    # Add Williams %R panel if selected
    if indicators_config.get('williams', False):
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['Williams_R'], name='Williams %R', line=dict(color='purple', width=2)), row=current_row, col=1)
        fig.add_hline(y=-20, line_dash="dash", line_color="red", opacity=0.5, row=current_row, col=1)
        fig.add_hline(y=-80, line_dash="dash", line_color="green", opacity=0.5, row=current_row, col=1)
        current_row += 1
    
    # Add OBV panel if selected
    if indicators_config.get('obv', False):
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['OBV'], name='OBV', line=dict(color='blue', width=2), fill='tozeroy'), row=current_row, col=1)
        current_row += 1
    
    # Add MFI panel if selected
    if indicators_config.get('mfi', False):
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['MFI'], name='MFI', line=dict(color='purple', width=2)), row=current_row, col=1)
        fig.add_hline(y=80, line_dash="dash", line_color="red", opacity=0.5, row=current_row, col=1)
        fig.add_hline(y=20, line_dash="dash", line_color="green", opacity=0.5, row=current_row, col=1)
        current_row += 1
    
    # Add VPT panel if selected
    if indicators_config.get('vpt', False):
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['VPT'], name='VPT', line=dict(color='blue', width=2), fill='tozeroy'), row=current_row, col=1)
        current_row += 1
    
    # Add VR panel if selected
    if indicators_config.get('vr', False):
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['VR'], name='VR', line=dict(color='orange', width=2)), row=current_row, col=1)
        fig.add_hline(y=200, line_dash="dash", line_color="red", opacity=0.5, row=current_row, col=1)
        fig.add_hline(y=80, line_dash="dash", line_color="green", opacity=0.5, row=current_row, col=1)
        current_row += 1
    
    # Add ATR panel if selected
    if indicators_config.get('atr', False):
        fig.add_trace(go.Scatter(x=data['Date'], y=indicators['ATR'], name='ATR', line=dict(color='purple', width=2), fill='tozeroy'), row=current_row, col=1)
        current_row += 1
    
    # Update layout - 深色科技主题
    fig.update_layout(
        title=f'{symbol} Technical Analysis',
        template='plotly_dark',
        showlegend=True,
        height=200 + (num_panels * 200),  # Dynamic height based on panels
        xaxis_rangeslider_visible=False,
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(20, 27, 61, 0.5)',
        font=dict(color='#E8F1FF'),
        title_font=dict(size=20, color='#00D9FF')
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