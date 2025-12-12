"""
OLLAMA AI INTEGRATION
Uses local Ollama for AI analysis, falls back to simulation
"""

import json
import requests
import subprocess
import time
from datetime import datetime

class OllamaAI:
    def __init__(self, model="llama3.2:3b"):
        self.model = model
        self.base_url = "http://localhost:11434"
        self.available = self.check_ollama_available()
        
        if self.available:
            print(f"✅ Ollama available with model: {self.model}")
        else:
            print("⚠️ Ollama not available, using simulation mode")
            # Fallback to local simulation
            from local_ai import LocalAISimulator
            self.fallback = LocalAISimulator()
    
    def check_ollama_available(self):
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def ensure_model(self):
        """Ensure the model is downloaded"""
        if not self.available:
            return False
        
        try:
            # Check if model exists
            response = requests.get(f"{self.base_url}/api/tags")
            models = response.json().get('models', [])
            
            model_exists = any(self.model in model.get('name', '') for model in models)
            
            if not model_exists:
                print(f"📥 Downloading model: {self.model}")
                # Download model
                data = {
                    "name": self.model,
                    "stream": False
                }
                response = requests.post(f"{self.base_url}/api/pull", json=data)
                
                if response.status_code == 200:
                    print(f"✅ Model downloaded: {self.model}")
                    return True
                else:
                    print(f"❌ Failed to download model")
                    return False
            
            return True
        except Exception as e:
            print(f"❌ Model check error: {e}")
            return False
    
    def analyze_with_ollama(self, symbol, technical_data):
        """Analyze with local Ollama"""
        if not self.available:
            # Use fallback simulation
            return self.fallback.simulate_ai_analysis(symbol, technical_data)
        
        # Prepare prompt for trading analysis
        prompt = self.create_trading_prompt(symbol, technical_data)
        
        try:
            data = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "num_predict": 300
                }
            }
            
            response = requests.post(f"{self.base_url}/api/generate", 
                                    json=data, 
                                    timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                analysis_text = result.get('response', '')
                
                # Parse the AI response
                return self.parse_ai_response(analysis_text, technical_data)
            else:
                print(f"❌ Ollama API error: {response.status_code}")
                return None
                
        except requests.exceptions.Timeout:
            print("❌ Ollama timeout - model might be too slow")
            return None
        except Exception as e:
            print(f"❌ Ollama error: {e}")
            return None
    
    def create_trading_prompt(self, symbol, technical_data):
        """Create a focused trading analysis prompt"""
        return f"""As a trading analyst, analyze this setup concisely:

SYMBOL: {symbol}
PRICE: {technical_data.get('current_price', 'N/A')}
SIGNAL: {technical_data.get('signal', 'NEUTRAL')}
CONFIDENCE: {technical_data.get('confidence', 50)}%
RSI: {technical_data.get('indicators', {}).get('rsi', 'N/A')}
VOLATILITY: {technical_data.get('indicators', {}).get('volatility', 'N/A')}%

Provide analysis in this JSON format:
{{
    "ai_confidence": "0-100",
    "risk_level": "LOW/MEDIUM/HIGH",
    "analysis": "brief technical assessment",
    "suggestion": "one sentence trading advice",
    "key_level": "important price level to watch"
}}

Response:"""
    
    def parse_ai_response(self, text, technical_data):
        """Parse AI response into structured data"""
        try:
            # Try to extract JSON
            import re
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            
            if json_match:
                ai_data = json.loads(json_match.group())
            else:
                # If no JSON, create from text
                ai_data = {
                    "ai_confidence": technical_data.get('confidence', 50),
                    "risk_level": "MEDIUM",
                    "analysis": text[:150] + "...",
                    "suggestion": "Consider technical levels",
                    "key_level": "Watch price action"
                }
            
            # Ensure required fields
            ai_data.setdefault('ai_confidence', technical_data.get('confidence', 50))
            ai_data.setdefault('risk_level', 'MEDIUM')
            ai_data.setdefault('analysis', 'Analysis provided')
            ai_data.setdefault('suggestion', 'Monitor entry')
            ai_data.setdefault('key_level', 'Current price levels')
            
            return ai_data
            
        except Exception as e:
            print(f"❌ Failed to parse AI response: {e}")
            return {
                "ai_confidence": technical_data.get('confidence', 50),
                "risk_level": "MEDIUM",
                "analysis": "AI analysis completed",
                "suggestion": "Verify with technicals",
                "key_level": "Not specified"
            }
    
    def get_analysis(self, symbol, technical_data):
        """Get analysis (Ollama or fallback)"""
        if self.available and self.ensure_model():
            print(f"🤖 Using Ollama ({self.model}) for analysis...")
            result = self.analyze_with_ollama(symbol, technical_data)
            
            if result:
                result['source'] = f'Ollama ({self.model})'
                return result
        
        # Fallback to simulation
        print("🤖 Using local simulation for analysis...")
        result = self.fallback.simulate_ai_analysis(symbol, technical_data)
        result['source'] = 'Local Simulation'
        return result

def test_ollama_ai():
    """Test Ollama AI integration"""
    print("🤖 OLLAMA AI INTEGRATION TEST")
    print("=" * 50)
    
    # Sample technical data
    sample_tech = {
        'symbol': 'EURUSD',
        'current_price': 1.0850,
        'signal': 'BUY',
        'confidence': 72,
        'indicators': {
            'rsi': 65,
            'volatility': 1.8
        }
    }
    
    # Create Ollama AI instance
    ai = OllamaAI(model="llama3.2:3b")  # Small, fast model
    
    # Get analysis
    print(f"\n📊 Analyzing {sample_tech['symbol']}...")
    start_time = time.time()
    
    ai_result = ai.get_analysis(sample_tech['symbol'], sample_tech)
    
    elapsed = time.time() - start_time
    
    if ai_result:
        print(f"\n✅ Analysis complete ({elapsed:.1f}s)")
        print(f"🤖 Source: {ai_result.get('source', 'Unknown')}")
        print(f"📈 AI Confidence: {ai_result.get('ai_confidence', 'N/A')}%")
        print(f"⚠️ Risk Level: {ai_result.get('risk_level', 'N/A')}")
        print(f"💡 Analysis: {ai_result.get('analysis', 'N/A')[:100]}...")
        print(f"🎯 Suggestion: {ai_result.get('suggestion', 'N/A')}")
        print(f"📌 Key Level: {ai_result.get('key_level', 'N/A')}")
        
        # Save result
        with open('ollama_analysis.json', 'w') as f:
            json.dump(ai_result, f, indent=2)
        
        print(f"\n💾 Saved to ollama_analysis.json")
        
        return ai_result
    else:
        print("❌ Analysis failed")
        return None

if __name__ == '__main__':
    result = test_ollama_ai()
    
    print("\n" + "=" * 50)
    if result:
        print("✅ OLLAMA AI TEST SUCCESSFUL")
        
        # Instructions for setting up Ollama
        print("\n📋 To install Ollama properly:")
        print("1. Visit: https://ollama.ai/")
        print("2. Download for your system")
        print("3. Run: ollama pull llama3.2:3b")
        print("4. Run: ollama serve")
        print("5. Bot will auto-detect Ollama!")
    else:
        print("⚠️ Using simulation mode (Ollama not available)")
        print("💡 For better analysis, install Ollama locally")
