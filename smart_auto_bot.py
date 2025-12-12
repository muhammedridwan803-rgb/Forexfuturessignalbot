"""
SMART AUTO BOT - Anti-spam version
"""

print("🤖 SMART BOT STARTING...")
print("This is a placeholder - let me check what files we have first")

import os

print("\n📁 Current directory:", os.getcwd())
print("\n�� Python files available:")
for file in os.listdir('.'):
    if file.endswith('.py'):
        print(f"  • {file}")
