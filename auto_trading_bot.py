"""
COMPLETE AUTOMATED TRADING BOT
Real-time markets + AI analysis + Auto-posting
"""

import asyncio
import json
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Import our modules
from technical_analysis import TechnicalAnalyzer
from openrouter_final import OpenRouterAI
from telegram import Bot
from config import BOT_TOKEN, SETTINGS, save_settings

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AutoTradingBot:
    def __init__(self):
        # Initialize components
        self.analyzer = TechnicalAnalyzer()
        self.ai = OpenRouterAI()
        self.bot = None
        self.running = False
        
        # Signal tracking
        self.signals_today = 0
        self.signals_sent = []
        self.last_scan_time = None
        
        # Configuration
        self.min_confidence = 75  # Minimum confidence to post
        self.scan_interval = 5    # Minutes between scans
        self.max_daily_signals = 10
        
        # Load saved topics
        self.topics = self.load_topics()
        
        print("�� AUTO TRADING BOT INITIALIZED")
        print(f"   AI: {'✅ Enabled' if self.ai.available else '❌ Disabled'}")
        print(f"   Topics configured: {len(self.topics)}")
        print(f"   Min confidence: {self.min_confidence}%")
        print(f"   Scan interval: {self.scan_interval} minutes")
    
    def load_topics(self) -> Dict:
        """Load configured topics from settings"""
        topics = {}
        topic_mapping = SETTINGS.get('topic_mapping', {})
        
        for key, config in topic_mapping.items():
            signal_type = config.get('signal_type', 'forex')
            
            if signal_type not in topics:
                topics[signal_type] = []
            
            topics[signal_type].append({
                'channel_id': config['channel_id'],
                'topic_id': config.get('topic_id', 0),
                'channel_title': config.get('channel_title', 'Channel')
            })
        
        return topics
    
    async def initialize_bot(self):
        """Initialize Telegram bot"""
        if not BOT_TOKEN:
            logger.error("❌ BOT_TOKEN not found in .env")
            return False
        
        try:
            self.bot = Bot(token=BOT_TOKEN)
            # Test bot connection
            me = await self.bot.get_me()
            logger.info(f"✅ Bot connected: @{me.username}")
            return True
        except Exception as e:
            logger.error(f"❌ Bot initialization failed: {e}")
            return False
    
    def scan_markets(self) -> List[Dict]:
        """Scan all markets for signals"""
        logger.info("📡 Scanning markets...")
        signals = []
        
        # Scan forex markets
        for symbol_name, yf_symbol in self.analyzer.symbols['forex'].items():
            analysis = self.analyzer.analyze_symbol(symbol_name, yf_symbol)
            if analysis and analysis['confidence'] >= 60:  # Lower threshold for AI review
                analysis['symbol'] = symbol_name
                analysis['market_type'] = 'forex'
                signals.append(analysis)
        
        # Scan futures markets
        for symbol_name, yf_symbol in self.analyzer.symbols['futures'].items():
            analysis = self.analyzer.analyze_symbol(symbol_name, yf_symbol)
            if analysis and analysis['confidence'] >= 60:
                analysis['symbol'] = symbol_name
                analysis['market_type'] = 'futures'
                signals.append(analysis)
        
        # Scan crypto markets
        for symbol_name, yf_symbol in self.analyzer.symbols['crypto'].items():
            analysis = self.analyzer.analyze_symbol(symbol_name, yf_symbol)
            if analysis and analysis['confidence'] >= 60:
                analysis['symbol'] = symbol_name
                analysis['market_type'] = 'crypto'
                signals.append(analysis)
        
        logger.info(f"📊 Found {len(signals)} potential signals")
        return signals
    
    async def enhance_with_ai(self, technical_signal: Dict) -> Optional[Dict]:
        """Enhance signal with AI analysis"""
        try:
            # Get AI analysis
            ai_result = self.ai.get_analysis(
                symbol=technical_signal['symbol'],
                technical_data=technical_signal,
                market_context=f"{technical_signal['market_type'].upper()} market"
            )
            
            if not ai_result:
                return None
            
            # Combine analyses
            tech_conf = technical_signal.get('confidence', 50)
            ai_conf = ai_result.get('ai_confidence', 50)
            
            # Weighted confidence
            combined_conf = int((tech_conf * 0.6) + (ai_conf * 0.4))
            
            # Only proceed if meets minimum confidence
            if combined_conf < self.min_confidence:
                return None
            
            # Prepare final signal
            final_signal = {
                'id': f"{technical_signal['symbol']}_{int(time.time())}",
                'symbol': technical_signal['symbol'],
                'type': technical_signal.get('signal', 'NEUTRAL'),
                'entry': technical_signal.get('current_price', 0),
                'sl': self.calculate_stop_loss(technical_signal),
                'tp': self.calculate_take_profit(technical_signal),
                'market_type': technical_signal['market_type'],
                'timeframe': '1H-4H',
                'technical_confidence': tech_conf,
                'ai_confidence': ai_conf,
                'combined_confidence': combined_conf,
                'risk_level': ai_result.get('risk_level', 'MEDIUM'),
                'ai_analysis': ai_result.get('analysis', ''),
                'ai_suggestion': ai_result.get('suggestion', ''),
                'source': 'Auto-Scanner + AI',
                'timestamp': datetime.now().isoformat(),
                'signal_data': technical_signal  # Keep original data
            }
            
            # Add risk/reward ratio
            final_signal['risk_reward'] = self.calculate_risk_reward(final_signal)
            
            return final_signal
            
        except Exception as e:
            logger.error(f"❌ AI enhancement failed: {e}")
            return None
    
    def calculate_stop_loss(self, signal: Dict) -> float:
        """Calculate stop loss price"""
        price = signal.get('current_price', 0)
        signal_type = signal.get('signal', 'BUY')
        
        # Simple SL calculation (1-2% based on volatility)
        volatility = signal.get('indicators', {}).get('volatility', 1)
        sl_percent = max(0.5, min(2.0, volatility)) / 100
        
        if signal_type == 'BUY':
            return round(price * (1 - sl_percent), 4)
        else:  # SELL
            return round(price * (1 + sl_percent), 4)
    
    def calculate_take_profit(self, signal: Dict) -> List[float]:
        """Calculate take profit levels"""
        price = signal.get('current_price', 0)
        signal_type = signal.get('signal', 'BUY')
        
        # Two TP levels with risk/reeward ratio
        rr_ratio = 2.0  # Base 1:2 risk/reward
        
        if signal_type == 'BUY':
            tp1 = round(price * (1 + rr_ratio * 0.01), 4)  # 2% for TP1
            tp2 = round(price * (1 + rr_ratio * 1.5 * 0.01), 4)  # 3% for TP2
        else:  # SELL
            tp1 = round(price * (1 - rr_ratio * 0.01), 4)
            tp2 = round(price * (1 - rr_ratio * 1.5 * 0.01), 4)
        
        return [tp1, tp2]
    
    def calculate_risk_reward(self, signal: Dict) -> float:
        """Calculate risk/reward ratio"""
        try:
            entry = signal.get('entry', 0)
            sl = signal.get('sl', 0)
            tp = signal.get('tp', [0])[0]
            
            if entry == 0 or sl == 0 or tp == 0:
                return 0
            
            risk = abs(entry - sl)
            reward = abs(tp - entry)
            
            if risk > 0:
                return round(reward / risk, 2)
            return 0
        except:
            return 0
    
    async def post_signal(self, signal: Dict) -> bool:
        """Post signal to appropriate Telegram topic"""
        if not self.bot:
            logger.error("❌ Bot not initialized")
            return False
        
        market_type = signal.get('market_type', 'forex')
        
        # Check if we have topics for this market type
        if market_type not in self.topics or not self.topics[market_type]:
            logger.warning(f"❌ No topics configured for {market_type}")
            return False
        
        # Format signal message
        message = self.format_signal_message(signal)
        
        # Post to all topics for this market type
        success_count = 0
        for topic_config in self.topics[market_type]:
            try:
                await self.bot.send_message(
                    chat_id=topic_config['channel_id'],
                    message_thread_id=topic_config.get('topic_id') or None,
                    text=message,
                    parse_mode='Markdown'
                )
                success_count += 1
                logger.info(f"✅ Signal posted to {topic_config['channel_title']}")
                
                # Small delay between posts
                await asyncio.sleep(0.5)
                
            except Exception as e:
                logger.error(f"❌ Failed to post to {topic_config['channel_title']}: {e}")
        
        return success_count > 0
    
    def format_signal_message(self, signal: Dict) -> str:
        """Format signal for Telegram"""
        symbol = signal['symbol']
        signal_type = signal['type']
        
        # Emojis
        type_emoji = '🟢' if signal_type == 'BUY' else '🔴'
        confidence = signal['combined_confidence']
        conf_emoji = '✅' if confidence >= 75 else '⚠️' if confidence >= 60 else '❌'
        
        # AI badge
        ai_badge = " 🤖" if signal.get('ai_analysis') else ""
        
        message = f"{type_emoji} **AUTO-SIGNAL**{ai_badge} {type_emoji}\n"
        message += "─" * 35 + "\n"
        message += f"**{symbol} {signal_type}**\n\n"
        
        # Prices
        message += f"📍 **Entry:** `{signal['entry']}`\n"
        message += f"🛑 **Stop Loss:** `{signal['sl']}`\n"
        
        tp = signal['tp']
        for i, price in enumerate(tp, 1):
            message += f"🎯 **Take Profit {i}:** `{price}`\n"
        
        # Analysis
        message += f"\n📊 **Analysis:**\n"
        message += f"• Technical Confidence: {signal['technical_confidence']}%\n"
        message += f"• AI Confidence: {signal['ai_confidence']}%\n"
        message += f"• Combined: {confidence}% {conf_emoji}\n"
        message += f"• Risk/Reward: 1:{signal.get('risk_reward', 0):.1f}\n"
        message += f"• Risk Level: {signal.get('risk_level', 'MEDIUM')}\n"
        
        # AI insights if available
        if signal.get('ai_analysis'):
            message += f"\n💡 **AI Insight:**\n{signal['ai_analysis'][:150]}...\n"
        
        if signal.get('ai_suggestion'):
            message += f"\n🎯 **Suggestion:** {signal['ai_suggestion']}\n"
        
        # Footer
        message += f"\n⏰ **Timeframe:** {signal.get('timeframe', '1H-4H')}"
        message += f"\n📡 **Source:** {signal.get('source', 'Auto-Scanner')}"
        message += f"\n🕒 {datetime.now().strftime('%H:%M %d/%m')}"
        
        # Tags
        message += f"\n\n#{signal['market_type'].upper()} #AUTO"
        clean_symbol = symbol.replace('/', '_').replace('-', '_')
        message += f" #{clean_symbol}"
        message += f" #{signal_type}"
        
        return message
    
    async def run_scan_cycle(self):
        """Run one complete scan cycle"""
        logger.info("🔄 Starting scan cycle...")
        
        # Scan markets
        potential_signals = self.scan_markets()
        
        if not potential_signals:
            logger.info("ℹ️ No potential signals found")
            return
        
        # Process each potential signal
        for tech_signal in potential_signals:
            # Check daily limit
            if self.signals_today >= self.max_daily_signals:
                logger.warning(f"⚠️ Daily signal limit reached ({self.max_daily_signals})")
                break
            
            # Enhance with AI
            enhanced = await self.enhance_with_ai(tech_signal)
            
            if enhanced:
                # Post to Telegram
                success = await self.post_signal(enhanced)
                
                if success:
                    self.signals_today += 1
                    self.signals_sent.append(enhanced)
                    
                    # Save to history
                    self.save_signal_to_history(enhanced)
                    
                    logger.info(f"✅ Signal posted: {enhanced['symbol']} {enhanced['type']}")
                else:
                    logger.warning(f"⚠️ Failed to post signal: {enhanced['symbol']}")
            
            # Small delay between processing
            await asyncio.sleep(1)
        
        logger.info(f"📊 Cycle complete. Signals today: {self.signals_today}")
    
    def save_signal_to_history(self, signal: Dict):
        """Save signal to history file"""
        try:
            history_file = 'signal_history.json'
            
            # Load existing history
            try:
                with open(history_file, 'r') as f:
                    history = json.load(f)
            except FileNotFoundError:
                history = []
            
            # Add new signal
            history.append(signal)
            
            # Keep only last 100 signals
            if len(history) > 100:
                history = history[-100:]
            
            # Save back
            with open(history_file, 'w') as f:
                json.dump(history, f, indent=2)
                
        except Exception as e:
            logger.error(f"❌ Failed to save history: {e}")
    
    async def run(self):
        """Main bot loop"""
        logger.info("🚀 Starting Auto Trading Bot...")
        
        # Initialize bot
        if not await self.initialize_bot():
            logger.error("❌ Failed to initialize Telegram bot")
            return
        
        self.running = True
        logger.info("✅ Bot started successfully!")
        
        # Run first scan immediately
        await self.run_scan_cycle()
        
        # Main loop
        while self.running:
            try:
                # Calculate next scan time
                next_scan = datetime.now() + timedelta(minutes=self.scan_interval)
                logger.info(f"⏳ Next scan at: {next_scan.strftime('%H:%M:%S')}")
                
                # Wait for next scan
                await asyncio.sleep(self.scan_interval * 60)
                
                # Reset daily counter if new day
                current_hour = datetime.now().hour
                if current_hour == 0:  # Midnight
                    self.signals_today = 0
                    logger.info("🔄 Daily signal counter reset")
                
                # Run scan cycle
                await self.run_scan_cycle()
                
            except KeyboardInterrupt:
                logger.info("🛑 Bot stopped by user")
                self.running = False
                break
            except Exception as e:
                logger.error(f"❌ Error in main loop: {e}")
                await asyncio.sleep(60)  # Wait before retry
    
    async def stop(self):
        """Stop the bot"""
        self.running = False
        logger.info("🛑 Stopping bot...")

async def main():
    """Main function"""
    print("=" * 60)
    print("🤖 AUTO TRADING BOT - COMPLETE SYSTEM")
    print("=" * 60)
    print("📋 Features:")
    print("  • Real-time market scanning")
    print("  • Technical analysis (RSI, MACD, Bollinger)")
    print("  • AI enhancement (OpenRouter)")
    print("  • Auto-posting to Telegram topics")
    print("  • Risk management & position sizing")
    print("  • Signal history tracking")
    print("=" * 60)
    
    # Create and run bot
    bot = AutoTradingBot()
    
    try:
        await bot.run()
    except KeyboardInterrupt:
        await bot.stop()
        print("\n✅ Bot stopped gracefully")
    except Exception as e:
        print(f"❌ Bot crashed: {e}")

if __name__ == '__main__':
    # Run the bot
    asyncio.run(main())
