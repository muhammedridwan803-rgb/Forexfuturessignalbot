"""
PHASE 3: PROFESSIONAL-GRADE INDICATORS
Multiple timeframe + Multiple indicators for high confidence
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime

print("🤖 PHASE 3: PROFESSIONAL INDICATORS")
print("=" * 50)

FOREX_PAIRS = {
    'EURUSD': 'EURUSD=X',
    'GBPUSD': 'GBPUSD=X', 
    'USDJPY': 'JPY=X',
    'AUDUSD': 'AUDUSD=X',
    'USDCAD': 'CAD=X'
}

class ProfessionalAnalyzer:
    def __init__(self):
        self.results = []
    
    def calculate_multiple_rsi(self, data, periods=[7, 14, 21]):
        """Calculate RSI on multiple periods"""
        rsis = {}
        for period in periods:
            delta = data.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            rsis[f'rsi_{period}'] = rsi.iloc[-1] if not pd.isna(rsi.iloc[-1]) else 50
        return rsis
    
    def calculate_macd(self, data):
        """Calculate MACD (Moving Average Convergence Divergence)"""
        exp1 = data.ewm(span=12, adjust=False).mean()
        exp2 = data.ewm(span=26, adjust=False).mean()
        macd = exp1 - exp2
        signal = macd.ewm(span=9, adjust=False).mean()
        histogram = macd - signal
        
        return {
            'macd': macd.iloc[-1] if not pd.isna(macd.iloc[-1]) else 0,
            'signal': signal.iloc[-1] if not pd.isna(signal.iloc[-1]) else 0,
            'histogram': histogram.iloc[-1] if not pd.isna(histogram.iloc[-1]) else 0,
            'bullish': histogram.iloc[-1] > 0
        }
    
    def calculate_bollinger_bands(self, data, period=20):
        """Calculate Bollinger Bands"""
        sma = data.rolling(window=period).mean()
        std = data.rolling(window=period).std()
        
        upper = sma + (std * 2)
        lower = sma - (std * 2)
        
        current_price = data.iloc[-1]
        bb_position = (current_price - lower.iloc[-1]) / (upper.iloc[-1] - lower.iloc[-1])
        
        return {
            'upper': upper.iloc[-1] if not pd.isna(upper.iloc[-1]) else current_price,
            'middle': sma.iloc[-1] if not pd.isna(sma.iloc[-1]) else current_price,
            'lower': lower.iloc[-1] if not pd.isna(lower.iloc[-1]) else current_price,
            'position': bb_position if not pd.isna(bb_position) else 0.5,
            'width': (upper.iloc[-1] - lower.iloc[-1]) / sma.iloc[-1] if not pd.isna(sma.iloc[-1]) else 0
        }
    
    def calculate_support_resistance(self, data, lookback=50):
        """Identify support and resistance levels"""
        if len(data) < lookback:
            return {'support': data.min(), 'resistance': data.max()}
        
        recent = data.tail(lookback)
        
        # Simple method: recent highs and lows
        resistance = recent.max()
        support = recent.min()
        
        # Secondary levels
        recent_sorted = recent.sort_values()
        secondary_resistance = recent_sorted.iloc[-int(lookback*0.2)]  # Top 20%
        secondary_support = recent_sorted.iloc[int(lookback*0.2)]      # Bottom 20%
        
        return {
            'primary_support': support,
            'primary_resistance': resistance,
            'secondary_support': secondary_support,
            'secondary_resistance': secondary_resistance
        }
    
    def analyze_timeframes(self, symbol, yf_symbol):
        """Analyze multiple timeframes for higher confidence"""
        timeframes = {
            '15m': {'period': '2d', 'interval': '15m'},
            '1h': {'period': '5d', 'interval': '1h'},
            '4h': {'period': '15d', 'interval': '4h'}
        }
        
        tf_analysis = {}
        
        for tf_name, tf_params in timeframes.items():
            try:
                ticker = yf.Ticker(yf_symbol)
                data = ticker.history(period=tf_params['period'], interval=tf_params['interval'])
                
                if len(data) < 30:
                    continue
                
                closes = data['Close']
                
                # Calculate all indicators for this timeframe
                rsis = self.calculate_multiple_rsi(closes)
                macd = self.calculate_macd(closes)
                bollinger = self.calculate_bollinger_bands(closes)
                sr = self.calculate_support_resistance(closes)
                
                current_price = closes.iloc[-1]
                
                # Determine signal for this timeframe
                signal = self.get_timeframe_signal(current_price, rsis, macd, bollinger, sr)
                
                tf_analysis[tf_name] = {
                    'price': current_price,
                    'signal': signal,
                    'rsi_14': rsis.get('rsi_14', 50),
                    'macd_bullish': macd['bullish'],
                    'bb_position': bollinger['position'],
                    'near_support': current_price <= sr['primary_support'] * 1.005,
                    'near_resistance': current_price >= sr['primary_resistance'] * 0.995
                }
                
            except Exception as e:
                print(f"      {tf_name} error: {e}")
                continue
        
        return tf_analysis
    
    def get_timeframe_signal(self, price, rsi, macd, bb, sr):
        """Determine signal for a single timeframe"""
        signals = []
        
        # RSI signals
        rsi_14 = rsi.get('rsi_14', 50)
        if rsi_14 < 30:
            signals.append('BUY_RSI_OVERSOLD')
        elif rsi_14 > 70:
            signals.append('SELL_RSI_OVERBOUGHT')
        
        # MACD signals
        if macd['bullish']:
            signals.append('BUY_MACD_BULLISH')
        else:
            signals.append('SELL_MACD_BEARISH')
        
        # Bollinger Bands signals
        if bb['position'] < 0.2:
            signals.append('BUY_BB_OVERSOLD')
        elif bb['position'] > 0.8:
            signals.append('SELL_BB_OVERBOUGHT')
        
        # Support/Resistance signals
        if price <= sr['primary_support'] * 1.005:
            signals.append('BUY_NEAR_SUPPORT')
        elif price >= sr['primary_resistance'] * 0.995:
            signals.append('SELL_NEAR_RESISTANCE')
        
        # Determine final signal
        buy_count = sum(1 for s in signals if 'BUY' in s)
        sell_count = sum(1 for s in signals if 'SELL' in s)
        
        if buy_count >= 2 and buy_count > sell_count:
            return 'BUY'
        elif sell_count >= 2 and sell_count > buy_count:
            return 'SELL'
        else:
            return 'NEUTRAL'
    
    def calculate_confidence(self, tf_analysis):
        """Calculate confidence score (0-100) based on multiple timeframe alignment"""
        if not tf_analysis:
            return 0
        
        signals = [tf['signal'] for tf in tf_analysis.values()]
        
        # Base confidence
        confidence = 50
        
        # Timeframe alignment bonus
        if len(set(signals)) == 1 and signals[0] != 'NEUTRAL':  # All timeframes agree
            confidence += 30
        
        # Multiple indicators bonus
        buy_signals = sum(1 for s in signals if s == 'BUY')
        sell_signals = sum(1 for s in signals if s == 'SELL')
        
        if buy_signals >= 2 or sell_signals >= 2:
            confidence += 20
        
        # RSI extreme bonus
        for tf_name, analysis in tf_analysis.items():
            rsi = analysis.get('rsi_14', 50)
            if rsi < 25 or rsi > 75:
                confidence += 5
        
        return min(95, confidence)  # Cap at 95%
    
    def analyze_pair(self, symbol, yf_symbol):
        """Complete professional analysis for one pair"""
        print(f"\n🔍 {symbol}:")
        
        # Analyze multiple timeframes
        tf_analysis = self.analyze_timeframes(symbol, yf_symbol)
        
        if not tf_analysis:
            print(f"  ❌ Could not analyze {symbol}")
            return None
        
        # Calculate overall signal
        signals = [tf['signal'] for tf in tf_analysis.values()]
        buy_count = signals.count('BUY')
        sell_count = signals.count('SELL')
        
        if buy_count > sell_count:
            overall_signal = 'BUY'
        elif sell_count > buy_count:
            overall_signal = 'SELL'
        else:
            overall_signal = 'NEUTRAL'
        
        # Calculate confidence
        confidence = self.calculate_confidence(tf_analysis)
        
        # Get current price from 1H timeframe
        current_price = tf_analysis.get('1h', {}).get('price', 0)
        
        # Show analysis
        print(f"  📊 Signal: {overall_signal}")
        print(f"  🎯 Confidence: {confidence}%")
        print(f"  💰 Price: ${current_price:.4f}")
        
        # Show timeframe signals
        for tf_name, analysis in tf_analysis.items():
            signal_emoji = '🟢' if analysis['signal'] == 'BUY' else '🔴' if analysis['signal'] == 'SELL' else '⚪'
            print(f"    {tf_name}: {signal_emoji} {analysis['signal']} (RSI: {analysis['rsi_14']:.1f})")
        
        result = {
            'symbol': symbol,
            'signal': overall_signal,
            'confidence': confidence,
            'price': current_price,
            'timeframe_analysis': tf_analysis,
            'analysis_time': datetime.now().isoformat()
        }
        
        self.results.append(result)
        return result

def main():
    """Main function"""
    print("Step 3: Professional Multi-Timeframe Analysis")
    print("=" * 50)
    print("Using: RSI(7,14,21) + MACD + Bollinger Bands + Support/Resistance")
    print("Timeframes: 15min, 1Hour, 4Hours")
    print("=" * 50)
    
    analyzer = ProfessionalAnalyzer()
    
    high_confidence_signals = []
    
    for symbol, yf_symbol in FOREX_PAIRS.items():
        result = analyzer.analyze_pair(symbol, yf_symbol)
        
        # Only consider high confidence signals
        if result and result['confidence'] >= 70 and result['signal'] != 'NEUTRAL':
            high_confidence_signals.append(result)
    
    print(f"\n{'='*50}")
    print(f"✅ PHASE 3 COMPLETE")
    print(f"📊 Results:")
    print(f"   Total pairs analyzed: {len(FOREX_PAIRS)}")
    print(f"   High-confidence signals (≥70%): {len(high_confidence_signals)}")
    
    if high_confidence_signals:
        print(f"\n🎯 HIGH-CONFIDENCE SIGNALS:")
        for signal in high_confidence_signals:
            emoji = '🟢' if signal['signal'] == 'BUY' else '🔴'
            print(f"   {emoji} {signal['symbol']}: {signal['signal']} ({signal['confidence']}%)")
    
    return analyzer.results

if __name__ == '__main__':
    results = main()
    
    # Save results
    if results:
        import json
        with open('phase3_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n💾 Results saved to phase3_results.json")
