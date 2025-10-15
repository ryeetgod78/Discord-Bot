import discord
from discord.ext import commands
import json
import aiosqlite
from datetime import datetime
from typing import Dict, Any, Optional

class JsonEmbedCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.slash_command(name="create_json_embed", description="Create a JSON embed that can be updated")
    @discord.default_permissions(manage_messages=True)
    async def create_json_embed(
        self,
        ctx: discord.ApplicationContext,
        name: str,
        title: str,
        description: str = "",
        color: str = "blue",
        fields: str = None,
        footer: str = None,
        thumbnail: str = None,
        image: str = None
    ):
        """Create a JSON embed that can be updated later"""
        
        # Color mapping
        color_map = {
            "red": discord.Color.red(),
            "blue": discord.Color.blue(),
            "green": discord.Color.green(),
            "yellow": discord.Color.yellow(),
            "purple": discord.Color.purple(),
            "orange": discord.Color.orange(),
            "pink": discord.Color.magenta(),
            "teal": discord.Color.teal(),
            "dark_blue": discord.Color.dark_blue(),
            "dark_green": discord.Color.dark_green(),
            "gold": discord.Color.gold(),
            "random": discord.Color.random()
        }
        
        embed_color = color_map.get(color.lower(), discord.Color.blue())
        
        # Create embed
        embed = discord.Embed(
            title=title,
            description=description,
            color=embed_color
        )
        
        # Add fields if provided
        if fields:
            try:
                fields_data = json.loads(fields)
                for field in fields_data:
                    embed.add_field(
                        name=field.get('name', ''),
                        value=field.get('value', ''),
                        inline=field.get('inline', False)
                    )
            except json.JSONDecodeError:
                await ctx.respond("Invalid JSON format for fields! Use: [{\"name\": \"Field Name\", \"value\": \"Field Value\", \"inline\": false}]", ephemeral=True)
                return
        
        # Add footer
        if footer:
            embed.set_footer(text=footer)
        
        # Add thumbnail
        if thumbnail:
            embed.set_thumbnail(url=thumbnail)
        
        # Add image
        if image:
            embed.set_image(url=image)
        
        # Send embed
        message = await ctx.respond(embed=embed)
        
        # Store in database
        await self.store_json_embed(
            name,
            ctx.guild.id,
            ctx.channel.id,
            message.id,
            embed.to_dict()
        )
        
        await ctx.respond(f"Created JSON embed '{name}'! Use `/update_json_embed` to modify it.", ephemeral=True)
    
    @commands.slash_command(name="update_json_embed", description="Update an existing JSON embed")
    @discord.default_permissions(manage_messages=True)
    async def update_json_embed(
        self,
        ctx: discord.ApplicationContext,
        name: str,
        title: str = None,
        description: str = None,
        color: str = None,
        fields: str = None,
        footer: str = None,
        thumbnail: str = None,
        image: str = None,
        add_field: str = None,
        remove_field: str = None
    ):
        """Update an existing JSON embed"""
        
        # Get existing embed data
        embed_data = await self.get_json_embed(name, ctx.guild.id)
        if not embed_data:
            await ctx.respond(f"JSON embed '{name}' not found!", ephemeral=True)
            return
        
        # Parse existing embed
        try:
            current_embed = discord.Embed.from_dict(json.loads(embed_data['embed_data']))
        except (json.JSONDecodeError, KeyError):
            await ctx.respond("Error parsing existing embed data!", ephemeral=True)
            return
        
        # Update fields
        if title is not None:
            current_embed.title = title
        
        if description is not None:
            current_embed.description = description
        
        if color is not None:
            color_map = {
                "red": discord.Color.red(),
                "blue": discord.Color.blue(),
                "green": discord.Color.green(),
                "yellow": discord.Color.yellow(),
                "purple": discord.Color.purple(),
                "orange": discord.Color.orange(),
                "pink": discord.Color.magenta(),
                "teal": discord.Color.teal(),
                "dark_blue": discord.Color.dark_blue(),
                "dark_green": discord.Color.dark_green(),
                "gold": discord.Color.gold(),
                "random": discord.Color.random()
            }
            current_embed.color = color_map.get(color.lower(), current_embed.color)
        
        if fields is not None:
            # Replace all fields
            current_embed.clear_fields()
            try:
                fields_data = json.loads(fields)
                for field in fields_data:
                    current_embed.add_field(
                        name=field.get('name', ''),
                        value=field.get('value', ''),
                        inline=field.get('inline', False)
                    )
            except json.JSONDecodeError:
                await ctx.respond("Invalid JSON format for fields!", ephemeral=True)
                return
        
        if add_field is not None:
            # Add a single field
            try:
                field_data = json.loads(add_field)
                current_embed.add_field(
                    name=field_data.get('name', ''),
                    value=field_data.get('value', ''),
                    inline=field_data.get('inline', False)
                )
            except json.JSONDecodeError:
                await ctx.respond("Invalid JSON format for add_field! Use: {\"name\": \"Field Name\", \"value\": \"Field Value\", \"inline\": false}", ephemeral=True)
                return
        
        if remove_field is not None:
            # Remove field by name
            fields_to_keep = [field for field in current_embed.fields if field.name != remove_field]
            current_embed.clear_fields()
            for field in fields_to_keep:
                current_embed.add_field(
                    name=field.name,
                    value=field.value,
                    inline=field.inline
                )
        
        if footer is not None:
            current_embed.set_footer(text=footer)
        
        if thumbnail is not None:
            current_embed.set_thumbnail(url=thumbnail)
        
        if image is not None:
            current_embed.set_image(url=image)
        
        # Update the message
        try:
            channel = self.bot.get_channel(embed_data['channel_id'])
            message = await channel.fetch_message(embed_data['message_id'])
            await message.edit(embed=current_embed)
        except (discord.NotFound, discord.HTTPException) as e:
            await ctx.respond(f"Error updating message: {str(e)}", ephemeral=True)
            return
        
        # Update database
        await self.update_json_embed(name, ctx.guild.id, current_embed.to_dict())
        
        await ctx.respond(f"Updated JSON embed '{name}'!", ephemeral=True)
    
    @commands.slash_command(name="list_json_embeds", description="List all JSON embeds in this server")
    async def list_json_embeds(self, ctx: discord.ApplicationContext):
        """List all JSON embeds in the current server"""
        
        embeds = await self.get_all_json_embeds(ctx.guild.id)
        
        if not embeds:
            await ctx.respond("No JSON embeds found in this server!", ephemeral=True)
            return
        
        embed_list = discord.Embed(
            title="JSON Embeds in this Server",
            color=discord.Color.blue()
        )
        
        for embed_data in embeds:
            embed_list.add_field(
                name=embed_data['name'],
                value=f"Channel: <#{embed_data['channel_id']}>\nCreated: {embed_data['created_at']}",
                inline=False
            )
        
        await ctx.respond(embed=embed_list, ephemeral=True)
    
    @commands.slash_command(name="delete_json_embed", description="Delete a JSON embed")
    @discord.default_permissions(manage_messages=True)
    async def delete_json_embed(
        self,
        ctx: discord.ApplicationContext,
        name: str,
        delete_message: bool = False
    ):
        """Delete a JSON embed"""
        
        embed_data = await self.get_json_embed(name, ctx.guild.id)
        if not embed_data:
            await ctx.respond(f"JSON embed '{name}' not found!", ephemeral=True)
            return
        
        # Delete the message if requested
        if delete_message:
            try:
                channel = self.bot.get_channel(embed_data['channel_id'])
                message = await channel.fetch_message(embed_data['message_id'])
                await message.delete()
            except (discord.NotFound, discord.HTTPException):
                pass  # Message might already be deleted
        
        # Remove from database
        await self.delete_json_embed_from_db(name, ctx.guild.id)
        
        await ctx.respond(f"Deleted JSON embed '{name}'!", ephemeral=True)
    
    @commands.slash_command(name="json_embed_info", description="Get information about a JSON embed")
    async def json_embed_info(
        self,
        ctx: discord.ApplicationContext,
        name: str
    ):
        """Get detailed information about a JSON embed"""
        
        embed_data = await self.get_json_embed(name, ctx.guild.id)
        if not embed_data:
            await ctx.respond(f"JSON embed '{name}' not found!", ephemeral=True)
            return
        
        # Parse embed data
        try:
            embed_dict = json.loads(embed_data['embed_data'])
        except (json.JSONDecodeError, KeyError):
            await ctx.respond("Error parsing embed data!", ephemeral=True)
            return
        
        info_embed = discord.Embed(
            title=f"JSON Embed Info: {name}",
            color=discord.Color.blue()
        )
        
        info_embed.add_field(name="Title", value=embed_dict.get('title', 'None'), inline=False)
        info_embed.add_field(name="Description", value=embed_dict.get('description', 'None')[:1000], inline=False)
        info_embed.add_field(name="Channel", value=f"<#{embed_data['channel_id']}>", inline=True)
        info_embed.add_field(name="Message ID", value=str(embed_data['message_id']), inline=True)
        info_embed.add_field(name="Created", value=embed_data['created_at'], inline=True)
        info_embed.add_field(name="Updated", value=embed_data['updated_at'], inline=True)
        info_embed.add_field(name="Fields Count", value=str(len(embed_dict.get('fields', []))), inline=True)
        
        await ctx.respond(embed=info_embed, ephemeral=True)
    
    async def store_json_embed(self, name: str, guild_id: int, channel_id: int, message_id: int, embed_data: dict):
        """Store JSON embed data in database"""
        async with aiosqlite.connect(self.bot.db_path) as db:
            await db.execute('''
                INSERT OR REPLACE INTO json_embeds 
                (name, guild_id, channel_id, message_id, embed_data, updated_at)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (name, guild_id, channel_id, message_id, json.dumps(embed_data)))
            await db.commit()
    
    async def get_json_embed(self, name: str, guild_id: int):
        """Get JSON embed data from database"""
        async with aiosqlite.connect(self.bot.db_path) as db:
            async with db.execute('SELECT * FROM json_embeds WHERE name = ? AND guild_id = ?', (name, guild_id)) as cursor:
                row = await cursor.fetchone()
                if row:
                    return {
                        'id': row[0],
                        'name': row[1],
                        'guild_id': row[2],
                        'channel_id': row[3],
                        'message_id': row[4],
                        'embed_data': row[5],
                        'created_at': row[6],
                        'updated_at': row[7]
                    }
                return None
    
    async def get_all_json_embeds(self, guild_id: int):
        """Get all JSON embeds for a guild"""
        async with aiosqlite.connect(self.bot.db_path) as db:
            async with db.execute('SELECT * FROM json_embeds WHERE guild_id = ? ORDER BY created_at DESC', (guild_id,)) as cursor:
                rows = await cursor.fetchall()
                return [{
                    'id': row[0],
                    'name': row[1],
                    'guild_id': row[2],
                    'channel_id': row[3],
                    'message_id': row[4],
                    'embed_data': row[5],
                    'created_at': row[6],
                    'updated_at': row[7]
                } for row in rows]
    
    async def update_json_embed(self, name: str, guild_id: int, embed_data: dict):
        """Update JSON embed data in database"""
        async with aiosqlite.connect(self.bot.db_path) as db:
            await db.execute('''
                UPDATE json_embeds 
                SET embed_data = ?, updated_at = CURRENT_TIMESTAMP
                WHERE name = ? AND guild_id = ?
            ''', (json.dumps(embed_data), name, guild_id))
            await db.commit()
    
    async def delete_json_embed_from_db(self, name: str, guild_id: int):
        """Delete JSON embed from database"""
        async with aiosqlite.connect(self.bot.db_path) as db:
            await db.execute('DELETE FROM json_embeds WHERE name = ? AND guild_id = ?', (name, guild_id))
            await db.commit()

def setup(bot):
    bot.add_cog(JsonEmbedCog(bot))