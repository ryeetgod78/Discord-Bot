import discord
from discord.ext import commands
import asyncio
import aiosqlite
import json

class UtilityCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.slash_command(name="ping", description="Check bot latency")
    async def ping(self, ctx: discord.ApplicationContext):
        """Check bot latency"""
        latency = round(self.bot.latency * 1000)
        embed = discord.Embed(
            title="🏓 Pong!",
            description=f"Latency: {latency}ms",
            color=discord.Color.green()
        )
        await ctx.respond(embed=embed, ephemeral=True)
    
    @commands.slash_command(name="server_info", description="Get server information")
    async def server_info(self, ctx: discord.ApplicationContext):
        """Get server information"""
        guild = ctx.guild
        
        embed = discord.Embed(
            title=f"Server Info: {guild.name}",
            color=discord.Color.blue()
        )
        
        embed.add_field(name="Owner", value=guild.owner.mention if guild.owner else "Unknown", inline=True)
        embed.add_field(name="Members", value=str(guild.member_count), inline=True)
        embed.add_field(name="Channels", value=str(len(guild.channels)), inline=True)
        embed.add_field(name="Roles", value=str(len(guild.roles)), inline=True)
        embed.add_field(name="Created", value=guild.created_at.strftime("%Y-%m-%d %H:%M:%S"), inline=True)
        embed.add_field(name="Region", value=str(guild.region) if hasattr(guild, 'region') else "N/A", inline=True)
        
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)
        
        await ctx.respond(embed=embed, ephemeral=True)
    
    @commands.slash_command(name="bot_info", description="Get bot information")
    async def bot_info(self, ctx: discord.ApplicationContext):
        """Get bot information"""
        embed = discord.Embed(
            title="🤖 Watermello Bot Info",
            description="A modular Discord bot with role embeds and JSON embeds",
            color=discord.Color.blue()
        )
        
        embed.add_field(name="Developer", value="_Watermello", inline=True)
        embed.add_field(name="Guilds", value=str(len(self.bot.guilds)), inline=True)
        embed.add_field(name="Users", value=str(len(self.bot.users)), inline=True)
        embed.add_field(name="Commands", value=str(len(self.bot.tree.get_commands())), inline=True)
        embed.add_field(name="Cogs", value=str(len(self.bot.cogs)), inline=True)
        embed.add_field(name="Latency", value=f"{round(self.bot.latency * 1000)}ms", inline=True)
        
        embed.set_footer(text="Made with ❤️ by _Watermello")
        
        await ctx.respond(embed=embed, ephemeral=True)
    
    @commands.slash_command(name="help", description="Get help with bot commands")
    async def help_command(self, ctx: discord.ApplicationContext, category: str = None):
        """Get help with bot commands"""
        
        if category is None:
            embed = discord.Embed(
                title="🤖 Watermello Bot Help",
                description="A modular Discord bot with advanced features",
                color=discord.Color.blue()
            )
            
            embed.add_field(
                name="🎭 Role Embeds",
                value="`/create_role_embed` - Create role assignment embeds\n"
                      "`/add_role_button` - Add role buttons to existing embeds\n"
                      "`/remove_role_button` - Remove role buttons from embeds",
                inline=False
            )
            
            embed.add_field(
                name="📝 JSON Embeds",
                value="`/create_json_embed` - Create updatable JSON embeds\n"
                      "`/update_json_embed` - Update existing JSON embeds\n"
                      "`/list_json_embeds` - List all JSON embeds\n"
                      "`/delete_json_embed` - Delete JSON embeds\n"
                      "`/json_embed_info` - Get embed information",
                inline=False
            )
            
            embed.add_field(
                name="🔧 Utility",
                value="`/ping` - Check bot latency\n"
                      "`/server_info` - Get server information\n"
                      "`/bot_info` - Get bot information\n"
                      "`/help` - Show this help message",
                inline=False
            )
            
            embed.set_footer(text="Use /help <category> for specific help")
            
        elif category.lower() == "role":
            embed = discord.Embed(
                title="🎭 Role Embed Commands",
                color=discord.Color.green()
            )
            
            embed.add_field(
                name="/create_role_embed",
                value="**Description:** Create a role assignment embed with buttons\n"
                      "**Parameters:**\n"
                      "• `title` - Embed title\n"
                      "• `description` - Embed description\n"
                      "• `color` - Embed color (red, blue, green, etc.)\n"
                      "• `roles` - Comma-separated list of role names\n"
                      "**Example:** `/create_role_embed title:Choose Roles description:Select your roles color:blue roles:Member, VIP, Moderator`",
                inline=False
            )
            
            embed.add_field(
                name="/add_role_button",
                value="**Description:** Add a role button to an existing role embed\n"
                      "**Parameters:**\n"
                      "• `message_id` - ID of the role embed message\n"
                      "• `role_name` - Name of the role to add\n"
                      "• `button_label` - Optional custom button label",
                inline=False
            )
            
            embed.add_field(
                name="/remove_role_button",
                value="**Description:** Remove a role button from a role embed\n"
                      "**Parameters:**\n"
                      "• `message_id` - ID of the role embed message\n"
                      "• `role_name` - Name of the role to remove",
                inline=False
            )
            
        elif category.lower() == "json":
            embed = discord.Embed(
                title="📝 JSON Embed Commands",
                color=discord.Color.purple()
            )
            
            embed.add_field(
                name="/create_json_embed",
                value="**Description:** Create a JSON embed that can be updated\n"
                      "**Parameters:**\n"
                      "• `name` - Unique name for the embed\n"
                      "• `title` - Embed title\n"
                      "• `description` - Embed description\n"
                      "• `color` - Embed color\n"
                      "• `fields` - JSON array of fields\n"
                      "• `footer` - Embed footer text\n"
                      "• `thumbnail` - Thumbnail URL\n"
                      "• `image` - Image URL",
                inline=False
            )
            
            embed.add_field(
                name="/update_json_embed",
                value="**Description:** Update an existing JSON embed\n"
                      "**Parameters:**\n"
                      "• `name` - Name of the embed to update\n"
                      "• `title` - New title (optional)\n"
                      "• `description` - New description (optional)\n"
                      "• `color` - New color (optional)\n"
                      "• `fields` - Replace all fields (optional)\n"
                      "• `add_field` - Add a single field (optional)\n"
                      "• `remove_field` - Remove field by name (optional)",
                inline=False
            )
            
            embed.add_field(
                name="Other JSON Commands",
                value="`/list_json_embeds` - List all JSON embeds\n"
                      "`/delete_json_embed` - Delete a JSON embed\n"
                      "`/json_embed_info` - Get detailed embed info",
                inline=False
            )
            
        else:
            embed = discord.Embed(
                title="❌ Invalid Category",
                description="Available categories: `role`, `json`",
                color=discord.Color.red()
            )
        
        await ctx.respond(embed=embed, ephemeral=True)
    
    @commands.slash_command(name="database_stats", description="Get database statistics")
    @discord.default_permissions(administrator=True)
    async def database_stats(self, ctx: discord.ApplicationContext):
        """Get database statistics"""
        
        async with aiosqlite.connect(self.bot.db_path) as db:
            # Get role embed count
            async with db.execute('SELECT COUNT(*) FROM role_embeds') as cursor:
                role_embed_count = (await cursor.fetchone())[0]
            
            # Get JSON embed count
            async with db.execute('SELECT COUNT(*) FROM json_embeds') as cursor:
                json_embed_count = (await cursor.fetchone())[0]
            
            # Get total embeds for this guild
            async with db.execute('SELECT COUNT(*) FROM role_embeds WHERE guild_id = ?', (ctx.guild.id,)) as cursor:
                guild_role_embeds = (await cursor.fetchone())[0]
            
            async with db.execute('SELECT COUNT(*) FROM json_embeds WHERE guild_id = ?', (ctx.guild.id,)) as cursor:
                guild_json_embeds = (await cursor.fetchone())[0]
        
        embed = discord.Embed(
            title="📊 Database Statistics",
            color=discord.Color.blue()
        )
        
        embed.add_field(name="Total Role Embeds", value=str(role_embed_count), inline=True)
        embed.add_field(name="Total JSON Embeds", value=str(json_embed_count), inline=True)
        embed.add_field(name="This Server's Role Embeds", value=str(guild_role_embeds), inline=True)
        embed.add_field(name="This Server's JSON Embeds", value=str(guild_json_embeds), inline=True)
        embed.add_field(name="Database File", value=self.bot.db_path, inline=False)
        
        await ctx.respond(embed=embed, ephemeral=True)

def setup(bot):
    bot.add_cog(UtilityCog(bot))