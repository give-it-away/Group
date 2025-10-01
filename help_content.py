"""
Help content for different bot modules
"""

def get_help_content(callback_data):
    """Return help content based on callback data"""
    
    help_contents = {
        "help_admin": """
🔧 **Admin Commands**

**Basic Admin Commands:**
• `/ban <user_id> [reason]` - Ban a user
• `/unban <user_id>` - Unban a user
• `/mute <user_id> [duration] [reason]` - Mute a user
• `/unmute <user_id>` - Unmute a user
• `/kick <user_id> [reason]` - Kick a user
• `/promote <user_id>` - Promote to admin
• `/demote <user_id>` - Demote from admin

**Group Settings:**
• `/setrules <rules>` - Set group rules
• `/setdescription <text>` - Set group description
• `/settitle <title>` - Set group title

**Note:** You must be an admin to use these commands.
        """,
        
        "help_bans": """
🚫 **Ban Management**

**Ban Commands:**
• `/ban <user_id> [reason]` - Ban a user permanently
• `/tban <user_id> <time> [reason]` - Temporarily ban a user
• `/unban <user_id>` - Remove ban from user
• `/kickme` - Kick yourself from the group
• `/banme` - Ban yourself from the group

**Examples:**
• `/ban 123456789 spamming`
• `/tban 123456789 1d advertising`
• `/unban 123456789`

**Time formats:** s, m, h, d (seconds, minutes, hours, days)
        """,
        
        "help_warnings": """
⚠️ **Warning System**

**Warning Commands:**
• `/warn <user_id> [reason]` - Warn a user
• `/warns <user_id>` - Check user's warnings
• `/resetwarns <user_id>` - Reset user's warnings
• `/rmwarn <user_id>` - Remove last warning

**Settings:**
• `/warnlimit <number>` - Set warning limit
• `/strongwarn <on/off>` - Enable/disable strong warnings

**Default:** 3 warnings = automatic ban
        """,
        
        "help_mute": """
🔇 **Mute Management**

**Mute Commands:**
• `/mute <user_id> [time] [reason]` - Mute a user
• `/unmute <user_id>` - Unmute a user
• `/tmute <user_id> <time> [reason]` - Temporarily mute

**Examples:**
• `/mute 123456789 10m spamming`
• `/tmute 123456789 1h being rude`
• `/unmute 123456789`

**Time formats:** s, m, h, d (seconds, minutes, hours, days)
        """,
        
        "help_greetings": """
👋 **Greetings & Goodbye**

**Welcome Commands:**
• `/setwelcome <message>` - Set welcome message
• `/welcome` - Check current welcome message
• `/resetwelcome` - Reset to default welcome
• `/cleanwelcome <on/off>` - Auto-delete welcome messages

**Goodbye Commands:**
• `/setgoodbye <message>` - Set goodbye message
• `/goodbye` - Check current goodbye message
• `/resetgoodbye` - Reset goodbye message

**Variables:**
• `{first}` - User's first name
• `{last}` - User's last name
• `{fullname}` - User's full name
• `{username}` - User's username
• `{mention}` - Mention the user
• `{id}` - User's ID
• `{chatname}` - Chat name
        """,
        
        "help_filters": """
🔍 **Message Filters**

**Filter Commands:**
• `/filter <keyword> <reply>` - Add a filter
• `/stop <keyword>` - Remove a filter
• `/filters` - List all filters
• `/clearfilters` - Remove all filters

**Examples:**
• `/filter hello Hello there!`
• `/filter rules Please read /rules`
• `/stop hello`

**Advanced:**
• Filters support markdown formatting
• Use `{first}`, `{last}`, `{username}` in replies
• Filters are case-insensitive
        """,
        
        "help_notes": """
📝 **Notes System**

**Note Commands:**
• `/save <notename> <content>` - Save a note
• `/get <notename>` - Get a note
• `/clear <notename>` - Delete a note
• `/notes` - List all notes
• `/clearnotes` - Delete all notes

**Examples:**
• `/save rules Check out our rules!`
• `/get rules`
• `/clear rules`

**Features:**
• Notes support markdown formatting
• Use `#notename` to quickly get notes
• Notes are group-specific
        """,
        
        "help_rules": """
📋 **Rules Management**

**Rules Commands:**
• `/rules` - Show group rules
• `/setrules <rules>` - Set new rules (admin only)
• `/clearrules` - Clear all rules (admin only)

**Examples:**
• `/setrules 1. Be respectful\n2. No spam\n3. Follow ToS`

**Features:**
• Rules support markdown formatting
• Can be accessed by any member
• Automatically shown in welcome messages
        """,
        
        "help_misc": """
🔧 **Miscellaneous Commands**

**Info Commands:**
• `/id` - Get your user ID and chat ID
• `/ping` - Check bot response time
• `/echo <text>` - Make bot repeat text
• `/random` - Get a random number

**Utility:**
• `/chatid` - Get current chat ID
• `/userid` - Get your user ID
• `/info <user>` - Get user information
• `/stats` - Bot statistics

**Fun:**
• `/dice` - Roll a dice
• `/coinflip` - Flip a coin
        """,
        
        "help_antiflood": """
🌊 **Anti-Flood Protection**

**Flood Commands:**
• `/setflood <number>` - Set flood limit
• `/flood` - Check current flood settings
• `/setfloodmode <mode>` - Set flood action

**Flood Modes:**
• `ban` - Ban flooding users
• `kick` - Kick flooding users
• `mute` - Mute flooding users
• `tban` - Temporarily ban
• `tmute` - Temporarily mute

**Example:**
• `/setflood 5` - Max 5 messages in 10 seconds
• `/setfloodmode mute`
        """,
        
        "help_locks": """
🔒 **Chat Locks**

**Lock Commands:**
• `/lock <type>` - Lock a message type
• `/unlock <type>` - Unlock a message type
• `/locks` - List current locks
• `/locktypes` - Show available lock types

**Lock Types:**
• `msg` - All messages
• `media` - Photos, videos, documents
• `sticker` - Stickers
• `gif` - GIFs and animations
• `url` - Links and URLs
• `bots` - Adding bots
• `forward` - Forwarded messages
• `game` - Game scores
• `location` - Location sharing

**Examples:**
• `/lock sticker`
• `/unlock media`
        """,
        
        "help_pin": """
📌 **Pin Management**

**Pin Commands:**
• `/pin [reply to message]` - Pin a message
• `/unpin` - Unpin the last pinned message
• `/unpinall` - Unpin all messages
• `/pinned` - Get current pinned message

**Settings:**
• `/antichannelpin <on/off>` - Auto-unpin channel messages
• `/cleanlinked <on/off>` - Delete linked channel messages

**Note:** Requires admin permissions with pin message rights.
        """,
        
        "help_purges": """
🧹 **Message Purging**

**Purge Commands:**
• `/purge [reply to message]` - Delete messages from replied message to latest
• `/del [reply to message]` - Delete a specific message
• `/spurge <number>` - Delete last X messages

**Examples:**
• Reply to a message and use `/purge`
• `/spurge 10` - Delete last 10 messages
• Reply to spam and use `/del`

**Note:** Requires admin permissions.
        """,
        
        "help_reports": """
📢 **Report System**

**Report Commands:**
• `/report [reply to message]` - Report a message to admins
• `/reports <on/off>` - Enable/disable reports
• `@admin` - Quick report (if enabled)

**Admin Commands:**
• `/reports` - Check report settings
• `/reports on` - Enable reports
• `/reports off` - Disable reports

**Features:**
• Reports are sent to all admins
• Anonymous reporting option
• Spam protection for reports
        """,
        
        "help_captcha": """
🔐 **CAPTCHA Verification**

**CAPTCHA Commands:**
• `/captcha <on/off>` - Enable/disable CAPTCHA
• `/captchamode <mode>` - Set CAPTCHA mode
• `/captchatime <seconds>` - Set verification time

**CAPTCHA Modes:**
• `math` - Simple math problems
• `text` - Text-based verification
• `button` - Button click verification

**Settings:**
• Default time: 120 seconds
• Failed verification = kick
• Bypass for admins
        """,
        
        "help_clean": """
🧽 **Clean Commands**

**Clean Command Settings:**
• `/cleancommand <on/off>` - Auto-delete command messages
• `/cleanservice <on/off>` - Delete service messages
• `/cleanlinked <on/off>` - Delete linked channel messages

**What gets cleaned:**
• Bot commands (when enabled)
• Join/leave messages
• Pin notifications
• Channel linked messages

**Note:** Helps keep chat clean and focused.
        """,
        
        "help_cleanservice": """
🧼 **Clean Service Messages**

**Service Message Cleaning:**
• `/cleanservice <on/off>` - Toggle service message deletion
• `/cleanlinked <on/off>` - Delete linked channel messages

**Cleaned Messages:**
• User joined/left notifications
• User was added/removed
• Group title/photo changed
• Pinned message notifications
• Channel linked messages

**Benefits:**
• Cleaner chat appearance
• Less notification spam
• Focus on actual conversations
        """,
        
        "help_languages": """
🌐 **Multi-Language Support**

**Language Commands:**
• `/setlang <code>` - Set chat language
• `/lang` - Check current language
• `/langs` - List available languages

**Available Languages:**
• `en` - English
• `hi` - Hindi
• `es` - Spanish
• `fr` - French
• `de` - German
• `pt` - Portuguese
• `ru` - Russian

**Example:**
• `/setlang hi` - Set to Hindi
        """,
        
        "help_approval": """
✅ **User Approval System**

**Approval Commands:**
• `/approve [reply/username/ID]` - Approve a user
• `/unapprove [reply/username/ID]` - Remove approval
• `/approved` - List approved users
• `/approval <on/off>` - Toggle approval mode

**Features:**
• Approved users bypass restrictions
• Immune to antiflood
• Can use locked features
• Admin-level message permissions

**Use cases:**
• Trusted community members
• Moderators without admin
• VIP users
        """,
        
        "help_blocklists": """
🚫 **Blocklists**

**Blocklist Commands:**
• `/blacklist <trigger>` - Add to blacklist
• `/unblacklist <trigger>` - Remove from blacklist
• `/blacklists` - Show blacklisted words
• `/blacklistmode <mode>` - Set action mode

**Modes:**
• `delete` - Delete message only
• `warn` - Warn the user
• `mute` - Mute the user
• `kick` - Kick the user
• `ban` - Ban the user

**Examples:**
• `/blacklist badword`
• `/blacklistmode warn`
        """,
        
        "help_connections": """
🔗 **Chat Connections**

**Connection Commands:**
• `/connect <chat_id>` - Connect to a chat
• `/disconnect` - Disconnect from chat
• `/connection` - Check connection status
• `/helpconnect` - Connection help

**Features:**
• Manage multiple chats from one place
• Use admin commands remotely
• Check settings across chats
• Requires admin in both chats

**Security:**
• Only works for admins
• Secure connection verification
• Automatic timeout
        """,
        
        "help_federations": """
🏛️ **Federation System**

**Federation Commands:**
• `/newfed <name>` - Create federation
• `/delfed` - Delete federation
• `/joinfed <fed_id>` - Join federation
• `/leavefed` - Leave federation
• `/fpromote <user>` - Promote fed admin
• `/fdemote <user>` - Demote fed admin
• `/fban <user>` - Federation ban
• `/funban <user>` - Federation unban

**Features:**
• Share banlists across groups
• Coordinated moderation
• Multi-chat management
• Fed admin hierarchy
        """,
        
        "help_disabling": """
🔇 **Command Disabling**

**Disable Commands:**
• `/disable <command>` - Disable a command
• `/enable <command>` - Enable a command
• `/disabled` - List disabled commands
• `/enableall` - Enable all commands

**Examples:**
• `/disable pin` - Disable pin command
• `/enable ban` - Enable ban command

**Features:**
• Per-chat command control
• Admin-only disabling
• Core commands protected
• Granular permission control
        """,
        
        "help_importexport": """
📦 **Import/Export Settings**

**Export Commands:**
• `/export` - Export chat settings
• `/import` - Import settings from file

**What's exported:**
• Welcome/goodbye messages
• Rules and notes
• Blacklists and filters
• Chat locks and settings

**Features:**
• JSON format export
• Easy backup creation
• Cross-chat migration
• Selective importing

**Security:**
• Admin-only operation
• Validation checks
• Rollback support
        """,
        
        "help_logchannels": """
📊 **Log Channels**

**Log Commands:**
• `/logchannel` - Set current chat as log
• `/unlogchannel` - Remove log channel
• `/logchannel <channel_id>` - Set specific channel

**What gets logged:**
• Admin actions (bans, mutes, etc.)
• User reports
• Filter triggers
• Automatic moderation

**Setup:**
1. Create a channel
2. Add bot as admin
3. Use `/logchannel` in your group
4. Bot will send logs to channel
        """,
        
        "help_antiraid": """
🛡️ **Anti-Raid Protection**

**Raid Protection:**
• `/raid` - Enable raid mode
• `/unraid` - Disable raid mode
• `/raidmode <mode>` - Set raid action
• `/raidtime <minutes>` - Set raid duration

**Raid Modes:**
• `kick` - Kick new users
• `ban` - Ban new users
• `mute` - Mute new users

**Features:**
• Automatic detection
• Configurable sensitivity
• Temporary protection
• Admin bypass

**Triggers:**
• Multiple joins in short time
• Mass user addition
• Suspicious patterns
        """,
        
        "help_topics": """
🗂️ **Forum Topics (Groups 2.0)**

**Topic Commands:**
• `/opentopic` - Open current topic
• `/closetopic` - Close current topic
• `/hidetopic` - Hide current topic
• `/unhindetopic` - Unhide current topic

**Topic Management:**
• `/topicinfo` - Get topic information
• `/edittopic <name>` - Edit topic name

**Features:**
• Works in supergroups with topics
• Organized discussions
• Topic-specific moderation
• Enhanced group structure

**Note:** Only works in groups with topics enabled.
        """,
        
        "help_privacy": """
🔐 **Privacy Settings**

**Privacy Commands:**
• `/privacy` - Check privacy settings
• `/gdpr` - Request data export
• `/purgedata` - Delete your data

**Data Protection:**
• Minimal data collection
• User consent required
• Data export available
• Right to deletion

**What we store:**
• User IDs for functionality
• Chat settings and preferences
• Admin logs (if enabled)
• Notes and filters

**Your rights:**
• Access your data
• Correct inaccuracies
• Delete your data
• Data portability
        """,
        
        "help_formatting": """
✨ **Text Formatting**

**Markdown Support:**
• `*bold*` - **bold text**
• `_italic_` - *italic text*
• `` `code` `` - `inline code`
• `[text](url)` - [clickable links](https://example.com)

**Special formatting:**
• `**bold**` - **bold**
• `__italic__` - *italic*
• `~~strikethrough~~` - ~~strikethrough~~
• `||spoiler||` - ||spoiler text||

**Code blocks:**
• Use triple backticks for code blocks
• Support for syntax highlighting
        """,
        
        "help_custom": """
⭐ **Custom Instances**

**Custom Features:**
• Private bot instances available
• Enhanced customization options  
• Priority support included
• Advanced admin controls

**Contact:**
• Visit our website for more info
• Custom pricing available
• Enterprise solutions
        """
    }
    
    return help_contents.get(callback_data, None)
