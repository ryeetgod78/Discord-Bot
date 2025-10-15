#!/usr/bin/env python3
"""
Test script to verify bot setup and database functionality
"""

import asyncio
import aiosqlite
import json
import os
from dotenv import load_dotenv

async def test_database():
    """Test database creation and basic operations"""
    print("Testing database setup...")
    
    db_path = 'bot_database.db'
    
    try:
        async with aiosqlite.connect(db_path) as db:
            # Test role_embeds table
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
            
            # Test json_embeds table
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
            
            # Test inserting sample data
            sample_embed = {
                "title": "Test Embed",
                "description": "This is a test",
                "color": 3447003
            }
            
            sample_roles = [
                {"role_id": 123456789, "role_name": "Test Role", "label": "Test Role"}
            ]
            
            await db.execute('''
                INSERT OR REPLACE INTO role_embeds 
                (message_id, channel_id, guild_id, embed_data, roles_data)
                VALUES (?, ?, ?, ?, ?)
            ''', (123456789, 987654321, 555666777, json.dumps(sample_embed), json.dumps(sample_roles)))
            
            await db.execute('''
                INSERT OR REPLACE INTO json_embeds 
                (name, guild_id, channel_id, message_id, embed_data)
                VALUES (?, ?, ?, ?, ?)
            ''', ("test_embed", 555666777, 987654321, 123456789, json.dumps(sample_embed)))
            
            await db.commit()
            
            # Test reading data
            async with db.execute('SELECT COUNT(*) FROM role_embeds') as cursor:
                role_count = (await cursor.fetchone())[0]
            
            async with db.execute('SELECT COUNT(*) FROM json_embeds') as cursor:
                json_count = (await cursor.fetchone())[0]
            
            print(f"✅ Database setup successful!")
            print(f"   Role embeds: {role_count}")
            print(f"   JSON embeds: {json_count}")
            
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False
    
    return True

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import discord
        print("✅ discord.py imported successfully")
    except ImportError as e:
        print(f"❌ discord.py import failed: {e}")
        return False
    
    try:
        import aiosqlite
        print("✅ aiosqlite imported successfully")
    except ImportError as e:
        print(f"❌ aiosqlite import failed: {e}")
        return False
    
    try:
        from dotenv import load_dotenv
        print("✅ python-dotenv imported successfully")
    except ImportError as e:
        print(f"❌ python-dotenv import failed: {e}")
        return False
    
    return True

def test_environment():
    """Test environment setup"""
    print("Testing environment...")
    
    load_dotenv()
    
    token = os.getenv('DISCORD_BOT_TOKEN')
    if token:
        print("✅ DISCORD_BOT_TOKEN found")
    else:
        print("⚠️  DISCORD_BOT_TOKEN not found (set in .env file)")
    
    guild_id = os.getenv('DISCORD_GUILD_ID')
    if guild_id:
        print("✅ DISCORD_GUILD_ID found")
    else:
        print("⚠️  DISCORD_GUILD_ID not found (optional)")
    
    return True

def test_file_structure():
    """Test if all required files exist"""
    print("Testing file structure...")
    
    required_files = [
        'bot.py',
        'requirements.txt',
        'cogs/__init__.py',
        'cogs/role_embed_cog.py',
        'cogs/json_embed_cog.py',
        'cogs/utility_cog.py',
        '.env.example'
    ]
    
    all_exist = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path} exists")
        else:
            print(f"❌ {file_path} missing")
            all_exist = False
    
    return all_exist

async def main():
    """Run all tests"""
    print("🤖 Watermello Bot Setup Test")
    print("=" * 40)
    
    tests = [
        ("File Structure", test_file_structure()),
        ("Imports", test_imports()),
        ("Environment", test_environment()),
        ("Database", await test_database())
    ]
    
    print("\n" + "=" * 40)
    print("Test Results:")
    
    passed = 0
    for test_name, result in tests:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("\n🎉 All tests passed! Bot is ready to run.")
        print("\nNext steps:")
        print("1. Copy .env.example to .env")
        print("2. Add your Discord bot token to .env")
        print("3. Run: python bot.py")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues before running the bot.")

if __name__ == "__main__":
    asyncio.run(main())