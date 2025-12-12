"""
PROPER OPENROUTER IMPLEMENTATION
With better error handling and fallbacks
"""

import json
import os
import requests
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class OpenRouterAI:
    def __init__(self):
        self.api_key = os.getenv('OPENROUTER_API_KEY', '')
        self.base_url = "https://openrouter.ai/api/v1"
        
        # Check if API key is set
        if self.api_key and self.api_key not in ['', 'your_openrouter_api_key_here']:
            self.available = True
            print(f"✅ OpenRouter: ENABLED")
            print(f"   Key: {self.api_key[:10]}...")  # Show first 10 chars only
        else:
            self.available = False
            print("⚠️ OpenRouter: DISABLED")
            print("   Set OPENROUTER_API_KEY in .env")
            # Fallback
            from local_ai import LocalAISimulator
            self.fallback = LocalAISimulator()
    
    def test_connection(self):
        """Test if OpenRouter API is accessible"""
        if not self.available:
            return False
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Simple test request
            test_data = {
                "model": "mistralai/mixtral-8x7b-instruct",
                "messages": [{"role": "user", "content": "Hello"}],
                "max_tokens": 10
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=test_data,
                timeout=10
            )
            
            if response.status_code == 200:
                print("✅ OpenRouter API: ACCESSIBLE")
                return True
            else:
                print(f"❌ OpenRouter API Error: {response.status_code}")
                return False
                
        except requests.exceptions.ConnectionError:
            print("❌ OpenRouter: Connection failed (might be blocked)")
            return False
        except Exception as e:
            print(f"❌ OpenRouter test error: {e}")
            return False
    
    def analyze_trading(self, symbol, technical_data, market_context=""):
        """Analyze trading setup with OpenRouter"""
        if not self.available:
            print("   Using fallback simulation...")
            return self.fallback.simulate_ai_analysis(symbol, technical_data)
        
        # Create optimized prompt
        prompt = self.create_trading_prompt(symbol, technical_data, market_context)
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com",
                "X-Title": "Trading Signal Bot"
            }
            
            # Use a free model
            data = {
                "model": "mistralai/mixtral-8x7b-instruct",  # Free model
                "messages": [
                    {
                        "role": "system",
                        "content": """You are a professional trading analyst. 
                        Provide concise, practical trading analysis in JSON format.
                        Focus on risk management and actionable insights."""
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.3,
                "max_tokens": 400,
                "response_format": {"type": "json_object"}  # Ask for JSON response
            }
            
            print(f"   Sending request to OpenRouter...")
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            print(f"   Response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                ai_content = result['choices'][0]['message']['content']
                
                print(f"   Received {len(ai_content)} characters")
                
                # Parse JSON response
                return self.parse_response(ai_content, technical_data)
                
            elif response.status_code == 401:
                print("❌ OpenRouter: Invalid API key")
                return None
            elif response.status_code == 429:
                print("❌ OpenRouter: Rate limited")
                return None
            else:
                print(f"❌ OpenRouter error {response.status_code}: {response.text[:100]}")
                return None
                
        except requests.exceptions.Timeout:
            print("❌ OpenRouter: Request timeout")
            return None
        except requests.exceptions.ConnectionError:
            print("❌ OpenRouter: Connection failed")
            return None
        except Exception as e:
            print(f"❌ OpenRouter error: {str(e)[:100]}")
            return None
    
    def create_trading_prompt(self, symbol, technical_data, market_context):
        """Create focused trading prompt"""
        return f"""Provide trading analysis in JSON format for this setup:

{{
  "symbol": "{symbol}",
  "price": {technical_data.get('current_price', 0)},
  "signal": "{technical_data.get('signal', 'NEUTRAL')}",
  "confidence": {technical_data.get('confidence', 50)},
  "rsi": {technical_data.get('indicators', {}).get('rsi', 50)},
  "volatility": {technical_data.get('indicators', {}).get('volatility', 0)},
  "context": "{market_context}"
}}

Provide JSON response with these exact keys:
{{
  "ai_confidence": 0-100,
  "risk_level": "LOW/MEDIUM/HIGH",
  "analysis": "brief technical assessment",
  "suggestion": "one clear trading recommendation",
  "key_level": "important price level",
  "timeframe": "recommended timeframe"
}}"""
    
    def parse_response(self, content, technical_data):
        """Parse OpenRouter response"""
        try:
            # Clean the content
            content = content.strip()
            
            # Try to parse as JSON
            ai_data = json.loads(content)
            
            # Validate required fields
            required_fields = ['ai_confidence', 'risk_level', 'analysis', 'suggestion']
            for field in required_fields:
                if field not in ai_data:
                    ai_data[field] = "Not provided"
            
            # Ensure confidence is number
            if isinstance(ai_data.get('ai_confidence'), str):
                try:
                    ai_data['ai_confidence'] = int(ai_data['ai_confidence'])
                except:
                    ai_data['ai_confidence'] = technical_data.get('confidence', 50)
            
            ai_data['source'] = 'OpenRouter AI'
            ai_data['timestamp'] = datetime.now().isoformat()
            
            return ai_data
            
        except json.JSONDecodeError as e:
            print(f"❌ Failed to parse JSON: {e}")
            print(f"   Response: {content[:200]}...")
            
            # Extract data from text response
            return self.extract_from_text(content, technical_data)
        except Exception as e:
            print(f"❌ Parse error: {e}")
            return None
    
    def extract_from_text(self, text, technical_data):
        """Extract analysis from text response"""
        # Simple text extraction
        return {
            'ai_confidence': technical_data.get('confidence', 50),
            'risk_level': 'MEDIUM',
            'analysis': text[:200] + '...' if len(text) > 200 else text,
            'suggestion': 'Consider technical confirmation',
            'key_level': 'Current price levels',
            'timeframe': '1H-4H',
            'source': 'OpenRouter (text response)',
            'timestamp': datetime.now().isoformat()
        }
    
    def get_analysis(self, symbol, technical_data, market_context=""):
        """Get analysis from OpenRouter or fallback"""
        if self.available:
            print(f"🤖 Analyzing with OpenRouter...")
            ai_result = self.analyze_trading(symbol, technical_data, market_context)
            
            if ai_result:
                ai_result['source'] = 'OpenRouter AI'
                return ai_result
        
        # Fallback to simulation
        print(f"🤖 Using local simulation...")
        result = self.fallback.simulate_ai_analysis(symbol, technical_data)
        result['source'] = 'Local Simulation'
        return result

def test_openrouter():
    """Test OpenRouter integration"""
    print("🤖 OPENROUTER FINAL TEST")
    print("=" * 50)
    
    # Create instance
    ai = OpenRouterAI()
    
    # Test connection
    if ai.available:
        print("\n🔗 Testing OpenRouter connection...")
        connected = ai.test_connection()
        
        if not connected:
            print("⚠️ OpenRouter not accessible, using fallback")
    
    # Sample data
    sample_tech = {
        'symbol': 'EURUSD',
        'current_price': 1.0850,
        'signal': 'BUY',
        'confidence': 75,
        'indicators': {
            'rsi': 62,
            'volatility': 1.8
        },
        'risk_level': 'MEDIUM'
    }
    
    print(f"\n📊 Analyzing {sample_tech['symbol']}...")
    
    # Get analysis
    result = ai.get_analysis(
        symbol=sample_tech['symbol'],
        technical_data=sample_tech,
        market_context="Testing OpenRouter integration"
    )
    
    if result:
        print(f"\n✅ Analysis Complete!")
        print(f"🤖 Source: {result.get('source', 'Unknown')}")
        print(f"📈 AI Confidence: {result.get('ai_confidence', 'N/A')}%")
        print(f"⚠️ Risk Level: {result.get('risk_level', 'N/A')}")
        print(f"💡 Analysis: {result.get('analysis', 'N/A')[:100]}...")
        print(f"🎯 Suggestion: {result.get('suggestion', 'N/A')}")
        print(f"📌 Key Level: {result.get('key_level', 'N/A')}")
        
        # Save result
        with open('openrouter_result.json', 'w') as f:
            json.dump(result, f, indent=2)
        
        print(f"\n💾 Saved to openrouter_result.json")
        
        return result
    else:
        print("❌ Analysis failed completely")
        return None

if __name__ == '__main__':
    result = test_openrouter()
    
    print("\n" + "=" * 50)
    
    if result and result.get('source') == 'OpenRouter AI':
        print("🎉 OPENROUTER INTEGRATION SUCCESSFUL!")
    elif result:
        print("⚠️ Using local simulation")
        print("\n📋 To fix OpenRouter:")
        print("1. Get API key from: https://openrouter.ai/keys")
        print("2. Add to .env: OPENROUTER_API_KEY=your_key")
        print("3. Restart the bot")
    else:
        print("❌ Test failed")
    
    # Show current API key status
    print("\n�� CURRENT API KEY STATUS:")
    api_key = os.getenv('OPENROUTER_API_KEY', 'NOT SET')
    if api_key and api_key not in ['', 'your_openrouter_api_key_here']:
        print(f"   ✅ Key is set: {api_key[:15]}...")
    else:
        print("   ❌ Key NOT SET or using placeholder")
        print("   💡 Edit .env file with your actual key")
