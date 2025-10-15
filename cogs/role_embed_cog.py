import discord
from discord.ext import commands
import json
import aiosqlite
from typing import List, Dict, Any

class RoleEmbedCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.slash_command(name="create_role_embed", description="Create a role assignment embed with buttons")
    @discord.default_permissions(manage_roles=True)
    async def create_role_embed(
        self,
        ctx: discord.ApplicationContext,
        title: str,
        description: str,
        color: str = "blue",
        roles: str = None
    ):
        """Create a role assignment embed with buttons"""
        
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
        embed.set_footer(text="Click the buttons below to assign/remove roles")
        
        # Parse roles if provided
        role_buttons = []
        if roles:
            role_list = [role.strip() for role in roles.split(',')]
            for role_name in role_list:
                # Find role by name
                role = discord.utils.get(ctx.guild.roles, name=role_name)
                if role:
                    button = RoleButton(role, role_name)
                    role_buttons.append(button)
                else:
                    await ctx.respond(f"Role '{role_name}' not found!", ephemeral=True)
                    return
        
        # Create view with buttons
        view = RoleView(role_buttons)
        
        # Send embed
        message = await ctx.respond(embed=embed, view=view)
        
        # Store in database
        await self.store_role_embed(
            message.id,
            ctx.channel.id,
            ctx.guild.id,
            embed.to_dict(),
            [{"role_id": button.role.id, "role_name": button.role.name, "label": button.label} for button in role_buttons]
        )
    
    @commands.slash_command(name="add_role_button", description="Add a role button to an existing role embed")
    @discord.default_permissions(manage_roles=True)
    async def add_role_button(
        self,
        ctx: discord.ApplicationContext,
        message_id: str,
        role_name: str,
        button_label: str = None
    ):
        """Add a role button to an existing role embed"""
        
        try:
            message_id = int(message_id)
        except ValueError:
            await ctx.respond("Invalid message ID!", ephemeral=True)
            return
        
        # Find the message
        try:
            message = await ctx.channel.fetch_message(message_id)
        except discord.NotFound:
            await ctx.respond("Message not found!", ephemeral=True)
            return
        
        # Find the role
        role = discord.utils.get(ctx.guild.roles, name=role_name)
        if not role:
            await ctx.respond(f"Role '{role_name}' not found!", ephemeral=True)
            return
        
        # Get existing embed data
        embed_data = await self.get_role_embed(message_id)
        if not embed_data:
            await ctx.respond("This message is not a role embed!", ephemeral=True)
            return
        
        # Create new button
        button_label = button_label or role_name
        new_button = RoleButton(role, button_label)
        
        # Get existing view
        view = message.components[0] if message.components else RoleView([])
        view.add_item(new_button)
        
        # Update message
        await message.edit(view=view)
        
        # Update database
        await self.update_role_embed_buttons(message_id, new_button)
        
        await ctx.respond(f"Added role button for '{role_name}'!", ephemeral=True)
    
    @commands.slash_command(name="remove_role_button", description="Remove a role button from a role embed")
    @discord.default_permissions(manage_roles=True)
    async def remove_role_button(
        self,
        ctx: discord.ApplicationContext,
        message_id: str,
        role_name: str
    ):
        """Remove a role button from a role embed"""
        
        try:
            message_id = int(message_id)
        except ValueError:
            await ctx.respond("Invalid message ID!", ephemeral=True)
            return
        
        # Find the message
        try:
            message = await ctx.channel.fetch_message(message_id)
        except discord.NotFound:
            await ctx.respond("Message not found!", ephemeral=True)
            return
        
        # Get existing embed data
        embed_data = await self.get_role_embed(message_id)
        if not embed_data:
            await ctx.respond("This message is not a role embed!", ephemeral=True)
            return
        
        # Remove button from database
        success = await self.remove_role_embed_button(message_id, role_name)
        if not success:
            await ctx.respond(f"Role button for '{role_name}' not found!", ephemeral=True)
            return
        
        # Rebuild view without the removed button
        roles_data = json.loads(embed_data['roles_data'])
        remaining_buttons = []
        
        for role_data in roles_data:
            if role_data['role_name'] != role_name:
                role = ctx.guild.get_role(role_data['role_id'])
                if role:
                    button = RoleButton(role, role_data['label'])
                    remaining_buttons.append(button)
        
        view = RoleView(remaining_buttons)
        await message.edit(view=view)
        
        await ctx.respond(f"Removed role button for '{role_name}'!", ephemeral=True)
    
    async def store_role_embed(self, message_id: int, channel_id: int, guild_id: int, embed_data: dict, roles_data: List[Dict[str, Any]]):
        """Store role embed data in database"""
        async with aiosqlite.connect(self.bot.db_path) as db:
            await db.execute('''
                INSERT OR REPLACE INTO role_embeds 
                (message_id, channel_id, guild_id, embed_data, roles_data)
                VALUES (?, ?, ?, ?, ?)
            ''', (message_id, channel_id, guild_id, json.dumps(embed_data), json.dumps(roles_data)))
            await db.commit()
    
    async def get_role_embed(self, message_id: int):
        """Get role embed data from database"""
        async with aiosqlite.connect(self.bot.db_path) as db:
            async with db.execute('SELECT * FROM role_embeds WHERE message_id = ?', (message_id,)) as cursor:
                row = await cursor.fetchone()
                if row:
                    return {
                        'id': row[0],
                        'message_id': row[1],
                        'channel_id': row[2],
                        'guild_id': row[3],
                        'embed_data': row[4],
                        'roles_data': row[5]
                    }
                return None
    
    async def update_role_embed_buttons(self, message_id: int, new_button: 'RoleButton'):
        """Update role embed buttons in database"""
        embed_data = await self.get_role_embed(message_id)
        if embed_data:
            roles_data = json.loads(embed_data['roles_data'])
            roles_data.append({
                'role_id': new_button.role.id,
                'role_name': new_button.role.name,
                'label': new_button.label
            })
            
            async with aiosqlite.connect(self.bot.db_path) as db:
                await db.execute('''
                    UPDATE role_embeds SET roles_data = ? WHERE message_id = ?
                ''', (json.dumps(roles_data), message_id))
                await db.commit()
    
    async def remove_role_embed_button(self, message_id: int, role_name: str):
        """Remove a role button from database"""
        embed_data = await self.get_role_embed(message_id)
        if embed_data:
            roles_data = json.loads(embed_data['roles_data'])
            original_length = len(roles_data)
            roles_data = [role for role in roles_data if role['role_name'] != role_name]
            
            if len(roles_data) < original_length:
                async with aiosqlite.connect(self.bot.db_path) as db:
                    await db.execute('''
                        UPDATE role_embeds SET roles_data = ? WHERE message_id = ?
                    ''', (json.dumps(roles_data), message_id))
                    await db.commit()
                return True
        return False

class RoleButton(discord.ui.Button):
    def __init__(self, role: discord.Role, label: str = None):
        super().__init__(
            label=label or role.name,
            style=discord.ButtonStyle.primary,
            custom_id=f"role_{role.id}"
        )
        self.role = role
    
    async def callback(self, interaction: discord.Interaction):
        member = interaction.user
        
        if self.role in member.roles:
            await member.remove_roles(self.role)
            await interaction.response.send_message(f"Removed role {self.role.name}!", ephemeral=True)
        else:
            await member.add_roles(self.role)
            await interaction.response.send_message(f"Added role {self.role.name}!", ephemeral=True)

class RoleView(discord.ui.View):
    def __init__(self, buttons: List[RoleButton]):
        super().__init__(timeout=None)
        for button in buttons:
            self.add_item(button)
    
    def add_item(self, item):
        """Override to add items dynamically"""
        super().add_item(item)

def setup(bot):
    bot.add_cog(RoleEmbedCog(bot))