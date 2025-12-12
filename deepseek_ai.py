"""
DEEPSEEK AI INTEGRATION
Free API, no installation needed
"""

import json
import requests
from datetime import datetime

class DeepSeekAI:
    def __init__(self, api_key=None):
        # DeepSeek API endpoint (FREE!)
        self.api_url = "https://api.deepseek.com/chat/completions"
        self.api_key = api_key
        
        # Check if we have API key
        if self.api_key and self.api_key not in ['your_deepseek_api_key_here', '']:
            self.available = True
            print("✅ DeepSeek AI: ENABLED")
        else:
            self.available = False
            print("⚠️ DeepSeek AI: DISABLED (Set DEEPSEEK_API_KEY in .env)")
            # Fallback to local simulation
            from local_ai import LocalAISimulator
            self.fallback = LocalAISimulator()
    
    def analyze_with_deepseek(self, symbol, technical_data, market_context=""):
        """Analyze with DeepSeek AI"""
        if not self.available:
            return self.fallback.simulate_ai_analysis(symbol, technical_data)
        
        # Prepare the prompt
        prompt = self.create_trading_prompt(symbol, technical_data, market_context)
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": "deepseek-chat",  # Free model
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a professional trading analyst. Be concise, practical, and focus on risk management."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.3,
                "max_tokens": 500,
                "stream": False
            }
            
            response = requests.post(self.api_url, headers=headers, json=data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                ai_text = result['choices'][0]['message']['content']
                
                # Parse the response
                return self.parse_ai_response(ai_text, technical_data)
            else:
                print(f"❌ DeepSeek API Error {response.status_code}: {response.text[:100]}")
                return None
                
        except requests.exceptions.Timeout:
            print("❌ DeepSeek API timeout")
            return None
        except Exception as e:
            print(f"❌ DeepSeek error: {str(e)[:100]}")
            return None
    
    def create_trading_prompt(self, symbol, technical_data, market_context):
        """Create optimized prompt for trading analysis"""
        return f"""Analyze this trading setup and provide concise, actionable insights:

TRADE SETUP:
- Symbol: {symbol}
- Current Price: {technical_data.get('current_price', 'N/A')}
- Technical Signal: {technical_data.get('signal', 'NEUTRAL')}
- Confidence: {technical_data.get('confidence', 50)}%
- RSI: {technical_data.get('indicators', {}).get('rsi', 'N/A')}
- Volatility: {technical_data.get('indicators', {}).get('volatility', 'N/A')}%
- Market Context: {market_context or 'Regular trading session'}

Provide analysis in this exact JSON format:
{{
    "ai_confidence": "number between 0-100",
    "risk_assessment": "LOW, MEDIUM, or HIGH",
    "technical_assessment": "2-3 sentence analysis of the setup",
    "trading_suggestion": "One clear trading recommendation",
    "key_levels": "Important support/resistance levels",
    "risk_management": "Brief risk management advice"
}}

Focus on:
1. Is the technical signal reliable?
2. What's the risk/reward potential?
3. What should trader watch out for?
4. Specific price levels to monitor"""
    
    def parse_ai_response(self, text, technical_data):
        """Parse DeepSeek response into structured data"""
        try:
            # Try to extract JSON from response
            import re
            
            # Look for JSON pattern
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            
            if json_match:
                ai_data = json.loads(json_match.group())
            else:
                # If no JSON found, create structured response from text
                ai_data = {
                    "ai_confidence": technical_data.get('confidence', 50),
                    "risk_assessment": "MEDIUM",
                    "technical_assessment": text[:200] + "..." if len(text) > 200 else text,
                    "trading_suggestion": "Verify with additional confirmation",
                    "key_levels": "Watch current price action",
                    "risk_management": "Use appropriate position sizing"
                }
            
            # Ensure all fields exist with defaults
            defaults = {
                "ai_confidence": technical_data.get('confidence', 50),
                "risk_assessment": "MEDIUM",
                "technical_assessment": "Analysis provided",
                "trading_suggestion": "Consider technical confirmation",
                "key_levels": "Monitor price action",
                "risk_management": "Manage risk appropriately"
            }
            
            for key, default in defaults.items():
                if key not in ai_data or not ai_data[key]:
                    ai_data[key] = default
            
            # Convert confidence to int if it's a string
            if isinstance(ai_data.get("ai_confidence"), str):
                try:
                    ai_data["ai_confidence"] = int(ai_data["ai_confidence"])
                except:
                    ai_data["ai_confidence"] = technical_data.get('confidence', 50)
            
            ai_data["source"] = "DeepSeek AI"
            ai_data["timestamp"] = datetime.now().isoformat()
            
            return ai_data
            
        except Exception as e:
            print(f"❌ Failed to parse AI response: {e}")
            # Return fallback analysis
            return {
                "ai_confidence": technical_data.get('confidence', 50),
                "risk_assessment": "MEDIUM",
                "technical_assessment": "AI analysis completed",
                "trading_suggestion": "Verify with additional indicators",
                "key_levels": "Current price levels",
                "risk_management": "Use 1-2% risk per trade",
                "source": "DeepSeek (Parsing Failed)",
                "timestamp": datetime.now().isoformat()
            }
    
    def combine_analyses(self, technical_data, ai_data):
        """Combine technical and AI analysis"""
        
        tech_conf = technical_data.get('confidence', 50)
        ai_conf = ai_data.get('ai_confidence', 50)
        
        # Weighted average (can adjust weights)
        combined_conf = int((tech_conf * 0.6) + (ai_conf * 0.4))
        
        # Determine final signal strength
        if combined_conf >= 75:
            strength = "STRONG"
            action = "CONSIDER_ENTRY"
        elif combined_conf >= 60:
            strength = "MODERATE"
            action = "WAIT_CONFIRMATION"
        else:
            strength = "WEAK"
            action = "AVOID"
        
        # Use AI risk assessment if available
        risk_level = ai_data.get('risk_assessment', 'MEDIUM')
        
        combined = {
            "symbol": technical_data.get('symbol', 'UNKNOWN'),
            "price": technical_data.get('current_price', 0),
            "technical_signal": technical_data.get('signal', 'NEUTRAL'),
            "technical_confidence": tech_conf,
            "ai_confidence": ai_conf,
            "combined_confidence": combined_conf,
            "final_signal": technical_data.get('signal', 'NEUTRAL') if combined_conf >= 60 else "NEUTRAL",
            "signal_strength": strength,
            "recommended_action": action,
            "risk_level": risk_level,
            "ai_analysis": ai_data,
            "technical_indicators": technical_data.get('indicators', {}),
            "analysis_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return combined
    
    def get_analysis(self, symbol, technical_data, market_context=""):
        """Get AI analysis (DeepSeek or fallback)"""
        if self.available:
            print("🤖 Analyzing with DeepSeek AI...")
            ai_result = self.analyze_with_deepseek(symbol, technical_data, market_context)
        else:
            print("🤖 Using local simulation...")
            ai_result = self.fallback.simulate_ai_analysis(symbol, technical_data)
            ai_result["source"] = "Local Simulation"
        
        if ai_result:
            return self.combine_analyses(technical_data, ai_result)
        else:
            # If DeepSeek failed, use technical only
            return {
                "symbol": symbol,
                "price": technical_data.get('current_price', 0),
                "final_signal": technical_data.get('signal', 'NEUTRAL'),
                "combined_confidence": technical_data.get('confidence', 50),
                "signal_strength": "TECHNICAL_ONLY",
                "recommended_action": "VERIFY_MANUALLY",
                "risk_level": technical_data.get('risk_level', 'MEDIUM'),
                "ai_analysis": {"source": "Analysis Failed"},
                "technical_indicators": technical_data.get('indicators', {})
            }

def test_deepseek_ai():
    """Test DeepSeek AI integration"""
    print("🤖 DEEPSEEK AI INTEGRATION TEST")
    print("=" * 50)
    
    # Sample technical data
    sample_tech = {
        'symbol': 'EURUSD',
        'current_price': 1.0850,
        'signal': 'BUY',
        'confidence': 78,
        'indicators': {
            'rsi': 62,
            'macd': 0.0015,
            'above_sma_20': True,
            'volatility': 1.5
        },
        'risk_level': 'MEDIUM'
    }
    
    # Try to get API key from environment
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('DEEPSEEK_API_KEY')
    
    # Create DeepSeek AI instance
    ai = DeepSeekAI(api_key=api_key)
    
    print(f"\n📊 Analyzing {sample_tech['symbol']}...")
    
    # Get analysis
    result = ai.get_analysis(
        symbol=sample_tech['symbol'],
        technical_data=sample_tech,
        market_context="London session, moderate volatility"
    )
    
    print(f"\n✅ Analysis Complete!")
    print(f"🤖 Source: {result.get('ai_analysis', {}).get('source', 'Unknown')}")
    print(f"💰 Price: ${result.get('price', 'N/A')}")
    print(f"📈 Signal: {result.get('final_signal', 'N/A')}")
    print(f"🎯 Confidence: {result.get('combined_confidence', 'N/A')}%")
    print(f"⚡ Strength: {result.get('signal_strength', 'N/A')}")
    print(f"⚠️ Risk: {result.get('risk_level', 'N/A')}")
    print(f"�� Action: {result.get('recommended_action', 'N/A')}")
    
    # Show AI insights if available
    ai_analysis = result.get('ai_analysis', {})
    if ai_analysis:
        print(f"\n💡 AI Insights:")
        print(f"   Assessment: {ai_analysis.get('technical_assessment', 'N/A')[:100]}...")
        print(f"   Suggestion: {ai_analysis.get('trading_suggestion', 'N/A')}")
        print(f"   Key Levels: {ai_analysis.get('key_levels', 'N/A')}")
        print(f"   Risk Advice: {ai_analysis.get('risk_management', 'N/A')}")
    
    # Save result
    with open('deepseek_analysis.json', 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"\n💾 Saved to deepseek_analysis.json")
    
    # Show setup instructions if API key not found
    if not api_key or api_key in ['', 'your_deepseek_api_key_here']:
        print("\n" + "=" * 50)
        print("📋 HOW TO GET DEEPSEEK API KEY (FREE):")
        print("1. Go to: https://platform.deepseek.com/api_keys")
        print("2. Sign up/log in (free account)")
        print("3. Click 'Create API Key'")
        print("4. Copy the key (starts with 'sk-')")
        print("5. Add to .env: DEEPSEEK_API_KEY=your_key_here")
        print("\n💰 DEEPSEEK IS FREE with generous limits!")
    
    return result

if __name__ == '__main__':
    result = test_deepseek_ai()
    
    print("\n" + "=" * 50)
    if result.get('ai_analysis', {}).get('source') == 'DeepSeek AI':
        print("✅ DEEPSEEK AI INTEGRATION SUCCESSFUL!")
    else:
        print("⚠️ Using fallback simulation")
        print("💡 For real AI analysis, add DEEPSEEK_API_KEY to .env")
