#!/bin/bash

# Watermello Discord Bot Startup Script

echo "🤖 Starting Watermello Discord Bot..."

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo "📋 Copying .env.example to .env..."
    cp .env.example .env
    echo "✅ Please edit .env and add your Discord bot token"
    echo "   Then run this script again"
    exit 1
fi

# Check if bot token is set
if ! grep -q "DISCORD_BOT_TOKEN=your_bot_token_here" .env; then
    echo "✅ .env file found with token"
else
    echo "⚠️  Please set your Discord bot token in .env file"
    echo "   Edit .env and replace 'your_bot_token_here' with your actual token"
    exit 1
fi

# Run the bot
echo "🚀 Starting bot..."
python3 bot.py