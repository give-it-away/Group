import logging
import os
from functools import wraps
from telegram import Update, ChatPermissions, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler
from datetime import datetime, timedelta
import sqlite3
import random
from telegram.constants import ParseMode
import asyncio

# Import our modules
from database import setup_database, get_group, log_admin_action, get_cleanmode
from help_content import get_help_content
from admin_utils import is_admin

# Bot Token - get from environment variable
BOT_TOKEN = os.getenv("BOT_TOKEN", "7591250729:AAGXwgen1FWi3EB__T0Qsr5UTjU3jxPXjG8")

# Default messages
DEFAULT_WELCOME_MESSAGE = "Welcome {user} to {chat}!\nPlease read the rules using /rules"
DEFAULT_RULES = "1. Be respectful\n2. No spam\n3. No NSFW content\n4. No advertising without permission"

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Language support
LANGUAGES = {
    'en': {
        'about': "🤖 *Group Management Bot*\nCreated by: YourName\nFeatures: Moderation, Filters, Logging, and more!",
        'id': "Your ID: {uid}\nChat ID: {cid}",
        'ping': "🏓 Pong! {ms} ms",
        'echo': "{text}",
        'random': "🎲 Random: {value}",
    },
    'hi': {
        'about': "🤖 *ग्रुप मैनेजमेंट बोट*\nनिर्माता: YourName\nफीचर्स: मॉडरेशन, फ़िल्टर, लॉगिंग, और बहुत कुछ!",
        'id': "आपका ID: {uid}\nचैट ID: {cid}",
        'ping': "🏓 पिंg! {ms} ms",
        'echo': "{text}",
        'random': "🎲 रैंडम: {value}",
    }
}

def clean_command(func):
    """Decorator to clean command messages if clean mode is enabled"""
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        result = await func(update, context, *args, **kwargs)
        try:
            if update.message and get_cleanmode(update.effective_chat.id):
                await update.message.delete()
        except Exception:
            pass
        return result
    return wrapper

def t(chat_id, key, **kwargs):
    """Translation helper function"""
    lang = "en"  # Default language
    if key in LANGUAGES[lang]:
        text = LANGUAGES[lang][key]
        return text.format(**kwargs) if kwargs else text
    return key

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a message when the command /start is issued."""
    help_text = "👋 Welcome to Group Management Bot!\n\n"
    help_text += "I have lots of handy features, such as flood control, "
    help_text += "a warning system, a note keeping system, and even "
    help_text += "predetermined replies on certain keywords.\n\n"
    help_text += "All commands can be used with: / !"
    
    # Create buttons for different help categories
    keyboard = [
        [
            InlineKeyboardButton("Admin", callback_data="help_admin"),
            InlineKeyboardButton("Antiflood", callback_data="help_antiflood"),
            InlineKeyboardButton("AntiRaid", callback_data="help_antiraid")
        ],
        [
            InlineKeyboardButton("Approval", callback_data="help_approval"),
            InlineKeyboardButton("Bans", callback_data="help_bans"),
            InlineKeyboardButton("Blocklists", callback_data="help_blocklists")
        ],
        [
            InlineKeyboardButton("CAPTCHA", callback_data="help_captcha"),
            InlineKeyboardButton("Clean Command", callback_data="help_clean"),
            InlineKeyboardButton("Clean Service", callback_data="help_cleanservice")
        ],
        [
            InlineKeyboardButton("Connections", callback_data="help_connections"),
            InlineKeyboardButton("Disabling", callback_data="help_disabling"),
            InlineKeyboardButton("Federations", callback_data="help_federations")
        ],
        [
            InlineKeyboardButton("Filters", callback_data="help_filters"),
            InlineKeyboardButton("Formatting", callback_data="help_formatting"),
            InlineKeyboardButton("Greetings", callback_data="help_greetings")
        ],
        [
            InlineKeyboardButton("Import/Export", callback_data="help_importexport"),
            InlineKeyboardButton("Languages", callback_data="help_languages"),
            InlineKeyboardButton("Locks", callback_data="help_locks")
        ],
        [
            InlineKeyboardButton("Log Channels", callback_data="help_logchannels"),
            InlineKeyboardButton("Misc", callback_data="help_misc"),
            InlineKeyboardButton("Notes", callback_data="help_notes")
        ],
        [
            InlineKeyboardButton("Pin", callback_data="help_pin"),
            InlineKeyboardButton("Privacy", callback_data="help_privacy"),
            InlineKeyboardButton("Purges", callback_data="help_purges")
        ],
        [
            InlineKeyboardButton("Reports", callback_data="help_reports"),
            InlineKeyboardButton("Rules", callback_data="help_rules"),
            InlineKeyboardButton("Topics", callback_data="help_topics")
        ],
        [
            InlineKeyboardButton("Warnings", callback_data="help_warnings"),
            InlineKeyboardButton("⭐ Custom Instances", callback_data="help_custom")
        ]
    ]
    
    await update.message.reply_text(help_text, reply_markup=InlineKeyboardMarkup(keyboard))

@clean_command
async def commands(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show a quick command list for easy access."""
    commands_text = """🤖 **Quick Commands**

**👑 Admin Only:**
• `/ban` - Ban user (reply or user ID)
• `/mute` - Mute user (reply or user ID) 
• `/warn` - Warn user (reply or user ID)
• `/kick` - Kick user (reply or user ID)
• `/save <name> <text>` - Save a note
• `/filter <trigger> <response>` - Add filter

**📋 Everyone:**
• `/rules` - Show group rules
• `/notes` - List all notes
• `/get <note>` - Get a note
• `/id` - Get your ID
• `/ping` - Test bot

**ℹ️ More:**
• `/help` - Full help menu
• `/about` - Bot information

Reply to any message and use admin commands!"""
    
    await update.message.reply_text(commands_text, parse_mode=ParseMode.MARKDOWN)

@clean_command
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a message when the command /help is issued."""
    help_text = "👋 Welcome to Group Management Bot!\n\n"
    help_text += "I have lots of handy features, such as flood control, "
    help_text += "a warning system, a note keeping system, and even "
    help_text += "predetermined replies on certain keywords.\n\n"
    help_text += "All commands can be used with: / !"
    
    # Create buttons for different help categories
    keyboard = [
        [
            InlineKeyboardButton("Admin", callback_data="help_admin"),
            InlineKeyboardButton("Antiflood", callback_data="help_antiflood"),
            InlineKeyboardButton("AntiRaid", callback_data="help_antiraid")
        ],
        [
            InlineKeyboardButton("Approval", callback_data="help_approval"),
            InlineKeyboardButton("Bans", callback_data="help_bans"),
            InlineKeyboardButton("Blocklists", callback_data="help_blocklists")
        ],
        [
            InlineKeyboardButton("CAPTCHA", callback_data="help_captcha"),
            InlineKeyboardButton("Clean Command", callback_data="help_clean"),
            InlineKeyboardButton("Clean Service", callback_data="help_cleanservice")
        ],
        [
            InlineKeyboardButton("Connections", callback_data="help_connections"),
            InlineKeyboardButton("Disabling", callback_data="help_disabling"),
            InlineKeyboardButton("Federations", callback_data="help_federations")
        ],
        [
            InlineKeyboardButton("Filters", callback_data="help_filters"),
            InlineKeyboardButton("Formatting", callback_data="help_formatting"),
            InlineKeyboardButton("Greetings", callback_data="help_greetings")
        ],
        [
            InlineKeyboardButton("Import/Export", callback_data="help_importexport"),
            InlineKeyboardButton("Languages", callback_data="help_languages"),
            InlineKeyboardButton("Locks", callback_data="help_locks")
        ],
        [
            InlineKeyboardButton("Log Channels", callback_data="help_logchannels"),
            InlineKeyboardButton("Misc", callback_data="help_misc"),
            InlineKeyboardButton("Notes", callback_data="help_notes")
        ],
        [
            InlineKeyboardButton("Pin", callback_data="help_pin"),
            InlineKeyboardButton("Privacy", callback_data="help_privacy"),
            InlineKeyboardButton("Purges", callback_data="help_purges")
        ],
        [
            InlineKeyboardButton("Reports", callback_data="help_reports"),
            InlineKeyboardButton("Rules", callback_data="help_rules"),
            InlineKeyboardButton("Topics", callback_data="help_topics")
        ],
        [
            InlineKeyboardButton("Warnings", callback_data="help_warnings"),
            InlineKeyboardButton("⭐ Custom Instances", callback_data="help_custom")
        ]
    ]
    
    await update.message.reply_text(help_text, reply_markup=InlineKeyboardMarkup(keyboard))

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle inline keyboard button callbacks"""
    query = update.callback_query
    
    try:
        # Answer the callback query to remove the loading state
        await query.answer()
        
        # Get the callback data
        callback_data = query.data
        logger.info(f"Button callback received: {callback_data}")
        
        # Get help content based on the callback data
        help_content = get_help_content(callback_data)
        logger.info(f"Help content found: {help_content is not None}")
        
        if help_content:
            # Create back button
            keyboard = [[InlineKeyboardButton("« Back to Help Menu", callback_data="help_main")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # Edit the message with the help content
            await query.edit_message_text(
                text=help_content,
                reply_markup=reply_markup,
                parse_mode=ParseMode.MARKDOWN
            )
            logger.info(f"Successfully displayed help for: {callback_data}")
        elif callback_data == "help_main":
            # Return to main help menu
            help_text = "👋 Welcome to Group Management Bot!\n\n"
            help_text += "I have lots of handy features, such as flood control, "
            help_text += "a warning system, a note keeping system, and even "
            help_text += "predetermined replies on certain keywords.\n\n"
            help_text += "All commands can be used with: / !"
            
            keyboard = [
                [
                    InlineKeyboardButton("Admin", callback_data="help_admin"),
                    InlineKeyboardButton("Antiflood", callback_data="help_antiflood"),
                    InlineKeyboardButton("AntiRaid", callback_data="help_antiraid")
                ],
                [
                    InlineKeyboardButton("Approval", callback_data="help_approval"),
                    InlineKeyboardButton("Bans", callback_data="help_bans"),
                    InlineKeyboardButton("Blocklists", callback_data="help_blocklists")
                ],
                [
                    InlineKeyboardButton("CAPTCHA", callback_data="help_captcha"),
                    InlineKeyboardButton("Clean Command", callback_data="help_clean"),
                    InlineKeyboardButton("Clean Service", callback_data="help_cleanservice")
                ],
                [
                    InlineKeyboardButton("Connections", callback_data="help_connections"),
                    InlineKeyboardButton("Disabling", callback_data="help_disabling"),
                    InlineKeyboardButton("Federations", callback_data="help_federations")
                ],
                [
                    InlineKeyboardButton("Filters", callback_data="help_filters"),
                    InlineKeyboardButton("Formatting", callback_data="help_formatting"),
                    InlineKeyboardButton("Greetings", callback_data="help_greetings")
                ],
                [
                    InlineKeyboardButton("Import/Export", callback_data="help_importexport"),
                    InlineKeyboardButton("Languages", callback_data="help_languages"),
                    InlineKeyboardButton("Locks", callback_data="help_locks")
                ],
                [
                    InlineKeyboardButton("Log Channels", callback_data="help_logchannels"),
                    InlineKeyboardButton("Misc", callback_data="help_misc"),
                    InlineKeyboardButton("Notes", callback_data="help_notes")
                ],
                [
                    InlineKeyboardButton("Pin", callback_data="help_pin"),
                    InlineKeyboardButton("Privacy", callback_data="help_privacy"),
                    InlineKeyboardButton("Purges", callback_data="help_purges")
                ],
                [
                    InlineKeyboardButton("Reports", callback_data="help_reports"),
                    InlineKeyboardButton("Rules", callback_data="help_rules"),
                    InlineKeyboardButton("Topics", callback_data="help_topics")
                ],
                [
                    InlineKeyboardButton("Warnings", callback_data="help_warnings"),
                    InlineKeyboardButton("⭐ Custom Instances", callback_data="help_custom")
                ]
            ]
            
            await query.edit_message_text(
                text=help_text,
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            logger.info("Successfully returned to main help menu")
        else:
            # Unknown callback data - provide more helpful feedback
            logger.warning(f"Unknown callback data received: {callback_data}")
            await query.edit_message_text(
                f"❌ Help content for '{callback_data}' is not available yet.\n\nThis feature is still being developed.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("« Back to Help Menu", callback_data="help_main")]])
            )
            
    except Exception as e:
        logger.error(f"Error in button callback: {e}", exc_info=True)
        try:
            await query.answer("❌ An error occurred while processing your request.")
        except:
            pass

def extract_user_and_text(message, args):
    """Extract user ID and text from command arguments or replied message."""
    user_id = None
    text = ""
    
    # If replying to a message, get user from replied message
    if message.reply_to_message:
        user_id = message.reply_to_message.from_user.id
        text = " ".join(args) if args else ""
    # If args provided, try to parse user ID
    elif args:
        try:
            # Try to parse as user ID
            if args[0].isdigit():
                user_id = int(args[0])
                text = " ".join(args[1:])
            # Try to parse username (remove @)
            elif args[0].startswith('@'):
                # For now, we'll ask them to use user ID or reply
                return None, "Please use user ID or reply to the user's message."
            else:
                return None, "Please provide a valid user ID or reply to the user's message."
        except (ValueError, IndexError):
            return None, "Please provide a valid user ID or reply to the user's message."
    
    return user_id, text

@clean_command
async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ban a user from the group."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    user_id, reason = extract_user_and_text(update.message, context.args)
    
    if user_id is None:
        await update.message.reply_text(f"❌ {reason}\n\nUsage: Reply to a user's message and use /ban [reason]\nOr: /ban <user_id> [reason]")
        return
    
    if not reason:
        reason = "No reason provided"
    
    try:
        await context.bot.ban_chat_member(
            chat_id=update.effective_chat.id,
            user_id=user_id
        )
        
        # Log the action
        log_admin_action(
            str(update.effective_chat.id),
            str(update.effective_user.id),
            "ban",
            str(user_id),
            reason
        )
        
        await update.message.reply_text(f"✅ User {user_id} has been banned.\nReason: {reason}")
    except Exception as e:
        await update.message.reply_text(f"❌ Error banning user: {str(e)}")

@clean_command
async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Unban a user from the group."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    user_id, _ = extract_user_and_text(update.message, context.args)
    
    if user_id is None:
        await update.message.reply_text("❌ Please provide a valid user ID or reply to the user's message.\n\nUsage: Reply to a user's message and use /unban\nOr: /unban <user_id>")
        return
    
    try:
        await context.bot.unban_chat_member(
            chat_id=update.effective_chat.id,
            user_id=user_id
        )
        await update.message.reply_text(f"✅ User {user_id} has been unbanned.")
    except Exception as e:
        await update.message.reply_text(f"❌ Error unbanning user: {str(e)}")

@clean_command
async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mute a user for a specified duration."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    # Parse arguments for mute duration and reason
    user_id = None
    duration = 10  # Default 10 minutes
    reason = "No reason provided"
    
    if update.message.reply_to_message:
        user_id = update.message.reply_to_message.from_user.id
        # Parse duration and reason from args
        if context.args:
            try:
                # First arg might be duration
                if context.args[0].isdigit():
                    duration = int(context.args[0])
                    reason = " ".join(context.args[1:]) if len(context.args) > 1 else "No reason provided"
                else:
                    reason = " ".join(context.args)
            except:
                reason = " ".join(context.args)
    elif context.args:
        try:
            user_id = int(context.args[0])
            if len(context.args) > 1 and context.args[1].isdigit():
                duration = int(context.args[1])
                reason = " ".join(context.args[2:]) if len(context.args) > 2 else "No reason provided"
            else:
                reason = " ".join(context.args[1:]) if len(context.args) > 1 else "No reason provided"
        except:
            await update.message.reply_text("❌ Please provide a valid user ID or reply to the user's message.\n\nUsage: Reply to a user's message and use /mute [duration] [reason]\nOr: /mute <user_id> [duration] [reason]")
            return
    
    if user_id is None:
        await update.message.reply_text("❌ Please provide a valid user ID or reply to the user's message.\n\nUsage: Reply to a user's message and use /mute [duration] [reason]\nOr: /mute <user_id> [duration] [reason]")
        return
    
    try:
        until_date = datetime.now() + timedelta(minutes=duration)
        
        await context.bot.restrict_chat_member(
            chat_id=update.effective_chat.id,
            user_id=user_id,
            permissions=ChatPermissions(can_send_messages=False),
            until_date=until_date
        )
        
        await update.message.reply_text(f"✅ User {user_id} has been muted for {duration} minutes.\nReason: {reason}")
    except Exception as e:
        await update.message.reply_text(f"❌ Error muting user: {str(e)}")

@clean_command
async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Unmute a user."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    user_id, _ = extract_user_and_text(update.message, context.args)
    
    if user_id is None:
        await update.message.reply_text("❌ Please provide a valid user ID or reply to the user's message.\n\nUsage: Reply to a user's message and use /unmute\nOr: /unmute <user_id>")
        return
    
    try:
        await context.bot.restrict_chat_member(
            chat_id=update.effective_chat.id,
            user_id=user_id,
            permissions=ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_polls=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True,
                can_change_info=False,
                can_invite_users=True,
                can_pin_messages=False
            )
        )
        
        await update.message.reply_text(f"✅ User {user_id} has been unmuted.")
    except Exception as e:
        await update.message.reply_text(f"❌ Error unmuting user: {str(e)}")

@clean_command
async def rules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show group rules."""
    group = get_group(update.effective_chat.id)
    rules_text = group[2] if group else DEFAULT_RULES
    
    await update.message.reply_text(f"📋 **Group Rules:**\n\n{rules_text}", parse_mode=ParseMode.MARKDOWN)

@clean_command
async def setrules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set group rules."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    if not context.args:
        await update.message.reply_text("❌ Please provide the new rules.")
        return
    
    new_rules = " ".join(context.args)
    
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('UPDATE groups SET rules = ? WHERE chat_id = ?', (new_rules, str(update.effective_chat.id)))
    conn.commit()
    conn.close()
    
    await update.message.reply_text("✅ Group rules have been updated!")

@clean_command
async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Check bot response time."""
    start_time = datetime.now()
    message = await update.message.reply_text("🏓 Pinging...")
    end_time = datetime.now()
    
    response_time = (end_time - start_time).total_seconds() * 1000
    await message.edit_text(f"🏓 Pong! {response_time:.0f} ms")

@clean_command
async def id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Get user and chat IDs."""
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    text = f"Your ID: `{user_id}`\nChat ID: `{chat_id}`"
    
    if update.message.reply_to_message:
        replied_user_id = update.message.reply_to_message.from_user.id
        text += f"\nReplied user ID: `{replied_user_id}`"
    
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

# Warning System
@clean_command
async def warn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Warn a user."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    user_id, reason = extract_user_and_text(update.message, context.args)
    
    if user_id is None:
        await update.message.reply_text(f"❌ {reason}\n\nUsage: Reply to a user's message and use /warn [reason]\nOr: /warn <user_id> [reason]")
        return
    
    if not reason:
        reason = "No reason provided"
    
    try:
        
        # Add warning to database
        from database import add_warning, get_warnings
        add_warning(user_id, str(update.effective_chat.id), reason, str(update.effective_user.id))
        
        # Get total warnings
        warnings = get_warnings(user_id, str(update.effective_chat.id))
        warning_count = len(warnings)
        
        # Log the action
        log_admin_action(
            str(update.effective_chat.id),
            str(update.effective_user.id),
            "warn",
            str(user_id),
            reason
        )
        
        # Auto-ban after 3 warnings
        if warning_count >= 3:
            await context.bot.ban_chat_member(
                chat_id=update.effective_chat.id,
                user_id=user_id
            )
            await update.message.reply_text(f"⚠️ User {user_id} has been warned ({warning_count}/3).\nReason: {reason}\n\n🚫 User automatically banned for reaching warning limit!")
        else:
            await update.message.reply_text(f"⚠️ User {user_id} has been warned ({warning_count}/3).\nReason: {reason}")
            
    except Exception as e:
        await update.message.reply_text(f"❌ Error warning user: {str(e)}")

@clean_command
async def warns(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Check warnings for a user."""
    user_id, _ = extract_user_and_text(update.message, context.args)
    
    if user_id is None:
        await update.message.reply_text("❌ Please provide a valid user ID or reply to the user's message.\n\nUsage: Reply to a user's message and use /warns\nOr: /warns <user_id>")
        return
    
    try:
        
        from database import get_warnings
        warnings = get_warnings(user_id, str(update.effective_chat.id))
        
        if not warnings:
            await update.message.reply_text(f"✅ User {user_id} has no warnings.")
            return
        
        warning_text = f"⚠️ **Warnings for User {user_id}** ({len(warnings)}/3):\n\n"
        for i, warning in enumerate(warnings, 1):
            warning_text += f"{i}. {warning[3]} - by {warning[4]}\n"
        
        await update.message.reply_text(warning_text, parse_mode=ParseMode.MARKDOWN)
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error checking warnings: {str(e)}")

@clean_command
async def resetwarns(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reset warnings for a user."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    user_id, _ = extract_user_and_text(update.message, context.args)
    
    if user_id is None:
        await update.message.reply_text("❌ Please provide a valid user ID or reply to the user's message.\n\nUsage: Reply to a user's message and use /resetwarns\nOr: /resetwarns <user_id>")
        return
    
    try:
        
        from database import clear_warnings
        clear_warnings(user_id, str(update.effective_chat.id))
        
        # Log the action
        log_admin_action(
            str(update.effective_chat.id),
            str(update.effective_user.id),
            "resetwarns",
            str(user_id),
            "Warnings reset"
        )
        
        await update.message.reply_text(f"✅ All warnings for user {user_id} have been cleared.")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error resetting warnings: {str(e)}")

# Kick command
@clean_command
async def kick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Kick a user from the group."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    user_id, reason = extract_user_and_text(update.message, context.args)
    
    if user_id is None:
        await update.message.reply_text(f"❌ {reason}\n\nUsage: Reply to a user's message and use /kick [reason]\nOr: /kick <user_id> [reason]")
        return
    
    if not reason:
        reason = "No reason provided"
    
    try:
        
        # Kick (ban then unban)
        await context.bot.ban_chat_member(
            chat_id=update.effective_chat.id,
            user_id=user_id
        )
        await context.bot.unban_chat_member(
            chat_id=update.effective_chat.id,
            user_id=user_id
        )
        
        # Log the action
        log_admin_action(
            str(update.effective_chat.id),
            str(update.effective_user.id),
            "kick",
            str(user_id),
            reason
        )
        
        await update.message.reply_text(f"👢 User {user_id} has been kicked.\nReason: {reason}")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error kicking user: {str(e)}")

# Notes System
@clean_command
async def save_note(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Save a note."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    if len(context.args) < 2:
        await update.message.reply_text("❌ Usage: /save <note_name> <note_content>")
        return
    
    try:
        note_name = context.args[0].lower()
        note_content = " ".join(context.args[1:])
        
        from database import add_note
        add_note(str(update.effective_chat.id), note_name, note_content, str(update.effective_user.id))
        
        await update.message.reply_text(f"✅ Note '{note_name}' has been saved!")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error saving note: {str(e)}")

@clean_command
async def get_note(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Get a note."""
    if not context.args:
        await update.message.reply_text("❌ Usage: /get <note_name>")
        return
    
    try:
        note_name = context.args[0].lower()
        
        from database import get_note
        note_content = get_note(str(update.effective_chat.id), note_name)
        
        if note_content:
            await update.message.reply_text(note_content, parse_mode=ParseMode.MARKDOWN)
        else:
            await update.message.reply_text(f"❌ Note '{note_name}' not found.")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error getting note: {str(e)}")

@clean_command
async def clear_note(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete a note."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    if not context.args:
        await update.message.reply_text("❌ Usage: /clear <note_name>")
        return
    
    try:
        note_name = context.args[0].lower()
        
        from database import delete_note
        if delete_note(str(update.effective_chat.id), note_name):
            await update.message.reply_text(f"✅ Note '{note_name}' has been deleted.")
        else:
            await update.message.reply_text(f"❌ Note '{note_name}' not found.")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error deleting note: {str(e)}")

@clean_command
async def notes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all notes."""
    try:
        from database import get_all_notes
        all_notes = get_all_notes(str(update.effective_chat.id))
        
        if not all_notes:
            await update.message.reply_text("📝 No notes found in this chat.")
            return
        
        notes_text = "📝 **Available Notes:**\n\n"
        for note in all_notes:
            notes_text += f"• {note}\n"
        
        await update.message.reply_text(notes_text, parse_mode=ParseMode.MARKDOWN)
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error listing notes: {str(e)}")

# Clean Mode commands
@clean_command
async def cleancommand(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Toggle clean command mode."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    if not context.args:
        from database import get_cleanmode
        current_mode = get_cleanmode(update.effective_chat.id)
        await update.message.reply_text(f"🧹 Clean command mode is currently: {'**Enabled**' if current_mode else '**Disabled**'}", parse_mode=ParseMode.MARKDOWN)
        return
    
    mode = context.args[0].lower()
    if mode in ['on', 'enable', 'yes', '1']:
        from database import set_cleanmode
        set_cleanmode(update.effective_chat.id, True)
        await update.message.reply_text("✅ Clean command mode **enabled**. Command messages will be automatically deleted.", parse_mode=ParseMode.MARKDOWN)
    elif mode in ['off', 'disable', 'no', '0']:
        from database import set_cleanmode
        set_cleanmode(update.effective_chat.id, False)
        await update.message.reply_text("✅ Clean command mode **disabled**. Command messages will not be deleted.", parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text("❌ Usage: /cleancommand <on/off>")

# Echo and utility commands
@clean_command
async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Echo the provided text."""
    if not context.args:
        await update.message.reply_text("❌ Please provide text to echo.")
        return
    
    text = " ".join(context.args)
    await update.message.reply_text(text)

@clean_command
async def random_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Generate a random number."""
    max_num = 100
    if context.args:
        try:
            max_num = int(context.args[0])
        except ValueError:
            pass
    
    result = random.randint(1, max_num)
    await update.message.reply_text(f"🎲 Random number (1-{max_num}): **{result}**", parse_mode=ParseMode.MARKDOWN)

# Welcome Message System
async def new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Welcome new members."""
    for new_member in update.message.new_chat_members:
        try:
            group = get_group(update.effective_chat.id)
            welcome_message = group[1] if group else DEFAULT_WELCOME_MESSAGE
            
            # Replace variables in welcome message
            welcome_text = welcome_message.replace('{user}', new_member.mention_html())
            welcome_text = welcome_text.replace('{chat}', update.effective_chat.title or "this group")
            welcome_text = welcome_text.replace('{first}', new_member.first_name)
            welcome_text = welcome_text.replace('{last}', new_member.last_name or "")
            welcome_text = welcome_text.replace('{username}', f"@{new_member.username}" if new_member.username else "")
            welcome_text = welcome_text.replace('{id}', str(new_member.id))
            
            await update.message.reply_text(welcome_text, parse_mode=ParseMode.HTML)
            
        except Exception as e:
            logger.error(f"Error welcoming new member: {e}")

@clean_command
async def setwelcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set welcome message."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    if not context.args:
        await update.message.reply_text("❌ Please provide a welcome message.\n\nAvailable variables:\n{user} - mention user\n{chat} - chat name\n{first} - first name\n{last} - last name\n{username} - username\n{id} - user ID")
        return
    
    try:
        welcome_message = " ".join(context.args)
        
        conn = sqlite3.connect('group_bot.db')
        c = conn.cursor()
        c.execute('UPDATE groups SET welcome_message = ? WHERE chat_id = ?', (welcome_message, str(update.effective_chat.id)))
        conn.commit()
        conn.close()
        
        await update.message.reply_text("✅ Welcome message has been updated!")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error setting welcome message: {str(e)}")

@clean_command
async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show current welcome message."""
    try:
        group = get_group(update.effective_chat.id)
        welcome_message = group[1] if group else DEFAULT_WELCOME_MESSAGE
        
        await update.message.reply_text(f"👋 **Current Welcome Message:**\n\n{welcome_message}", parse_mode=ParseMode.MARKDOWN)
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error getting welcome message: {str(e)}")

# Add more database functions for filters
def add_filter(chat_id, trigger, response, created_by):
    """Add a filter to the database."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('''INSERT OR REPLACE INTO filters 
                 (chat_id, trigger_text, response_text, created_by, created_at)
                 VALUES (?, ?, ?, ?, ?)''',
              (str(chat_id), trigger.lower(), response, str(created_by), datetime.now()))
    conn.commit()
    conn.close()

def get_filter(chat_id, trigger):
    """Get a filter from the database."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('SELECT response_text FROM filters WHERE chat_id = ? AND trigger_text = ?',
              (str(chat_id), trigger.lower()))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

def delete_filter(chat_id, trigger):
    """Delete a filter from the database."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('DELETE FROM filters WHERE chat_id = ? AND trigger_text = ?',
              (str(chat_id), trigger.lower()))
    rows_affected = c.rowcount
    conn.commit()
    conn.close()
    return rows_affected > 0

def get_all_filters(chat_id):
    """Get all filters for a chat."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('SELECT trigger_text FROM filters WHERE chat_id = ?', (str(chat_id),))
    results = c.fetchall()
    conn.close()
    return [row[0] for row in results]

# Filter System
@clean_command
async def filter_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Add a filter."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    if len(context.args) < 2:
        await update.message.reply_text("❌ Usage: /filter <trigger> <response>")
        return
    
    try:
        trigger = context.args[0].lower()
        response = " ".join(context.args[1:])
        
        add_filter(str(update.effective_chat.id), trigger, response, str(update.effective_user.id))
        
        await update.message.reply_text(f"✅ Filter for '{trigger}' has been added!")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error adding filter: {str(e)}")

@clean_command
async def stop_filter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Remove a filter."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    
    if not context.args:
        await update.message.reply_text("❌ Usage: /stop <trigger>")
        return
    
    try:
        trigger = context.args[0].lower()
        
        if delete_filter(str(update.effective_chat.id), trigger):
            await update.message.reply_text(f"✅ Filter for '{trigger}' has been removed!")
        else:
            await update.message.reply_text(f"❌ Filter for '{trigger}' not found.")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error removing filter: {str(e)}")

@clean_command
async def filters_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all filters."""
    try:
        all_filters = get_all_filters(str(update.effective_chat.id))
        
        if not all_filters:
            await update.message.reply_text("🔍 No filters found in this chat.")
            return
        
        filters_text = "🔍 **Active Filters:**\n\n"
        for filter_trigger in all_filters:
            filters_text += f"• {filter_trigger}\n"
        
        await update.message.reply_text(filters_text, parse_mode=ParseMode.MARKDOWN)
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error listing filters: {str(e)}")

# Message handler for filters
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle regular messages for filters."""
    if not update.message or not update.message.text:
        return
    
    message_text = update.message.text.lower()
    chat_id = str(update.effective_chat.id)
    
    # Check for filters
    all_filters = get_all_filters(chat_id)
    for trigger in all_filters:
        if trigger in message_text:
            response = get_filter(chat_id, trigger)
            if response:
                await update.message.reply_text(response, parse_mode=ParseMode.MARKDOWN)
                break

# Additional utility commands
@clean_command
async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show bot information."""
    about_text = """🤖 **Group Management Bot**

**Features:**
• Advanced moderation tools (ban, mute, kick, warn)
• Warning system with auto-ban
• Notes and filters system
• Welcome message customization
• Clean command mode
• Comprehensive help system
• Admin logging and permissions

**Created by:** Your Development Team
**Version:** 2.0
**Support:** Contact @admin for help

Use /help to see all available commands!"""
    
    await update.message.reply_text(about_text, parse_mode=ParseMode.MARKDOWN)

@clean_command
async def adminlist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all administrators."""
    try:
        admins = await context.bot.get_chat_administrators(update.effective_chat.id)
        
        admin_list = "👑 **Chat Administrators:**\n\n"
        for admin in admins:
            if admin.status == 'creator':
                admin_list += f"👑 {admin.user.mention_html()} (Owner)\n"
            else:
                admin_list += f"🛡️ {admin.user.mention_html()}\n"
        
        await update.message.reply_text(admin_list, parse_mode=ParseMode.HTML)
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error getting admin list: {str(e)}")

@clean_command
async def chatinfo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show chat information."""
    try:
        chat = update.effective_chat
        member_count = await context.bot.get_chat_member_count(chat.id)
        
        info_text = f"""📊 **Chat Information**

**Name:** {chat.title}
**ID:** `{chat.id}`
**Type:** {chat.type}
**Members:** {member_count}
**Description:** {chat.description or 'No description set'}"""

        await update.message.reply_text(info_text, parse_mode=ParseMode.MARKDOWN)
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error getting chat info: {str(e)}")

async def set_bot_commands(application):
    """Set the bot command menu for easy access."""
    commands = [
        BotCommand("start", "🚀 Start the bot and get welcome message"),
        BotCommand("commands", "📋 Quick command list"),
        BotCommand("help", "📚 Detailed help menu"),
        BotCommand("rules", "📋 Show group rules"),
        BotCommand("ban", "🚫 Ban a user (admin only)"),
        BotCommand("mute", "🔇 Mute a user (admin only)"),
        BotCommand("warn", "⚠️ Warn a user (admin only)"),
        BotCommand("kick", "👢 Kick a user (admin only)"),
        BotCommand("notes", "📝 Show all saved notes"),
        BotCommand("get", "📄 Get a saved note"),
        BotCommand("id", "🆔 Get user and chat IDs"),
        BotCommand("ping", "🏓 Check bot response time"),
        BotCommand("about", "ℹ️ About this bot")
    ]
    
    await application.bot.set_my_commands(commands)
    logger.info("Bot commands menu set successfully")

def main():
    """Start the bot."""
    # Create the Application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Initialize database
    setup_database()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("commands", commands))
    
    # Moderation commands
    application.add_handler(CommandHandler("ban", ban))
    application.add_handler(CommandHandler("unban", unban))
    application.add_handler(CommandHandler("mute", mute))
    application.add_handler(CommandHandler("unmute", unmute))
    application.add_handler(CommandHandler("kick", kick))
    
    # Warning system
    application.add_handler(CommandHandler("warn", warn))
    application.add_handler(CommandHandler("warns", warns))
    application.add_handler(CommandHandler("resetwarns", resetwarns))
    
    # Notes system
    application.add_handler(CommandHandler("save", save_note))
    application.add_handler(CommandHandler("get", get_note))
    application.add_handler(CommandHandler("clear", clear_note))
    application.add_handler(CommandHandler("notes", notes))
    
    # Filter system
    application.add_handler(CommandHandler("filter", filter_command))
    application.add_handler(CommandHandler("stop", stop_filter))
    application.add_handler(CommandHandler("filters", filters_command))
    
    # Group settings
    application.add_handler(CommandHandler("rules", rules))
    application.add_handler(CommandHandler("setrules", setrules))
    application.add_handler(CommandHandler("welcome", welcome))
    application.add_handler(CommandHandler("setwelcome", setwelcome))
    application.add_handler(CommandHandler("cleancommand", cleancommand))
    
    # Utility commands
    application.add_handler(CommandHandler("ping", ping))
    application.add_handler(CommandHandler("id", id_command))
    application.add_handler(CommandHandler("echo", echo))
    application.add_handler(CommandHandler("random", random_command))
    application.add_handler(CommandHandler("about", about))
    application.add_handler(CommandHandler("adminlist", adminlist))
    application.add_handler(CommandHandler("chatinfo", chatinfo))
    
    # Message handlers
    application.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, new_member))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Add callback query handler for inline buttons
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Set bot commands menu
    async def post_init(application):
        await set_bot_commands(application)
    
    application.post_init = post_init
    
    # Run the bot until the user presses Ctrl-C
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
