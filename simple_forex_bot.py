"""
PHASE 1: SIMPLE FOREX BOT
Only 5 Forex pairs + 4 Synthetic indices
Step by step building
"""

import asyncio
import json
import time
from datetime import datetime
import yfinance as yf

print("🤖 PHASE 1: SIMPLE FOREX BOT")
print("=" * 50)
print("Step 1: Market Data Collection")
print("=" * 50)

# ONLY these pairs
FOREX_PAIRS = {
    'EURUSD': 'EURUSD=X',
    'GBPUSD': 'GBPUSD=X',
    'USDJPY': 'JPY=X',
    'AUDUSD': 'AUDUSD=X',
    'USDCAD': 'CAD=X'
}

SYNTHETIC_INDICES = {
    'DXY': 'DX-Y.NYB',      # Dollar Index
    'VIX': '^VIX',          # Volatility Index
    'GOLD': 'GC=F',         # Gold (as synthetic)
    'OIL': 'CL=F'           # Oil (as synthetic)
}

def get_price(symbol, yf_symbol):
    """Simple price fetch"""
    try:
        print(f"  📊 {symbol}...", end="")
        ticker = yf.Ticker(yf_symbol)
        data = ticker.history(period='1d', interval='1m')
        
        if data.empty:
            print(" ❌ No data")
            return None
        
        current = data['Close'].iloc[-1]
        prev = data['Close'].iloc[-2] if len(data) > 1 else current
        change = ((current - prev) / prev) * 100
        
        print(f" ${current:.4f} ({change:+.2f}%)")
        
        return {
            'symbol': symbol,
            'price': round(current, 4),
            'change': round(change, 2),
            'time': datetime.now().strftime('%H:%M')
        }
    except Exception as e:
        print(f" ❌ Error: {e}")
        return None

async def test_phase1():
    """Test Phase 1: Data collection"""
    print("\n📡 FETCHING FOREX DATA:")
    forex_data = []
    
    for symbol, yf_symbol in FOREX_PAIRS.items():
        data = get_price(symbol, yf_symbol)
        if data:
            forex_data.append(data)
    
    print("\n📡 FETCHING SYNTHETIC INDICES:")
    synthetic_data = []
    
    for symbol, yf_symbol in SYNTHETIC_INDICES.items():
        data = get_price(symbol, yf_symbol)
        if data:
            synthetic_data.append(data)
    
    print(f"\n✅ PHASE 1 COMPLETE:")
    print(f"   Forex pairs: {len(forex_data)}/{len(FOREX_PAIRS)}")
    print(f"   Synthetics: {len(synthetic_data)}/{len(SYNTHETIC_INDICES)}")
    
    # Save data
    all_data = {
        'forex': forex_data,
        'synthetics': synthetic_data,
        'timestamp': datetime.now().isoformat()
    }
    
    with open('phase1_data.json', 'w') as f:
        json.dump(all_data, f, indent=2)
    
    print("💾 Data saved to phase1_data.json")
    
    return all_data

if __name__ == '__main__':
    asyncio.run(test_phase1())
