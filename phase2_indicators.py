"""
PHASE 2: ADD BASIC INDICATORS
RSI and Simple Moving Average
"""

import yfinance as yf
import pandas as pd
from datetime import datetime

print("🤖 PHASE 2: BASIC INDICATORS")
print("=" * 50)

# Only these 5 pairs
FOREX_PAIRS = {
    'EURUSD': 'EURUSD=X',
    'GBPUSD': 'GBPUSD=X', 
    'USDJPY': 'JPY=X',
    'AUDUSD': 'AUDUSD=X',
    'USDCAD': 'CAD=X'
}

def calculate_rsi(data, period=14):
    """Calculate RSI - simplified"""
    if len(data) < period + 1:
        return 50
    
    delta = data.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi.iloc[-1] if not pd.isna(rsi.iloc[-1]) else 50

def calculate_sma(data, period=20):
    """Calculate Simple Moving Average"""
    if len(data) >= period:
        return data.rolling(window=period).mean().iloc[-1]
    return data.iloc[-1] if len(data) > 0 else 0

def analyze_pair(symbol, yf_symbol):
    """Analyze one pair with basic indicators"""
    try:
        print(f"  📈 {symbol}...", end="")
        
        # Get 1-hour data for better analysis
        ticker = yf.Ticker(yf_symbol)
        data = ticker.history(period='2d', interval='1h')
        
        if len(data) < 20:
            print(" ❌ Not enough data")
            return None
        
        current_price = data['Close'].iloc[-1]
        prev_price = data['Close'].iloc[-2] if len(data) > 1 else current_price
        
        # Calculate indicators
        rsi = calculate_rsi(data['Close'])
        sma_20 = calculate_sma(data['Close'], 20)
        
        # Determine simple signal
        signal = "NEUTRAL"
        if rsi < 30:
            signal = "BUY"
        elif rsi > 70:
            signal = "SELL"
        
        # Check if price above/below SMA
        above_sma = current_price > sma_20
        
        print(f" ${current_price:.4f}")
        print(f"     RSI: {rsi:.1f} | SMA20: ${sma_20:.4f}")
        print(f"     Signal: {signal} | Above SMA: {above_sma}")
        
        return {
            'symbol': symbol,
            'price': round(current_price, 4),
            'rsi': round(rsi, 1),
            'sma_20': round(sma_20, 4),
            'signal': signal,
            'above_sma': above_sma,
            'time': datetime.now().strftime('%H:%M')
        }
        
    except Exception as e:
        print(f" ❌ Error: {e}")
        return None

def main():
    """Main function for Phase 2"""
    print("Step 2: Adding RSI and Moving Average indicators")
    print("=" * 50)
    
    results = []
    
    for symbol, yf_symbol in FOREX_PAIRS.items():
        analysis = analyze_pair(symbol, yf_symbol)
        if analysis:
            results.append(analysis)
    
    print(f"\n✅ PHASE 2 COMPLETE:")
    print(f"   Analyzed {len(results)}/{len(FOREX_PAIRS)} pairs")
    
    # Show summary
    buy_signals = [r for r in results if r['signal'] == 'BUY']
    sell_signals = [r for r in results if r['signal'] == 'SELL']
    
    print(f"   BUY signals: {len(buy_signals)}")
    print(f"   SELL signals: {len(sell_signals)}")
    print(f"   NEUTRAL: {len(results) - len(buy_signals) - len(sell_signals)}")
    
    return results

if __name__ == '__main__':
    main()
