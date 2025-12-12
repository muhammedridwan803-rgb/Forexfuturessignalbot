"""
CHECK WHAT DATA OUR ANALYSIS USES
"""

import yfinance as yf
import pandas as pd
from datetime import datetime

print("🔬 CHECKING ANALYSIS DATA SOURCE")
print("=" * 50)

# Test the exact method we use in phase3
symbol = 'EURUSD=X'

print(f"Testing symbol: {symbol}")
print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

try:
    # This is what phase3_pro_indicators.py does
    ticker = yf.Ticker(symbol)
    
    print("\n📥 Fetching 1-hour data...")
    data_1h = ticker.history(period='2d', interval='1h')
    
    print(f"1H Data points: {len(data_1h)}")
    if not data_1h.empty:
        print(f"Latest 1H close: ${data_1h['Close'].iloc[-1]:.4f}")
        print(f"Time range: {data_1h.index[0]} to {data_1h.index[-1]}")
    
    print("\n📥 Fetching 15-minute data...")
    data_15m = ticker.history(period='1d', interval='15m')
    
    print(f"15M Data points: {len(data_15m)}")
    if not data_15m.empty:
        print(f"Latest 15M close: ${data_15m['Close'].iloc[-1]:.4f}")
    
    print("\n📥 Fetching 4-hour data...")
    data_4h = ticker.history(period='5d', interval='4h')
    
    print(f"4H Data points: {len(data_4h)}")
    if not data_4h.empty:
        print(f"Latest 4H close: ${data_4h['Close'].iloc[-1]:.4f}")
    
    print("\n" + "=" * 50)
    print("✅ DATA SOURCE ANALYSIS:")
    
    # Check if data looks real
    all_data = pd.concat([data_1h['Close'], data_15m['Close'], data_4h['Close']])
    
    if len(all_data) > 10:
        price_change = ((all_data.iloc[-1] - all_data.iloc[0]) / all_data.iloc[0]) * 100
        print(f"• Total data points: {len(all_data)}")
        print(f"• Price movement: {price_change:.2f}%")
        print(f"• Min price: ${all_data.min():.4f}")
        print(f"• Max price: ${all_data.max():.4f}")
        
        if abs(price_change) > 0.1:  # More than 0.1% movement
            print("• 📈 PRICE IS MOVING → REAL DATA")
        else:
            print("• ⚠️ Little price movement → Could be delayed data")
    else:
        print("• ❌ Not enough data")
        
except Exception as e:
    print(f"❌ Error: {e}")
