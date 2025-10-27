"""
Pre-built strategy templates for learning and quick start.
"""

BEGINNER_STRATEGIES = {
    "Moving Average Crossover": {
        "description": "Buy when short-term MA crosses above long-term MA, sell when it crosses below",
        "difficulty": "beginner",
        "category": "trend_following",
        "code": """# Moving Average Crossover Strategy
# Buy when 5-day MA crosses above 20-day MA
# Sell when 5-day MA crosses below 20-day MA

def generate_signals(data):
    # Calculate moving averages
    data['MA5'] = data['Close'].rolling(window=5).mean()
    data['MA20'] = data['Close'].rolling(window=20).mean()
    
    # Generate signals
    signals = []
    for i in range(len(data)):
        if i == 0:
            signals.append(0)
            continue
        
        # Buy signal: MA5 crosses above MA20
        if data['MA5'].iloc[i] > data['MA20'].iloc[i] and data['MA5'].iloc[i-1] <= data['MA20'].iloc[i-1]:
            signals.append(1)
        # Sell signal: MA5 crosses below MA20
        elif data['MA5'].iloc[i] < data['MA20'].iloc[i] and data['MA5'].iloc[i-1] >= data['MA20'].iloc[i-1]:
            signals.append(-1)
        else:
            signals.append(0)
    
    return signals
""",
        "is_premium": False
    },
    
    "RSI Oversold/Overbought": {
        "description": "Buy when RSI drops below 30 (oversold), sell when RSI rises above 70 (overbought)",
        "difficulty": "beginner",
        "category": "momentum",
        "code": """# RSI Strategy
# Buy when RSI < 30 (oversold)
# Sell when RSI > 70 (overbought)

def generate_signals(data):
    # Calculate RSI
    delta = data['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    data['RSI'] = 100 - (100 / (1 + rs))
    
    # Generate signals
    signals = []
    for i in range(len(data)):
        rsi = data['RSI'].iloc[i]
        
        if rsi < 30:  # Oversold - Buy
            signals.append(1)
        elif rsi > 70:  # Overbought - Sell
            signals.append(-1)
        else:
            signals.append(0)
    
    return signals
""",
        "is_premium": False
    },
    
    "Bollinger Bands Breakout": {
        "description": "Buy when price breaks above upper band, sell when it breaks below lower band",
        "difficulty": "intermediate",
        "category": "volatility",
        "code": """# Bollinger Bands Strategy
# Buy when price breaks above upper band
# Sell when price breaks below lower band

def generate_signals(data):
    # Calculate Bollinger Bands
    data['MA20'] = data['Close'].rolling(window=20).mean()
    data['STD20'] = data['Close'].rolling(window=20).std()
    data['Upper_Band'] = data['MA20'] + (data['STD20'] * 2)
    data['Lower_Band'] = data['MA20'] - (data['STD20'] * 2)
    
    # Generate signals
    signals = []
    for i in range(len(data)):
        if i == 0:
            signals.append(0)
            continue
        
        price = data['Close'].iloc[i]
        prev_price = data['Close'].iloc[i-1]
        upper = data['Upper_Band'].iloc[i]
        lower = data['Lower_Band'].iloc[i]
        
        # Buy signal: Price breaks above upper band
        if price > upper and prev_price <= data['Upper_Band'].iloc[i-1]:
            signals.append(1)
        # Sell signal: Price breaks below lower band
        elif price < lower and prev_price >= data['Lower_Band'].iloc[i-1]:
            signals.append(-1)
        else:
            signals.append(0)
    
    return signals
""",
        "is_premium": False
    },
    
    "Volume Surge": {
        "description": "Buy when volume surges with price increase, indicating strong momentum",
        "difficulty": "intermediate",
        "category": "volume",
        "code": """# Volume Surge Strategy
# Buy when volume is 2x average and price increases
# Sell when volume is 2x average and price decreases

def generate_signals(data):
    # Calculate average volume
    data['Avg_Volume'] = data['Volume'].rolling(window=20).mean()
    
    # Generate signals
    signals = []
    for i in range(len(data)):
        if i == 0:
            signals.append(0)
            continue
        
        volume = data['Volume'].iloc[i]
        avg_vol = data['Avg_Volume'].iloc[i]
        price_change = data['Close'].iloc[i] - data['Close'].iloc[i-1]
        
        # Buy signal: Volume surge with price increase
        if volume > avg_vol * 2 and price_change > 0:
            signals.append(1)
        # Sell signal: Volume surge with price decrease
        elif volume > avg_vol * 2 and price_change < 0:
            signals.append(-1)
        else:
            signals.append(0)
    
    return signals
""",
        "is_premium": False
    },
    
    "MACD Signal": {
        "description": "Buy when MACD line crosses above signal line, sell when it crosses below",
        "difficulty": "intermediate",
        "category": "momentum",
        "code": """# MACD Strategy
# Buy when MACD crosses above Signal line
# Sell when MACD crosses below Signal line

def generate_signals(data):
    # Calculate MACD
    exp1 = data['Close'].ewm(span=12, adjust=False).mean()
    exp2 = data['Close'].ewm(span=26, adjust=False).mean()
    data['MACD'] = exp1 - exp2
    data['Signal'] = data['MACD'].ewm(span=9, adjust=False).mean()
    
    # Generate signals
    signals = []
    for i in range(len(data)):
        if i == 0:
            signals.append(0)
            continue
        
        # Buy signal: MACD crosses above Signal
        if data['MACD'].iloc[i] > data['Signal'].iloc[i] and data['MACD'].iloc[i-1] <= data['Signal'].iloc[i-1]:
            signals.append(1)
        # Sell signal: MACD crosses below Signal
        elif data['MACD'].iloc[i] < data['Signal'].iloc[i] and data['MACD'].iloc[i-1] >= data['Signal'].iloc[i-1]:
            signals.append(-1)
        else:
            signals.append(0)
    
    return signals
""",
        "is_premium": False
    }
}


def initialize_strategy_templates(db):
    """Initialize strategy templates in database"""
    for name, template in BEGINNER_STRATEGIES.items():
        try:
            db.create_strategy_template(
                name=name,
                description=template['description'],
                strategy_code=template['code'],
                difficulty_level=template['difficulty'],
                category=template['category'],
                is_premium=template.get('is_premium', False),
                price=0.00
            )
        except Exception as e:
            # Template might already exist
            pass


def get_demo_strategy():
    """Get the default demo strategy for quick start"""
    return {
        "name": "Moving Average Crossover",
        "code": BEGINNER_STRATEGIES["Moving Average Crossover"]["code"],
        "description": BEGINNER_STRATEGIES["Moving Average Crossover"]["description"]
    }
