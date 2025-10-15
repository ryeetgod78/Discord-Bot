# Watermello Discord Bot

A modular Discord bot with advanced features including role embed buttons and JSON embeds with local database persistence.

## Features

### 🎭 Role Embed System
- Create interactive role assignment embeds with buttons
- Add/remove role buttons dynamically
- Persistent button functionality across bot restarts
- Support for custom button labels and colors

### 📝 JSON Embed System
- Create updatable embeds stored in local SQLite database
- Update embeds without recreating messages
- Add/remove fields dynamically
- Support for thumbnails, images, and footers
- Guild-specific embed management

### 🔧 Utility Features
- Server information commands
- Bot statistics and health checks
- Comprehensive help system
- Database statistics for administrators

## Setup

### Prerequisites
- Python 3.8 or higher
- Discord Bot Token
- Discord Server with appropriate permissions

### Installation

1. **Clone or download the bot files**

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   - Copy `.env.example` to `.env`
   - Add your Discord bot token:
     ```
     DISCORD_BOT_TOKEN=your_bot_token_here
     DISCORD_GUILD_ID=your_guild_id_here
     ```

4. **Run the bot:**
   ```bash
   python bot.py
   ```

### Bot Permissions
The bot requires the following permissions:
- Send Messages
- Manage Messages
- Manage Roles
- Use Slash Commands
- Embed Links
- Read Message History

## Usage

### Role Embed Commands

#### Create Role Embed
```
/create_role_embed title:Choose Your Roles description:Select roles that interest you color:blue roles:Member,VIP,Moderator
```

#### Add Role Button
```
/add_role_button message_id:123456789012345678 role_name:VIP button_label:Get VIP
```

#### Remove Role Button
```
/remove_role_button message_id:123456789012345678 role_name:Member
```

### JSON Embed Commands

#### Create JSON Embed
```
/create_json_embed name:server_rules title:Server Rules description:Please follow these rules color:red fields:[{"name":"Rule 1","value":"Be respectful","inline":false}] footer:Last updated by staff
```

#### Update JSON Embed
```
/update_json_embed name:server_rules title:Updated Server Rules description:New rules are in effect color:green
```

#### Add Field to JSON Embed
```
/update_json_embed name:server_rules add_field:{"name":"Rule 2","value":"No spam","inline":false}
```

#### Remove Field from JSON Embed
```
/update_json_embed name:server_rules remove_field:Rule 1
```

#### List JSON Embeds
```
/list_json_embeds
```

#### Delete JSON Embed
```
/delete_json_embed name:server_rules delete_message:true
```

### Utility Commands

- `/ping` - Check bot latency
- `/server_info` - Get server information
- `/bot_info` - Get bot information
- `/help` - Show help menu
- `/help role` - Role embed help
- `/help json` - JSON embed help
- `/database_stats` - Database statistics (Admin only)

## Database

The bot uses SQLite for local data persistence. The database file (`bot_database.db`) is created automatically and contains:

- **role_embeds** - Stores role embed data and button configurations
- **json_embeds** - Stores JSON embed data and update history

## Color Options

Available colors for embeds:
- `red`, `blue`, `green`, `yellow`, `purple`, `orange`, `pink`, `teal`
- `dark_blue`, `dark_green`, `gold`, `random`

## JSON Field Format

When using fields in JSON embeds, use this format:
```json
[
  {
    "name": "Field Name",
    "value": "Field Value",
    "inline": false
  }
]
```

## Troubleshooting

### Common Issues

1. **Bot not responding to slash commands:**
   - Ensure the bot has the necessary permissions
   - Check if slash commands are synced (bot will show sync status on startup)

2. **Role buttons not working:**
   - Ensure the bot's role is higher than the roles it's trying to assign
   - Check that the bot has "Manage Roles" permission

3. **Database errors:**
   - Ensure the bot has write permissions in its directory
   - Check if the database file is corrupted

### Support

For issues or questions, contact the developer: **_Watermello**

## License

This project is licensed under the MIT License - see the LICENSE file for details.