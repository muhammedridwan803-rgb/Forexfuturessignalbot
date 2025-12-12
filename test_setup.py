#!/usr/bin/env python3
import sys
import os

print("🔧 Testing bot setup...")

# Check Python version
print(f"Python: {sys.version.split()[0]}")

# Check virtual environment
if 'VIRTUAL_ENV' in os.environ:
    print("✅ Virtual environment active")
else:
    print("❌ Virtual environment not active")

# Check required files
required_files = ['bot.py', 'config.py', '.env', 'requirements.txt']
for file in required_files:
    if os.path.exists(file):
        print(f"✅ {file} exists")
    else:
        print(f"❌ {file} missing")

# Check .env content
if os.path.exists('.env'):
    with open('.env', 'r') as f:
        content = f.read()
        if 'BOT_TOKEN' in content:
            print("✅ BOT_TOKEN placeholder in .env")
        else:
            print("❌ BOT_TOKEN missing in .env")

print("\n📋 To complete setup:")
print("1. Get BOT_TOKEN from @BotFather")
print("2. Get your ADMIN_ID from @userinfobot")
print("3. Update .env file with real values")
print("4. Run: python bot.py")
