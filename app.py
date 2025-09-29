import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import io
from utils.stock_data import StockDataFetcher
from utils.chart_utils import create_stock_chart, calculate_technical_indicators
from utils.chart_utils_enhanced import create_dynamic_technical_chart

# Page configuration
st.set_page_config(
    page_title="Stock Data Analysis",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'stock_data' not in st.session_state:
    st.session_state.stock_data = None
if 'selected_symbol' not in st.session_state:
    st.session_state.selected_symbol = ""

def main():
    st.title("📈 Stock Data Analysis")
    st.markdown("---")
    
    # Sidebar for controls
    with st.sidebar:
        st.header("📊 Controls")
        
        # Stock symbol input
        symbol_input = st.text_input(
            "Enter Stock Symbol",
            value=st.session_state.selected_symbol,
            placeholder="e.g., AAPL, GOOGL, MSFT",
            help="Enter a valid stock ticker symbol"
        )
        symbol = symbol_input.upper() if symbol_input else ""
        
        # Time period selection
        time_periods = {
            "1 Day": "1d",
            "1 Week": "5d", 
            "1 Month": "1mo",
            "3 Months": "3mo",
            "6 Months": "6mo",
            "1 Year": "1y",
            "2 Years": "2y",
            "5 Years": "5y"
        }
        
        selected_period = st.selectbox(
            "Select Time Period",
            options=list(time_periods.keys()),
            index=4  # Default to 6 months
        )
        
        st.markdown("---")
        
        # Technical Indicators Section
        st.subheader("📈 Technical Indicators")
        
        show_technical = st.checkbox(
            "Show Technical Analysis",
            help="Display MACD, RSI, and Bollinger Bands"
        )
        
        if show_technical:
            st.markdown("**Quick Setup:**")
            
            # Indicator preset buttons
            preset_col1, preset_col2, preset_col3, preset_col4 = st.columns(4)
            
            with preset_col1:
                if st.button("📈 Trend", help="Moving averages + Bollinger Bands", use_container_width=True):
                    st.session_state.checkbox_ma = True
                    st.session_state.checkbox_bollinger = True
                    st.session_state.checkbox_macd = False
                    st.session_state.checkbox_rsi = False
                    st.rerun()
            
            with preset_col2:
                if st.button("⚡ Momentum", help="RSI + MACD oscillators", use_container_width=True):
                    st.session_state.checkbox_ma = False
                    st.session_state.checkbox_bollinger = False
                    st.session_state.checkbox_macd = True
                    st.session_state.checkbox_rsi = True
                    st.rerun()
            
            with preset_col3:
                if st.button("📊 Volatility", help="Bollinger Bands + RSI", use_container_width=True):
                    st.session_state.checkbox_ma = False
                    st.session_state.checkbox_bollinger = True
                    st.session_state.checkbox_macd = False
                    st.session_state.checkbox_rsi = True
                    st.rerun()
            
            with preset_col4:
                if st.button("🔄 All Indicators", help="Complete technical analysis", use_container_width=True):
                    st.session_state.checkbox_ma = True
                    st.session_state.checkbox_bollinger = True
                    st.session_state.checkbox_macd = True
                    st.session_state.checkbox_rsi = True
                    st.rerun()
            
            st.markdown("**Custom Selection:**")
            
            col1, col2 = st.columns(2)
            with col1:
                show_ma = st.checkbox(
                    "Moving Averages (20, 50)", 
                    value=st.session_state.get('checkbox_ma', True),
                    key="checkbox_ma"
                )
                show_bollinger = st.checkbox(
                    "Bollinger Bands", 
                    value=st.session_state.get('checkbox_bollinger', True),
                    key="checkbox_bollinger"
                )
            
            with col2:
                show_macd = st.checkbox(
                    "MACD", 
                    value=st.session_state.get('checkbox_macd', True),
                    key="checkbox_macd"
                )
                show_rsi = st.checkbox(
                    "RSI", 
                    value=st.session_state.get('checkbox_rsi', True),
                    key="checkbox_rsi"
                )
        else:
            show_ma = show_bollinger = show_macd = show_rsi = False
        
        st.markdown("---")
        
        # Chart Type Selection
        chart_type = st.selectbox(
            "Chart Type",
            options=["Standard", "Technical Analysis"],
            help="Choose between standard price chart or technical analysis view"
        )
        
        # Fetch data button
        fetch_button = st.button("🔄 Fetch Data", type="primary", width="stretch")
    
    # Main content area
    if fetch_button and symbol:
        st.session_state.selected_symbol = symbol
        
        with st.spinner(f"Fetching data for {symbol}..."):
            try:
                # Initialize data fetcher
                fetcher = StockDataFetcher(symbol)
                
                # Get stock info and historical data
                stock_info = fetcher.get_stock_info()
                historical_data = fetcher.get_historical_data(time_periods[selected_period])
                
                if stock_info is None:
                    st.error(f"❌ Stock symbol '{symbol}' not found. Please check the symbol and try again.")
                    return
                
                if historical_data.empty:
                    st.error(f"❌ No historical data available for '{symbol}' in the selected time period.")
                    return
                
                st.session_state.stock_data = {
                    'info': stock_info,
                    'historical': historical_data,
                    'symbol': symbol,
                    'period': selected_period,
                    'chart_type': chart_type,
                    'show_technical': show_technical,
                    'indicators': {
                        'ma': show_ma,
                        'bollinger': show_bollinger,
                        'macd': show_macd,
                        'rsi': show_rsi
                    }
                }
                
                st.success(f"✅ Successfully loaded data for {symbol}")
                
            except Exception as e:
                st.error(f"❌ Error fetching data: {str(e)}")
                return
    
    # Display data if available
    if st.session_state.stock_data:
        display_stock_analysis(st.session_state.stock_data)
    else:
        # Welcome message
        st.markdown("""
        ### Welcome to Stock Data Analysis! 👋
        
        **Get Started:**
        1. Enter a stock symbol in the sidebar (e.g., AAPL, GOOGL, MSFT)
        2. Select your preferred time period
        3. Click "Fetch Data" to load the analysis
        
        **Features:**
        - 📊 Comprehensive financial metrics table
        - 📈 Interactive stock price charts with technical indicators
        - ⚡ Quick indicator presets (Trend/Momentum/Volatility)
        - 📥 CSV export functionality
        - 🔄 Real-time data from Yahoo Finance
        
        **Quick Start Tips:**
        - Use **Trend** preset for long-term analysis
        - Use **Momentum** preset for short-term trading signals
        - Use **Volatility** preset to assess price stability
        """)

def display_stock_analysis(stock_data):
    """Display the complete stock analysis"""
    info = stock_data['info']
    historical = stock_data['historical']
    symbol = stock_data['symbol']
    period = stock_data['period']
    
    # Company header
    col1, col2 = st.columns([3, 1])
    
    with col1:
        company_name = info.get('longName', symbol)
        st.header(f"{company_name} ({symbol})")
        
        # Current price and change
        current_price = info.get('currentPrice', info.get('regularMarketPrice', 'N/A'))
        previous_close = info.get('previousClose', 'N/A')
        
        if current_price != 'N/A' and previous_close != 'N/A':
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100
            
            color = "green" if change >= 0 else "red"
            arrow = "↗️" if change >= 0 else "↘️"
            
            st.markdown(f"""
            <div style="font-size: 24px; font-weight: bold;">
                ${current_price:.2f} 
                <span style="color: {color};">{arrow} ${change:+.2f} ({change_percent:+.2f}%)</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"**Current Price:** ${current_price}")
    
    with col2:
        # Export options
        export_col1, export_col2 = st.columns(2)
        
        with export_col1:
            # CSV Download button
            csv_data = prepare_csv_data(info, historical)
            csv_file = csv_data.to_csv(index=False)
            
            st.download_button(
                label="📥 CSV",
                data=csv_file,
                file_name=f"{symbol}_analysis_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with export_col2:
            if st.button("📸 PNG", help="Download chart as PNG image", use_container_width=True):
                st.session_state.export_png = True
    
    st.markdown("---")
    
    # Financial metrics table
    st.subheader("📊 Key Financial Metrics")
    
    metrics_data = prepare_metrics_table(info)
    
    # Display metrics in columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Market Data**")
        market_metrics = metrics_data[metrics_data['Category'] == 'Market Data']
        st.dataframe(market_metrics[['Metric', 'Value']], hide_index=True, width="stretch")
    
    with col2:
        st.markdown("**Valuation**")
        valuation_metrics = metrics_data[metrics_data['Category'] == 'Valuation']
        st.dataframe(valuation_metrics[['Metric', 'Value']], hide_index=True, width="stretch")
    
    with col3:
        st.markdown("**Financial Health**")
        financial_metrics = metrics_data[metrics_data['Category'] == 'Financial Health']
        st.dataframe(financial_metrics[['Metric', 'Value']], hide_index=True, width="stretch")
    
    st.markdown("---")
    
    # Interactive chart
    chart_type = stock_data.get('chart_type', 'Standard')
    show_technical = stock_data.get('show_technical', False)
    indicators_config = stock_data.get('indicators', {})
    
    if not historical.empty:
        if chart_type == "Technical Analysis" and show_technical:
            st.subheader(f"📈 Technical Analysis - {period}")
            
            # Calculate technical indicators
            indicators = calculate_technical_indicators(historical)
            chart = create_dynamic_technical_chart(historical, symbol, indicators, indicators_config)
            st.plotly_chart(chart, use_container_width=True)
            
            # Display current indicator values for selected indicators
            display_current_indicators(indicators, symbol, indicators_config)
            
            # Handle PNG export
            if st.session_state.get('export_png', False):
                png_data = export_chart_as_png(chart, symbol, period, "Technical Analysis")
                if png_data:
                    st.download_button(
                        label="Download PNG Image",
                        data=png_data,
                        file_name=f"{symbol}_technical_analysis_{datetime.now().strftime('%Y%m%d_%H%M')}.png",
                        mime="image/png",
                        use_container_width=True
                    )
                st.session_state.export_png = False
        else:
            st.subheader(f"📈 Stock Price Chart - {period}")
            
            chart = create_enhanced_stock_chart(historical, symbol, period, indicators_config)
            st.plotly_chart(chart, use_container_width=True)
            
            # Show current indicator values if any indicators are enabled
            if any(indicators_config.values()):
                indicators = calculate_technical_indicators(historical)
                display_current_indicators(indicators, symbol, indicators_config)
            
            # Handle PNG export
            if st.session_state.get('export_png', False):
                png_data = export_chart_as_png(chart, symbol, period, "Standard")
                if png_data:
                    st.download_button(
                        label="Download PNG Image",
                        data=png_data,
                        file_name=f"{symbol}_price_chart_{datetime.now().strftime('%Y%m%d_%H%M')}.png",
                        mime="image/png",
                        use_container_width=True
                    )
                st.session_state.export_png = False
        
        # Historical data statistics (shown for both chart types)
        st.subheader("📋 Historical Data Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Highest Price", f"${historical['High'].max():.2f}")
        
        with col2:
            st.metric("Lowest Price", f"${historical['Low'].min():.2f}")
        
        with col3:
            avg_volume = historical['Volume'].mean()
            st.metric("Average Volume", f"{avg_volume:,.0f}")
        
        with col4:
            price_change = ((historical['Close'].iloc[-1] - historical['Close'].iloc[0]) / historical['Close'].iloc[0]) * 100
            st.metric("Period Return", f"{price_change:+.2f}%")
    else:
        st.warning("No historical data available for the selected time period.")

def prepare_metrics_table(info):
    """Prepare financial metrics table"""
    metrics = []
    
    # Market Data
    market_data = [
        ("Current Price", format_currency(info.get('currentPrice', info.get('regularMarketPrice')))),
        ("Previous Close", format_currency(info.get('previousClose'))),
        ("Open", format_currency(info.get('open', info.get('regularMarketOpen')))),
        ("Day Range", f"${info.get('dayLow', 'N/A')} - ${info.get('dayHigh', 'N/A')}" if info.get('dayLow') else 'N/A'),
        ("52 Week Range", f"${info.get('fiftyTwoWeekLow', 'N/A')} - ${info.get('fiftyTwoWeekHigh', 'N/A')}" if info.get('fiftyTwoWeekLow') else 'N/A'),
        ("Volume", format_number(info.get('volume', info.get('regularMarketVolume')))),
        ("Avg Volume", format_number(info.get('averageVolume'))),
    ]
    
    for metric, value in market_data:
        metrics.append({"Category": "Market Data", "Metric": metric, "Value": value})
    
    # Valuation
    valuation_data = [
        ("Market Cap", format_currency(info.get('marketCap'), is_large=True)),
        ("Enterprise Value", format_currency(info.get('enterpriseValue'), is_large=True)),
        ("P/E Ratio", format_ratio(info.get('trailingPE'))),
        ("Forward P/E", format_ratio(info.get('forwardPE'))),
        ("PEG Ratio", format_ratio(info.get('pegRatio'))),
        ("Price/Book", format_ratio(info.get('priceToBook'))),
        ("Price/Sales", format_ratio(info.get('priceToSalesTrailing12Months'))),
    ]
    
    for metric, value in valuation_data:
        metrics.append({"Category": "Valuation", "Metric": metric, "Value": value})
    
    # Financial Health
    financial_data = [
        ("Beta", format_ratio(info.get('beta'))),
        ("EPS", format_currency(info.get('trailingEps'))),
        ("Forward EPS", format_currency(info.get('forwardEps'))),
        ("Dividend Yield", format_percentage(info.get('dividendYield'))),
        ("Dividend Rate", format_currency(info.get('dividendRate'))),
        ("Payout Ratio", format_percentage(info.get('payoutRatio'))),
        ("Book Value", format_currency(info.get('bookValue'))),
    ]
    
    for metric, value in financial_data:
        metrics.append({"Category": "Financial Health", "Metric": metric, "Value": value})
    
    return pd.DataFrame(metrics)

def prepare_csv_data(info, historical):
    """Prepare data for CSV export"""
    # Combine key metrics and historical data
    csv_data = []
    
    # Add key metrics as rows
    key_metrics = {
        'Symbol': info.get('symbol', 'N/A'),
        'Company Name': info.get('longName', 'N/A'),
        'Current Price': info.get('currentPrice', info.get('regularMarketPrice', 'N/A')),
        'Previous Close': info.get('previousClose', 'N/A'),
        'Market Cap': info.get('marketCap', 'N/A'),
        'P/E Ratio': info.get('trailingPE', 'N/A'),
        'Dividend Yield': info.get('dividendYield', 'N/A'),
        'Beta': info.get('beta', 'N/A'),
        '52 Week High': info.get('fiftyTwoWeekHigh', 'N/A'),
        '52 Week Low': info.get('fiftyTwoWeekLow', 'N/A'),
    }
    
    # Create a summary section
    summary_df = pd.DataFrame([key_metrics])
    
    # Add historical data
    historical_copy = historical.copy()
    historical_copy.reset_index(inplace=True)
    historical_copy['Date'] = historical_copy['Date'].dt.strftime('%Y-%m-%d')
    
    # Combine both datasets
    combined_df = pd.concat([
        pd.DataFrame([{'Section': 'Company Summary'}]),
        summary_df,
        pd.DataFrame([{'Section': 'Historical Data'}]),
        historical_copy
    ], ignore_index=True)
    
    return combined_df

def format_currency(value, is_large=False):
    """Format currency values"""
    if value is None or value == 'N/A':
        return 'N/A'
    
    try:
        if is_large and value >= 1e9:
            return f"${value/1e9:.2f}B"
        elif is_large and value >= 1e6:
            return f"${value/1e6:.2f}M"
        elif is_large and value >= 1e3:
            return f"${value/1e3:.2f}K"
        else:
            return f"${value:.2f}"
    except (ValueError, TypeError):
        return 'N/A'

def format_number(value):
    """Format large numbers"""
    if value is None or value == 'N/A':
        return 'N/A'
    
    try:
        if value >= 1e9:
            return f"{value/1e9:.2f}B"
        elif value >= 1e6:
            return f"{value/1e6:.2f}M"
        elif value >= 1e3:
            return f"{value/1e3:.2f}K"
        else:
            return f"{value:,.0f}"
    except (ValueError, TypeError):
        return 'N/A'

def format_ratio(value):
    """Format ratio values"""
    if value is None or value == 'N/A':
        return 'N/A'
    
    try:
        return f"{value:.2f}"
    except (ValueError, TypeError):
        return 'N/A'

def format_percentage(value):
    """Format percentage values"""
    if value is None or value == 'N/A':
        return 'N/A'
    
    try:
        return f"{value*100:.2f}%"
    except (ValueError, TypeError):
        return 'N/A'

def create_enhanced_stock_chart(data, symbol, period, indicators_config):
    """Create stock chart with optional technical indicators"""
    from utils.chart_utils import create_stock_chart
    import plotly.graph_objects as go
    
    # Start with the base chart (without automatic MAs to avoid duplication)
    fig = create_stock_chart(data, symbol, period, include_ma=False)
    
    # Add moving averages if requested
    if indicators_config.get('ma', False):
        if len(data) >= 20:
            data_copy = data.copy()
            data_copy['SMA_20'] = data_copy['Close'].rolling(window=20).mean()
            fig.add_trace(
                go.Scatter(
                    x=data_copy['Date'],
                    y=data_copy['SMA_20'],
                    name='SMA 20',
                    line=dict(color='blue', width=2),
                    opacity=0.8
                ),
                row=1, col=1
            )
        
        if len(data) >= 50:
            data_copy = data.copy()
            data_copy['SMA_50'] = data_copy['Close'].rolling(window=50).mean()
            fig.add_trace(
                go.Scatter(
                    x=data_copy['Date'],
                    y=data_copy['SMA_50'],
                    name='SMA 50',
                    line=dict(color='orange', width=2),
                    opacity=0.8
                ),
                row=1, col=1
            )
    
    # Add Bollinger Bands if requested
    if indicators_config.get('bollinger', False) and len(data) >= 20:
        data_copy = data.copy()
        sma_20 = data_copy['Close'].rolling(window=20).mean()
        std_20 = data_copy['Close'].rolling(window=20).std()
        bb_upper = sma_20 + (std_20 * 2)
        bb_lower = sma_20 - (std_20 * 2)
        
        fig.add_trace(
            go.Scatter(
                x=data_copy['Date'],
                y=bb_upper,
                name='BB Upper',
                line=dict(color='red', width=1, dash='dash'),
                opacity=0.6
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=data_copy['Date'],
                y=bb_lower,
                name='BB Lower',
                line=dict(color='red', width=1, dash='dash'),
                fill='tonexty',
                opacity=0.2
            ),
            row=1, col=1
        )
    
    return fig

def export_chart_as_png(chart, symbol, period, chart_type):
    """Export Plotly chart as PNG with enhanced title and fallback to HTML"""
    try:
        import plotly.io as pio
        
        # Try to disable MathJax (common fix for Kaleido issues)
        try:
            pio.kaleido.scope.mathjax = None
        except:
            pass
        
        # Update chart title with branding
        chart.update_layout(
            title=f"{symbol} {chart_type} - {period} | Stock Analysis Tool",
            title_font_size=16,
            title_x=0.5,
            annotations=[
                dict(
                    text=f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    xref="paper", yref="paper",
                    x=1.0, y=-0.1, xanchor='right', yanchor='top',
                    font=dict(size=10, color="gray"),
                    showarrow=False
                )
            ]
        )
        
        # Try to export as PNG bytes
        png_bytes = pio.to_image(chart, format="png", width=1200, height=800, scale=2)
        return png_bytes
    
    except Exception as e:
        # Fallback: Export as HTML for manual browser export
        try:
            html_content = pio.to_html(
                chart, 
                include_plotlyjs=True, 
                config={'displayModeBar': True, 'toImageButtonOptions': {'format': 'png', 'filename': f'{symbol}_chart', 'height': 800, 'width': 1200, 'scale': 2}}
            )
            
            # Create a download for the HTML file that user can open and export manually
            html_filename = f"{symbol}_chart_for_png_export.html"
            
            st.error(f"PNG export failed: {str(e)}")
            st.info("💡 **Alternative**: Download the interactive HTML chart below. Open it in your browser and use the camera icon (📸) in the toolbar to export as PNG.")
            
            st.download_button(
                label="📄 Download Interactive HTML Chart",
                data=html_content,
                file_name=html_filename,
                mime="text/html",
                help="Open this file in your browser and use the camera icon to export as PNG"
            )
            
            return None
        
        except Exception as html_error:
            st.error(f"Both PNG and HTML export failed: PNG: {str(e)}, HTML: {str(html_error)}")
            return None

def display_current_indicators(indicators, symbol, indicators_config):
    """Display current values of technical indicators based on user selections"""
    import pandas as pd
    st.subheader("📉 Current Technical Indicators")
    
    metrics_to_show = []
    
    # Only show RSI if user selected it
    if indicators_config.get('rsi', False) and 'RSI' in indicators and not indicators['RSI'].empty:
        current_rsi = indicators['RSI'].iloc[-1]
        if not pd.isna(current_rsi):
            metrics_to_show.append(("RSI (14)", f"{current_rsi:.2f}", "Oversold < 30, Overbought > 70"))
    
    # Only show MACD if user selected it
    if indicators_config.get('macd', False) and 'MACD' in indicators and not indicators['MACD'].empty:
        current_macd = indicators['MACD'].iloc[-1]
        current_signal = indicators['MACD_Signal'].iloc[-1]
        if not pd.isna(current_macd) and not pd.isna(current_signal):
            macd_trend = "↑" if current_macd > current_signal else "↓"
            metrics_to_show.append(("MACD", f"{current_macd:.4f} {macd_trend}", None))
    
    # Only show moving averages if user selected them
    if indicators_config.get('ma', False):
        if 'SMA_20' in indicators and not indicators['SMA_20'].empty:
            current_sma20 = indicators['SMA_20'].iloc[-1]
            if not pd.isna(current_sma20):
                metrics_to_show.append(("SMA 20", f"${current_sma20:.2f}", None))
        
        if 'SMA_50' in indicators and not indicators['SMA_50'].empty:
            current_sma50 = indicators['SMA_50'].iloc[-1]
            if not pd.isna(current_sma50):
                metrics_to_show.append(("SMA 50", f"${current_sma50:.2f}", None))
    
    # Only show Bollinger Bands if user selected them
    if indicators_config.get('bollinger', False):
        if 'BB_Upper' in indicators and not indicators['BB_Upper'].empty:
            current_bb_upper = indicators['BB_Upper'].iloc[-1]
            current_bb_lower = indicators['BB_Lower'].iloc[-1]
            if not pd.isna(current_bb_upper) and not pd.isna(current_bb_lower):
                metrics_to_show.append(("BB Range", f"${current_bb_lower:.2f} - ${current_bb_upper:.2f}", None))
    
    # Display metrics in columns
    if metrics_to_show:
        num_cols = min(len(metrics_to_show), 4)
        cols = st.columns(num_cols)
        
        for i, (label, value, help_text) in enumerate(metrics_to_show):
            with cols[i % num_cols]:
                st.metric(label, value, help=help_text)
    else:
        st.info("Select technical indicators to view current values")

if __name__ == "__main__":
    main()
