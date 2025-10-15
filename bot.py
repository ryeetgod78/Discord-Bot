import discord
from discord.ext import commands
import asyncio
import os
from dotenv import load_dotenv
import aiosqlite

# Load environment variables
load_dotenv()

# Bot configuration
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

class WatermelloBot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix='!',
            intents=intents,
            help_command=None
        )
        self.db_path = 'bot_database.db'
    
    async def setup_hook(self):
        """Called when the bot is starting up"""
        # Initialize database
        await self.init_database()
        
        # Load cogs
        await self.load_extension('cogs.role_embed_cog')
        await self.load_extension('cogs.json_embed_cog')
        await self.load_extension('cogs.utility_cog')
        
        print("Bot setup complete!")
    
    async def init_database(self):
        """Initialize the SQLite database"""
        async with aiosqlite.connect(self.db_path) as db:
            # Create tables for role embeds
            await db.execute('''
                CREATE TABLE IF NOT EXISTS role_embeds (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    message_id INTEGER UNIQUE,
                    channel_id INTEGER,
                    guild_id INTEGER,
                    embed_data TEXT,
                    roles_data TEXT
                )
            ''')
            
            # Create tables for JSON embeds
            await db.execute('''
                CREATE TABLE IF NOT EXISTS json_embeds (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE,
                    guild_id INTEGER,
                    channel_id INTEGER,
                    message_id INTEGER,
                    embed_data TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            await db.commit()
    
    async def on_ready(self):
        print(f'{self.user} has connected to Discord!')
        print(f'Bot is in {len(self.guilds)} guilds')
        
        # Sync slash commands
        try:
            synced = await self.tree.sync()
            print(f"Synced {len(synced)} command(s)")
        except Exception as e:
            print(f"Failed to sync commands: {e}")

# Create bot instance
bot = WatermelloBot()

# Run the bot
if __name__ == "__main__":
    token = os.getenv('DISCORD_BOT_TOKEN')
    if not token:
        print("Error: DISCORD_BOT_TOKEN not found in environment variables")
        exit(1)
    
    bot.run(token)