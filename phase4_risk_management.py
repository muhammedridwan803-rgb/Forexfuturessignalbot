"""
PHASE 4: RISK MANAGEMENT & SIGNAL FORMATTING
Add stop loss, take profit, position sizing
"""

import json
import math
from datetime import datetime

print("🤖 PHASE 4: RISK MANAGEMENT")
print("=" * 50)

# Load Phase 3 results
try:
    with open('phase3_results.json', 'r') as f:
        results = json.load(f)
    print(f"✅ Loaded {len(results)} signals from Phase 3")
except:
    print("❌ No Phase 3 results found. Running dummy data...")
    results = [
        {
            'symbol': 'GBPUSD',
            'signal': 'BUY',
            'confidence': 75,
            'price': 1.2650
        },
        {
            'symbol': 'USDCAD', 
            'signal': 'BUY',
            'confidence': 70,
            'price': 1.3766
        }
    ]

class RiskManager:
    def __init__(self):
        self.atr_period = 14  # Average True Range period
        
    def calculate_stop_loss(self, signal, current_price, volatility=0.001):
        """Calculate smart stop loss based on volatility"""
        # For Forex, typical stop: 20-50 pips
        # 1 pip = 0.0001 for most pairs
        base_stop_pips = 30  # Base 30 pips
        
        # Adjust based on confidence
        confidence = signal.get('confidence', 50)
        if confidence >= 80:
            stop_pips = base_stop_pips * 0.8  # Tighter stop for high confidence
        elif confidence >= 70:
            stop_pips = base_stop_pips  # Normal stop
        else:
            stop_pips = base_stop_pips * 1.2  # Wider stop for lower confidence
        
        # Convert pips to price
        pip_value = 0.0001
        
        if signal['signal'] == 'BUY':
            stop_loss = current_price - (stop_pips * pip_value)
        else:  # SELL
            stop_loss = current_price + (stop_pips * pip_value)
        
        return round(stop_loss, 4), stop_pips
    
    def calculate_take_profit(self, entry, stop_loss, signal_type, risk_reward_ratio=2.0):
        """Calculate take profit levels with risk:reward ratio"""
        risk = abs(entry - stop_loss)
        reward = risk * risk_reward_ratio
        
        if signal_type == 'BUY':
            tp1 = entry + (reward * 0.7)  # First target: 70% of full reward
            tp2 = entry + reward          # Second target: Full reward
            tp3 = entry + (reward * 1.5)  # Third target: Extended
        else:  # SELL
            tp1 = entry - (reward * 0.7)
            tp2 = entry - reward
            tp3 = entry - (reward * 1.5)
        
        return [round(tp1, 4), round(tp2, 4), round(tp3, 4)]
    
    def calculate_position_size(self, account_size=10000, risk_percent=1.0, 
                              pips_risk=30, symbol='EURUSD'):
        """Calculate position size for different account sizes"""
        # 1 pip value for standard lot = $10 (for USD quote currency)
        pip_value_per_lot = 10
        
        risk_amount = account_size * (risk_percent / 100)
        position_size = risk_amount / (pips_risk * pip_value_per_lot)
        
        return {
            'account_size': account_size,
            'risk_percent': risk_percent,
            'risk_amount': round(risk_amount, 2),
            'pips_risk': pips_risk,
            'position_lots': round(position_size, 3),
            'position_units': int(position_size * 100000)  # 1 lot = 100,000 units
        }
    
    def calculate_risk_reward(self, entry, stop_loss, take_profit):
        """Calculate risk/reward ratio"""
        risk = abs(entry - stop_loss)
        reward = abs(take_profit[1] - entry)  # Use second TP for RR calculation
        
        if risk > 0:
            return round(reward / risk, 2)
        return 0
    
    def enhance_signal(self, signal):
        """Add complete risk management to signal"""
        current_price = signal.get('price', 0)
        signal_type = signal.get('signal', 'NEUTRAL')
        
        if signal_type == 'NEUTRAL' or current_price == 0:
            return None
        
        # Calculate stop loss
        stop_loss, stop_pips = self.calculate_stop_loss(signal, current_price)
        
        # Calculate take profit levels
        take_profit = self.calculate_take_profit(current_price, stop_loss, signal_type)
        
        # Calculate risk/reward
        risk_reward = self.calculate_risk_reward(current_price, stop_loss, take_profit)
        
        # Position sizing for different account sizes
        position_sizes = {}
        for account_size in [1000, 5000, 10000, 25000]:
            position_sizes[f"${account_size}"] = self.calculate_position_size(
                account_size=account_size,
                pips_risk=stop_pips,
                symbol=signal['symbol']
            )
        
        enhanced = {
            'symbol': signal['symbol'],
            'signal': signal_type,
            'entry_price': current_price,
            'stop_loss': stop_loss,
            'stop_pips': stop_pips,
            'take_profit': take_profit,
            'risk_reward_ratio': risk_reward,
            'confidence': signal.get('confidence', 50),
            'position_sizes': position_sizes,
            'analysis': self.get_trade_analysis(signal, risk_reward),
            'timestamp': datetime.now().isoformat()
        }
        
        return enhanced
    
    def get_trade_analysis(self, signal, risk_reward):
        """Generate trade analysis text"""
        confidence = signal.get('confidence', 50)
        
        if confidence >= 80:
            quality = "⭐️⭐️⭐️ EXCELLENT"
            recommendation = "Strong entry opportunity"
        elif confidence >= 70:
            quality = "⭐️⭐️ GOOD" 
            recommendation = "Good trading opportunity"
        elif confidence >= 60:
            quality = "⭐️ FAIR"
            recommendation = "Consider with caution"
        else:
            quality = "⚠️ WEAK"
            recommendation = "Wait for better setup"
        
        if risk_reward >= 2.0:
            rr_rating = "✅ Excellent (1:2+)"
        elif risk_reward >= 1.5:
            rr_rating = "👍 Good (1:1.5+)"
        elif risk_reward >= 1.0:
            rr_rating = "⚠️ Minimum (1:1)"
        else:
            rr_rating = "❌ Poor (<1:1)"
        
        return {
            'quality': quality,
            'recommendation': recommendation,
            'risk_reward_rating': rr_rating,
            'notes': 'Always use stop loss. Consider partial profits at TP1.'
        }

def format_signal_for_telegram(signal):
    """Format enhanced signal for Telegram posting"""
    emoji = '🟢' if signal['signal'] == 'BUY' else '🔴'
    confidence_emoji = '✅' if signal['confidence'] >= 70 else '⚠️' if signal['confidence'] >= 60 else '❌'
    
    message = f"{emoji} **PRO SIGNAL** {emoji}\n"
    message += "─" * 35 + "\n"
    message += f"**{signal['symbol']} {signal['signal']}**\n\n"
    
    # Prices
    message += f"📍 **Entry:** `{signal['entry_price']}`\n"
    message += f"�� **Stop Loss:** `{signal['stop_loss']}` ({signal['stop_pips']} pips)\n"
    
    # Take Profit levels
    tp = signal['take_profit']
    for i, price in enumerate(tp, 1):
        message += f"🎯 **TP{i}:** `{price}`\n"
    
    # Analysis
    message += f"\n📊 **ANALYSIS:**\n"
    message += f"• Confidence: {signal['confidence']}% {confidence_emoji}\n"
    message += f"• Risk/Reward: 1:{signal['risk_reward_ratio']:.1f}\n"
    message += f"• Quality: {signal['analysis']['quality']}\n"
    message += f"• RR Rating: {signal['analysis']['risk_reward_rating']}\n"
    
    # Position Sizing (show for $10K account)
    tenk_size = signal['position_sizes'].get('$10000', {})
    if tenk_size:
        message += f"\n💰 **POSITION ($10K, 1% risk):**\n"
        message += f"• Risk Amount: ${tenk_size['risk_amount']}\n"
        message += f"• Position: {tenk_size['position_lots']} lots\n"
    
    # Recommendations
    message += f"\n💡 **RECOMMENDATION:**\n"
    message += f"{signal['analysis']['recommendation']}\n"
    message += f"{signal['analysis']['notes']}\n"
    
    # Footer
    message += f"\n⏰ **Time:** {datetime.now().strftime('%H:%M %d/%m')}"
    message += f"\n📡 **Source:** Professional Scanner"
    
    # Tags
    message += f"\n\n#FOREX #{signal['symbol'].replace('/', '_')}"
    message += f" #{signal['signal']} #TRADE"
    
    return message

def main():
    """Main function"""
    print("Step 4: Adding Complete Risk Management")
    print("=" * 50)
    
    risk_manager = RiskManager()
    
    print("\n🔧 Enhancing signals with risk management...")
    
    enhanced_signals = []
    
    for signal in results:
        if signal.get('signal') != 'NEUTRAL' and signal.get('confidence', 0) >= 60:
            enhanced = risk_manager.enhance_signal(signal)
            if enhanced:
                enhanced_signals.append(enhanced)
                
                print(f"\n📊 {enhanced['symbol']} {enhanced['signal']}:")
                print(f"   Entry: {enhanced['entry_price']}")
                print(f"   Stop: {enhanced['stop_loss']} ({enhanced['stop_pips']} pips)")
                print(f"   TP1: {enhanced['take_profit'][0]}, TP2: {enhanced['take_profit'][1]}")
                print(f"   R/R: 1:{enhanced['risk_reward_ratio']:.1f}")
                print(f"   Quality: {enhanced['analysis']['quality']}")
    
    print(f"\n{'='*50}")
    print(f"✅ PHASE 4 COMPLETE")
    print(f"📈 Enhanced signals: {len(enhanced_signals)}")
    
    if enhanced_signals:
        print(f"\n🎯 READY-TO-TRADE SIGNALS:")
        for signal in enhanced_signals:
            emoji = '🟢' if signal['signal'] == 'BUY' else '��'
            print(f"   {emoji} {signal['symbol']}: {signal['signal']} "
                  f"(Conf: {signal['confidence']}%, R/R: 1:{signal['risk_reward_ratio']:.1f})")
        
        # Show Telegram format for first signal
        print(f"\n📱 TELEGRAM FORMAT (example):")
        telegram_msg = format_signal_for_telegram(enhanced_signals[0])
        print("-" * 40)
        print(telegram_msg)
        print("-" * 40)
        
        # Save enhanced signals
        with open('phase4_enhanced_signals.json', 'w') as f:
            json.dump(enhanced_signals, f, indent=2, default=str)
        print(f"\n💾 Saved to phase4_enhanced_signals.json")
        
        # Save Telegram message example
        with open('telegram_example.txt', 'w') as f:
            f.write(telegram_msg)
        print(f"💾 Telegram example saved to telegram_example.txt")
    
    return enhanced_signals

if __name__ == '__main__':
    main()
