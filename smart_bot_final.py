"""
SMART AUTO BOT - Final Clean Version
"""

import asyncio
import json
import time
import logging
from datetime import datetime, timedelta

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

print("🤖 SMART BOT - QUALITY OVER QUANTITY")
print("=" * 50)
print("This bot will post only HIGH-QUALITY signals")
print("with anti-spam protection built in.")
print("=" * 50)

class SimpleSmartBot:
    def __init__(self):
        self.settings = {
            'max_daily': 3,           # Max 3 signals per day
            'min_interval': 60,       # 60 minutes between signals
            'min_confidence': 80,     # 80% minimum confidence
            'scan_every': 30,         # Scan every 30 minutes
        }
        
        self.signals_today = 0
        self.last_signal = None
        
        print(f"\n⚙️  Settings:")
        print(f"   • Max signals/day: {self.settings['max_daily']}")
        print(f"   • Min between: {self.settings['min_interval']}min")
        print(f"   • Min confidence: {self.settings['min_confidence']}%")
        print(f"   • Scan interval: {self.settings['scan_every']}min")
    
    def check_can_post(self):
        """Check if we can post a signal"""
        # Check daily limit
        if self.signals_today >= self.settings['max_daily']:
            return False, f"Daily limit reached ({self.signals_today}/{self.settings['max_daily']})"
        
        # Check time interval
        if self.last_signal:
            time_diff = (datetime.now() - self.last_signal).total_seconds() / 60
            if time_diff < self.settings['min_interval']:
                wait = self.settings['min_interval'] - int(time_diff)
                return False, f"Wait {wait} minutes"
        
        return True, "Can post"
    
    def simulate_signal(self):
        """Simulate a trading signal (for testing)"""
        import random
        
        symbols = ['EURUSD', 'GOLD', 'BTCUSD', 'NAS100']
        symbol = random.choice(symbols)
        
        confidence = random.randint(70, 95)
        
        if confidence >= self.settings['min_confidence']:
            return {
                'symbol': symbol,
                'type': random.choice(['BUY', 'SELL']),
                'confidence': confidence,
                'entry': round(random.uniform(1.08, 1.09), 4) if symbol == 'EURUSD' else 
                        round(random.uniform(2300, 2350), 2) if symbol == 'GOLD' else
                        round(random.uniform(42000, 43000), 0),
                'timestamp': datetime.now().isoformat()
            }
        return None
    
    async def post_signal(self, signal):
        """Simulate posting to Telegram"""
        print(f"\n📤 POSTING SIGNAL:")
        print(f"   Symbol: {signal['symbol']}")
        print(f"   Type: {signal['type']}")
        print(f"   Confidence: {signal['confidence']}%")
        print(f"   Entry: {signal['entry']}")
        print(f"   Time: {datetime.now().strftime('%H:%M:%S')}")
        
        # Update counters
        self.signals_today += 1
        self.last_signal = datetime.now()
        
        # Simulate delay
        await asyncio.sleep(1)
        
        return True
    
    async def scan_cycle(self):
        """One scan cycle"""
        print(f"\n🔄 Scan {datetime.now().strftime('%H:%M')}")
        print(f"   Signals today: {self.signals_today}/{self.settings['max_daily']}")
        
        # Check if we can post
        can_post, reason = self.check_can_post()
        
        if not can_post:
            print(f"   ⏸️  {reason}")
            return
        
        # Generate simulated signal
        signal = self.simulate_signal()
        
        if signal:
            print(f"   ✅ Found signal: {signal['symbol']} ({signal['confidence']}%)")
            
            # Post the signal
            await self.post_signal(signal)
            
            # Save to log
            self.save_to_log(signal)
        else:
            print(f"   📊 No high-confidence signals found")
    
    def save_to_log(self, signal):
        """Save signal to log file"""
        try:
            log_file = 'smart_bot_log.json'
            
            try:
                with open(log_file, 'r') as f:
                    log = json.load(f)
            except FileNotFoundError:
                log = []
            
            log.append(signal)
            
            # Keep last 100 entries
            if len(log) > 100:
                log = log[-100:]
            
            with open(log_file, 'w') as f:
                json.dump(log, f, indent=2)
                
        except Exception as e:
            print(f"   ❌ Log error: {e}")
    
    async def run(self):
        """Main loop"""
        print("\n🚀 Starting smart bot loop...")
        print("Press Ctrl+C to stop\n")
        
        cycle = 0
        
        try:
            while True:
                cycle += 1
                print(f"\n{'='*50}")
                print(f"CYCLE #{cycle}")
                
                await self.scan_cycle()
                
                # Wait for next scan
                wait_minutes = self.settings['scan_every']
                next_time = datetime.now() + timedelta(minutes=wait_minutes)
                print(f"\n⏳ Next scan: {next_time.strftime('%H:%M')}")
                print(f"   (Waiting {wait_minutes} minutes)")
                
                await asyncio.sleep(wait_minutes * 60)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Bot stopped by user")
            print(f"📊 Final stats: {self.signals_today} signals posted today")
        except Exception as e:
            print(f"\n❌ Error: {e}")

async def main():
    """Main function"""
    bot = SimpleSmartBot()
    await bot.run()

if __name__ == '__main__':
    asyncio.run(main())
