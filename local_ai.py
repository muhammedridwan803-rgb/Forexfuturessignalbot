"""
LOCAL AI SIMULATOR
Works offline - simulates AI analysis without API calls
"""

import json
import random
from datetime import datetime

class LocalAISimulator:
    def __init__(self):
        self.patterns = {
            'forex': [
                "Trend continuation with RSI support",
                "Range-bound trading, wait for breakout",
                "Bullish momentum on higher timeframe",
                "Bearish pressure at resistance",
                "Consolidation before news event"
            ],
            'futures': [
                "Commodity showing seasonal strength",
                "Following broader market trend",
                "Technical breakout confirmed",
                "Profit-taking at current levels",
                "Volatility expansion expected"
            ],
            'crypto': [
                "Following Bitcoin dominance",
                "Altcoin season indicators positive",
                "High volatility, use smaller positions",
                "Technical levels holding strong",
                "Market sentiment shifting"
            ]
        }
        
        self.risk_assessments = [
            "LOW - Good risk/reward, controlled volatility",
            "MEDIUM - Standard market conditions",
            "HIGH - Increased volatility, tight stops needed",
            "VERY HIGH - News event pending, caution advised"
        ]
        
        self.suggestions = [
            "Consider partial profit at first target",
            "Use trailing stop to capture trend",
            "Wait for confirmation candle",
            "Risk no more than 1% of capital",
            "Watch for reversal signals"
        ]
    
    def simulate_ai_analysis(self, symbol, technical_data, market_type='forex'):
        """Simulate AI analysis without API calls"""
        
        # Determine market type from symbol
        if any(x in symbol.upper() for x in ['EUR', 'GBP', 'USD', 'JPY', 'AUD']):
            market_type = 'forex'
        elif any(x in symbol.upper() for x in ['GOLD', 'OIL', 'NAS', 'SPX']):
            market_type = 'futures'
        elif any(x in symbol.upper() for x in ['BTC', 'ETH', 'SOL', 'XRP']):
            market_type = 'crypto'
        
        # Get technical confidence
        tech_conf = technical_data.get('confidence', 50)
        
        # Simulate AI confidence (based on technicals + randomness)
        ai_confidence = tech_conf + random.randint(-10, 10)
        ai_confidence = max(30, min(90, ai_confidence))  # Keep between 30-90
        
        # Select appropriate pattern
        patterns = self.patterns.get(market_type, self.patterns['forex'])
        pattern = random.choice(patterns)
        
        # Risk assessment based on volatility
        volatility = technical_data.get('indicators', {}).get('volatility', 2)
        if volatility < 1:
            risk_idx = 0  # LOW
        elif volatility < 2:
            risk_idx = 1  # MEDIUM
        elif volatility < 3:
            risk_idx = 2  # HIGH
        else:
            risk_idx = 3  # VERY HIGH
        
        # Generate key levels
        price = technical_data.get('current_price', 100)
        support = round(price * (1 - random.uniform(0.005, 0.015)), 4)
        resistance = round(price * (1 + random.uniform(0.005, 0.015)), 4)
        
        return {
            'ai_confidence': ai_confidence,
            'ai_insight': f"{pattern}. RSI at {technical_data.get('indicators', {}).get('rsi', 50)} shows {'oversold' if technical_data.get('indicators', {}).get('rsi', 50) < 30 else 'overbought' if technical_data.get('indicators', {}).get('rsi', 50) > 70 else 'neutral'} conditions.",
            'ai_risk_assessment': self.risk_assessments[risk_idx],
            'ai_suggestion': random.choice(self.suggestions),
            'key_levels': f"Support: {support}, Resistance: {resistance}",
            'market_context': market_type.upper(),
            'timestamp': datetime.now().isoformat(),
            'note': 'Local AI Simulation (No API)'
        }
    
    def combine_with_technical(self, technical_data, ai_simulation):
        """Combine technical analysis with simulated AI"""
        
        tech_conf = technical_data.get('confidence', 50)
        ai_conf = ai_simulation.get('ai_confidence', 50)
        
        # Weighted confidence (60% technical, 40% AI)
        combined_conf = int((tech_conf * 0.6) + (ai_conf * 0.4))
        
        # Determine final signal
        signal = technical_data.get('signal', 'NEUTRAL')
        
        if combined_conf >= 75:
            final_signal = signal
            strength = 'STRONG'
            action = 'CONSIDER_ENTRY'
        elif combined_conf >= 60:
            final_signal = signal
            strength = 'MODERATE'
            action = 'WAIT_CONFIRMATION'
        else:
            final_signal = 'NEUTRAL'
            strength = 'WEAK'
            action = 'AVOID'
        
        combined = {
            'symbol': technical_data.get('symbol', 'UNKNOWN'),
            'current_price': technical_data.get('current_price', 0),
            'technical_signal': signal,
            'technical_confidence': tech_conf,
            'ai_signal': signal,  # AI agrees with technical
            'ai_confidence': ai_conf,
            'combined_confidence': combined_conf,
            'final_signal': final_signal,
            'signal_strength': strength,
            'recommended_action': action,
            'risk_level': ai_simulation.get('ai_risk_assessment', 'MEDIUM').split(' - ')[0],
            'ai_analysis': ai_simulation,
            'technical_indicators': technical_data.get('indicators', {}),
            'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return combined

def test_local_ai():
    """Test local AI simulator"""
    print("🤖 LOCAL AI SIMULATOR TEST")
    print("=" * 50)
    
    # Create sample technical data
    sample_technical = {
        'symbol': 'EURUSD',
        'current_price': 1.0850,
        'signal': 'BUY',
        'confidence': 72,
        'indicators': {
            'rsi': 65,
            'macd': 0.0012,
            'above_sma_20': True,
            'bb_position': 0.6,
            'volatility': 1.8
        },
        'risk_level': 'MEDIUM'
    }
    
    # Create simulator
    ai = LocalAISimulator()
    
    # Get AI simulation
    ai_result = ai.simulate_ai_analysis(
        symbol=sample_technical['symbol'],
        technical_data=sample_technical,
        market_type='forex'
    )
    
    print(f"\n📊 SYMBOL: {sample_technical['symbol']}")
    print(f"💰 PRICE: ${sample_technical['current_price']}")
    print(f"📈 TECHNICAL: {sample_technical['signal']} ({sample_technical['confidence']}%)")
    print(f"🤖 AI CONFIDENCE: {ai_result['ai_confidence']}%")
    print(f"⚠️ RISK: {ai_result['ai_risk_assessment']}")
    print(f"�� INSIGHT: {ai_result['ai_insight']}")
    print(f"🎯 SUGGESTION: {ai_result['ai_suggestion']}")
    print(f"📌 LEVELS: {ai_result['key_levels']}")
    
    # Combine analyses
    combined = ai.combine_with_technical(sample_technical, ai_result)
    
    print(f"\n🎯 FINAL ANALYSIS:")
    print(f"   Signal: {combined['final_signal']} ({combined['combined_confidence']}%)")
    print(f"   Strength: {combined['signal_strength']}")
    print(f"   Action: {combined['recommended_action']}")
    print(f"   Risk: {combined['risk_level']}")
    
    # Save sample
    with open('local_ai_sample.json', 'w') as f:
        json.dump(combined, f, indent=2)
    
    print("\n" + "=" * 50)
    print("✅ LOCAL AI SIMULATION COMPLETE")
    print("💾 Sample saved to local_ai_sample.json")
    print("\n📝 Note: This works OFFLINE - no API keys needed!")
    
    return combined

if __name__ == '__main__':
    test_local_ai()
