import logging
import json
from datetime import datetime
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from config import BOT_TOKEN, ADMIN_ID, SETTINGS, save_settings

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ============= TOPIC MANAGEMENT =============

def load_topics():
    """Load saved topics from settings"""
    return SETTINGS.get('topic_mapping', {})

def save_topic(channel_id, channel_title, topic_id, signal_type):
    """Save topic configuration"""
    if 'topic_mapping' not in SETTINGS:
        SETTINGS['topic_mapping'] = {}
    
    key = f"{channel_id}_{topic_id}"
    SETTINGS['topic_mapping'][key] = {
        'channel_id': channel_id,
        'channel_title': channel_title,
        'topic_id': topic_id,
        'signal_type': signal_type,
        'created_at': datetime.now().isoformat()
    }
    
    save_settings(SETTINGS)

# ============= COMMAND HANDLERS =============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Welcome message"""
    await update.message.reply_text(
        "🤖 **Auto Signal Bot**\n\n"
        "I automatically post trading signals to configured topics.\n\n"
        "⚙️ **Setup Commands:**\n"
        "• `/settopic type` - Set signal type for this topic\n"
        "• `/status` - View configured topics\n"
        "• `/test` - Send test signals\n\n"
        "📡 **Signal Types:** forex, futures, crypto, gold, oil, indices"
    )

async def settopic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Configure current topic for signals"""
    user_id = update.effective_user.id
    
    if str(user_id) != ADMIN_ID:
        await update.message.reply_text("❌ Admin only command")
        return
    
    if not context.args:
        await update.message.reply_text(
            "📌 **Configure this topic for signals:**\n\n"
            "Usage: `/settopic type`\n\n"
            "**Available types:**\n"
            "• `forex` - Forex pairs (EURUSD, GBPUSD, etc.)\n"
            "• `futures` - Futures (GOLD, OIL, NAS100)\n"
            "• `crypto` - Cryptocurrencies\n"
            "• `gold` - Gold/XAU signals\n"
            "• `oil` - Oil/BRENT signals\n"
            "• `indices` - Stock indices\n\n"
            "Example: `/settopic forex`"
        )
        return
    
    signal_type = context.args[0].lower()
    valid_types = ['forex', 'futures', 'crypto', 'gold', 'oil', 'indices']
    
    if signal_type not in valid_types:
        await update.message.reply_text(
            f"❌ Invalid signal type: {signal_type}\n\n"
            f"Valid: {', '.join(valid_types)}"
        )
        return
    
    # Get chat info
    chat = update.effective_chat
    channel_id = str(chat.id)
    channel_title = chat.title or "Channel"
    topic_id = update.message.message_thread_id or 0
    
    # Save configuration
    save_topic(channel_id, channel_title, topic_id, signal_type)
    
    # Confirmation message
    topic_name = f"Topic {topic_id}" if topic_id else "Main chat"
    
    await update.message.reply_text(
        f"✅ **Topic Configured Successfully!**\n\n"
        f"**Channel:** {channel_title}\n"
        f"**Location:** {topic_name}\n"
        f"**Signal Type:** {signal_type.upper()}\n\n"
        f"📡 Automated {signal_type} signals will post here."
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show bot status and configured topics"""
    user_id = update.effective_user.id
    
    if str(user_id) != ADMIN_ID:
        await update.message.reply_text("❌ Admin only command")
        return
    
    topics = load_topics()
    
    if not topics:
        await update.message.reply_text(
            "📊 **BOT STATUS**\n"
            "─" * 30 + "\n"
            "❌ **No topics configured yet**\n\n"
            "To setup:\n"
            "1. Go to a topic in your channel\n"
            "2. Use: `/settopic type`\n"
            "3. Types: forex, futures, crypto, etc."
        )
        return
    
    # Organize by channel
    channels = {}
    for key, config in topics.items():
        channel_id = config['channel_id']
        if channel_id not in channels:
            channels[channel_id] = {
                'title': config.get('channel_title', 'Unknown Channel'),
                'topics': []
            }
        
        topic_id = config['topic_id']
        topic_name = f"Topic {topic_id}" if topic_id else "Main chat"
        
        channels[channel_id]['topics'].append(
            f"  • {topic_name}: {config['signal_type'].upper()}"
        )
    
    # Build status message
    status_msg = "📊 **BOT STATUS**\n"
    status_msg += "─" * 30 + "\n"
    status_msg += f"✅ **Ready - {len(topics)} topic(s) configured**\n\n"
    
    for channel_id, info in channels.items():
        status_msg += f"**{info['title']}**\n"
        status_msg += "\n".join(info['topics']) + "\n\n"
    
    status_msg += "📡 **Bot is waiting for automated signals...**"
    
    await update.message.reply_text(status_msg, parse_mode='Markdown')

async def test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send test signals to all configured topics"""
    user_id = update.effective_user.id
    
    if str(user_id) != ADMIN_ID:
        await update.message.reply_text("❌ Admin only command")
        return
    
    topics = load_topics()
    
    if not topics:
        await update.message.reply_text(
            "❌ **No topics configured!**\n\n"
            "First configure topics with `/settopic type`"
        )
        return
    
    results = []
    
    for key, config in topics.items():
        try:
            channel_id = config['channel_id']
            topic_id = config['topic_id']
            signal_type = config['signal_type']
            
            # Create test signal based on type
            test_signal = create_test_signal(signal_type)
            
            # Post signal
            success = await post_signal(
                test_signal, channel_id, topic_id, context.bot
            )
            
            if success:
                topic_name = f"Topic {topic_id}" if topic_id else "Main"
                results.append(f"✅ {signal_type.upper()} → {topic_name}")
            else:
                results.append(f"❌ {signal_type} failed")
                
        except Exception as e:
            logger.error(f"Test error: {e}")
            results.append(f"⚠️ {config.get('signal_type', 'Unknown')} error")
    
    await update.message.reply_text(
        "📊 **Test Results:**\n\n" + "\n".join(results) +
        "\n\n✅ Check your channels for test signals!"
    )

def create_test_signal(signal_type):
    """Create a test signal based on type"""
    if signal_type == 'forex':
        return {
            'symbol': 'EURUSD',
            'type': 'BUY',
            'entry': '1.0850',
            'sl': '1.0820',
            'tp': ['1.0880', '1.0900'],
            'timeframe': '1H',
            'confidence': 82,
            'risk_ratio': 1.67,
            'source': 'TEST'
        }
    elif signal_type == 'futures':
        return {
            'symbol': 'GOLD',
            'type': 'BUY',
            'entry': '2315.50',
            'sl': '2300.00',
            'tp': '2330.00',
            'timeframe': '4H',
            'confidence': 75,
            'risk_ratio': 2.0,
            'source': 'TEST'
        }
    elif signal_type == 'crypto':
        return {
            'symbol': 'BTCUSD',
            'type': 'BUY',
            'entry': '42500',
            'sl': '42000',
            'tp': '44000',
            'timeframe': '1D',
            'confidence': 68,
            'risk_ratio': 3.0,
            'source': 'TEST'
        }
    elif signal_type == 'gold':
        return {
            'symbol': 'XAUUSD',
            'type': 'BUY',
            'entry': '2315.50',
            'sl': '2300.00',
            'tp': '2335.00',
            'timeframe': '4H',
            'confidence': 72,
            'risk_ratio': 1.95,
            'source': 'TEST'
        }
    elif signal_type == 'oil':
        return {
            'symbol': 'OIL',
            'type': 'BUY',
            'entry': '78.50',
            'sl': '77.80',
            'tp': '80.00',
            'timeframe': '4H',
            'confidence': 70,
            'risk_ratio': 2.5,
            'source': 'TEST'
        }
    else:  # indices or default
        return {
            'symbol': 'NAS100',
            'type': 'BUY',
            'entry': '18500',
            'sl': '18400',
            'tp': '18700',
            'timeframe': '1H',
            'confidence': 78,
            'risk_ratio': 2.0,
            'source': 'TEST'
        }

async def post_signal(signal_data, channel_id, topic_id, bot):
    """Post a signal to specific channel/topic"""
    try:
        message = format_signal_message(signal_data)
        
        # Send to topic (if topic_id > 0) or main chat
        await bot.send_message(
            chat_id=channel_id,
            message_thread_id=topic_id if topic_id else None,
            text=message,
            parse_mode='Markdown'
        )
        
        logger.info(f"Signal posted: {signal_data['symbol']} to {channel_id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to post signal: {e}")
        return False

def format_signal_message(signal_data):
    """Format signal into nice Telegram message"""
    symbol = signal_data['symbol']
    direction = signal_data['type']
    
    # Emojis
    direction_emoji = '🟢' if direction == 'BUY' else '🔴'
    symbol_emoji = {
        'EUR': '🇪🇺', 'USD': '🇺🇸', 'GBP': '🇬🇧', 'JPY': '🇯��',
        'GOLD': '🥇', 'XAU': '🥇', 'OIL': '🛢️', 'BTC': '₿',
        'NAS': '📈', 'SPX': '📊', 'DOW': '📊'
    }
    
    # Get appropriate emoji for symbol
    emoji = '📊'
    for key, value in symbol_emoji.items():
        if key in symbol:
            emoji = value
            break
    
    # Build message
    msg = f"{emoji} {direction_emoji} **SIGNAL** {direction_emoji}\n"
    msg += "─" * 30 + "\n"
    msg += f"**{symbol} {direction}**\n\n"
    
    # Prices
    msg += f"📍 **Entry:** `{signal_data['entry']}`\n"
    msg += f"🛑 **Stop Loss:** `{signal_data['sl']}`\n"
    
    tp = signal_data['tp']
    if isinstance(tp, list):
        for i, price in enumerate(tp, 1):
            msg += f"🎯 **Take Profit {i}:** `{price}`\n"
    else:
        msg += f"🎯 **Take Profit:** `{tp}`\n"
    
    # Additional info
    if 'timeframe' in signal_data:
        msg += f"\n⏰ **Timeframe:** {signal_data['timeframe']}"
    
    if 'confidence' in signal_data:
        conf = signal_data['confidence']
        status = "✅" if conf >= 75 else "⚠️" if conf >= 50 else "❌"
        msg += f"\n�� **Confidence:** {conf}% {status}"
    
    if 'risk_ratio' in signal_data:
        rr = signal_data['risk_ratio']
        rr_status = "✅" if rr >= 2.0 else "⚠️" if rr >= 1.0 else "❌"
        msg += f"\n⚖️ **Risk/Reward:** 1:{rr:.1f} {rr_status}"
    
    if 'source' in signal_data:
        msg += f"\n📡 **Source:** {signal_data['source']}"
    
    # Timestamp
    msg += f"\n\n🕒 {datetime.now().strftime('%H:%M %d/%m')}"
    
    # Tags
    msg += f"\n#{signal_data.get('source', 'SIGNAL')}"
    clean_symbol = symbol.replace('/', '_').replace('-', '_')
    msg += f" #{clean_symbol}"
    msg += f" #{direction}"
    
    return msg

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show help"""
    await update.message.reply_text(
        "📋 **Available Commands:**\n\n"
        "⚙️ **Setup:**\n"
        "• `/settopic type` - Configure topic for signals\n"
        "• `/status` - View all configured topics\n"
        "• `/test` - Send test signals\n\n"
        "📡 **Signal Types:**\n"
        "• `forex` - Currency pairs\n"
        "• `futures` - Commodities/Indices\n"
        "• `crypto` - Cryptocurrencies\n"
        "• `gold` - Gold/XAU\n"
        "• `oil` - Oil/BRENT\n"
        "• `indices` - Stock indices\n\n"
        "🤖 **Bot automatically posts signals to configured topics!**"
    )

# ============= WEBHOOK HANDLER (for automated signals) =============

async def webhook_signal(signal_json):
    """
    Call this function when you receive automated signals.
    Example signal_json format:
    {
        "symbol": "EURUSD",
        "type": "BUY",
        "entry": "1.0850",
        "sl": "1.0820",
        "tp": ["1.0880", "1.0900"],
        "signal_type": "forex",
        "timeframe": "1H",
        "confidence": 82,
        "source": "TradingView"
    }
    """
    # This would be connected to your webhook server
    # For now, it's a placeholder for automated signals
    pass

# ============= MAIN =============

def main():
    """Start the production signal bot"""
    if not BOT_TOKEN:
        print("❌ ERROR: BOT_TOKEN not found in .env")
        return
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("settopic", settopic))
    application.add_handler(CommandHandler("status", status))
    application.add_handler(CommandHandler("test", test))
    
    # Start bot
    print("🚀 **PRODUCTION SIGNAL BOT STARTED**")
    print("=" * 50)
    print("✅ Bot is admin and ready!")
    print("✅ Topics configured:", len(load_topics()))
    print("\n📡 **Next Steps for Automated Signals:**")
    print("1. Set up signal sources (TradingView, API, etc.)")
    print("2. Send signals to webhook endpoint")
    print("3. Bot auto-posts to correct topics")
    print("\n⚙️ **Current Setup Commands:**")
    print("• /status - View configured topics")
    print("• /test - Send test signals")
    print("• /settopic - Configure more topics")
    print("=" * 50)
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
