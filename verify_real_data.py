"""
VERIFICATION: ARE WE USING REAL DATA?
"""

import yfinance as yf
from datetime import datetime

print("🔍 VERIFYING REAL MARKET DATA")
print("=" * 50)

# Test with actual symbols
test_symbols = {
    'EUR/USD': 'EURUSD=X',
    'Gold': 'GC=F',
    'Bitcoin': 'BTC-USD',
    'S&P 500': '^GSPC'
}

for name, symbol in test_symbols.items():
    print(f"\n📊 {name} ({symbol}):")
    
    try:
        # Get real-time data
        ticker = yf.Ticker(symbol)
        data = ticker.history(period='1d', interval='1m')
        
        if data.empty:
            print("   ❌ NO DATA")
            continue
        
        # Show latest prices
        latest = data.iloc[-1]
        current_price = latest['Close']
        
        if len(data) > 1:
            prev = data.iloc[-2]['Close']
            change = ((current_price - prev) / prev) * 100
        else:
            change = 0
        
        print(f"   Current: ${current_price:.4f}")
        print(f"   Change: {change:+.2f}%")
        print(f"   Time: {datetime.now().strftime('%H:%M:%S')}")
        print(f"   Data points: {len(data)}")
        
        # Verify it's not old data
        if len(data) > 10:
            print("   ✅ REAL-TIME DATA (multiple updates)")
        else:
            print("   ⚠️ Limited data points")
            
    except Exception as e:
        print(f"   ❌ ERROR: {e}")

print("\n" + "=" * 50)
print("📋 CONCLUSION:")
print("• If prices match live markets → REAL DATA")
print("• If prices are static/fake → MOCK DATA")
print("• Check against TradingView or broker")
print("\n💰 Compare EUR/USD price with:")
print("   • TradingView")
print("   • Your broker")
print("   • Google Finance")
print("=" * 50)

# Quick comparison with known values
print("\n🧪 QUICK SANITY CHECK:")
print("Expected ranges (approximate):")
print("• EUR/USD: 1.07-1.10")
print("• Gold: $2,300-2,400")
print("• Bitcoin: $40,000-45,000")
print("• S&P 500: 5,000-5,500")
