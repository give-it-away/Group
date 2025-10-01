from telegram import Update
from telegram.ext import ContextTypes
import logging

logger = logging.getLogger(__name__)

async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Check if the user is an admin in the chat."""
    if not update.effective_chat or not update.effective_user:
        return False
    
    try:
        chat_member = await context.bot.get_chat_member(
            update.effective_chat.id,
            update.effective_user.id
        )
        return chat_member.status in ['creator', 'administrator']
    except Exception as e:
        logger.error(f"Error checking admin status: {e}")
        return False

async def can_delete_messages(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Check if the user can delete messages."""
    if not await is_admin(update, context):
        return False
    
    try:
        chat_member = await context.bot.get_chat_member(
            update.effective_chat.id,
            update.effective_user.id
        )
        
        if chat_member.status == 'creator':
            return True
        
        return chat_member.can_delete_messages
    except Exception as e:
        logger.error(f"Error checking delete permissions: {e}")
        return False

async def can_restrict_members(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Check if the user can restrict members."""
    if not await is_admin(update, context):
        return False
    
    try:
        chat_member = await context.bot.get_chat_member(
            update.effective_chat.id,
            update.effective_user.id
        )
        
        if chat_member.status == 'creator':
            return True
        
        return chat_member.can_restrict_members
    except Exception as e:
        logger.error(f"Error checking restrict permissions: {e}")
        return False

async def can_pin_messages(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Check if the user can pin messages."""
    if not await is_admin(update, context):
        return False
    
    try:
        chat_member = await context.bot.get_chat_member(
            update.effective_chat.id,
            update.effective_user.id
        )
        
        if chat_member.status == 'creator':
            return True
        
        return chat_member.can_pin_messages
    except Exception as e:
        logger.error(f"Error checking pin permissions: {e}")
        return False

async def can_promote_members(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Check if the user can promote members."""
    if not await is_admin(update, context):
        return False
    
    try:
        chat_member = await context.bot.get_chat_member(
            update.effective_chat.id,
            update.effective_user.id
        )
        
        if chat_member.status == 'creator':
            return True
        
        return chat_member.can_promote_members
    except Exception as e:
        logger.error(f"Error checking promote permissions: {e}")
        return False

async def get_user_id_from_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Extract user ID from command arguments or replied message."""
    if context.args:
        try:
            # Try to parse as user ID
            return int(context.args[0])
        except ValueError:
            # Try to parse as username
            username = context.args[0].replace('@', '')
            try:
                user = await context.bot.get_chat_member(update.effective_chat.id, f"@{username}")
                return user.user.id
            except:
                return None
    
    # Check if replying to a message
    if update.message.reply_to_message:
        return update.message.reply_to_message.from_user.id
    
    return None

def format_time_duration(seconds):
    """Format time duration in human readable format."""
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        return f"{seconds // 60}m"
    elif seconds < 86400:
        return f"{seconds // 3600}h"
    else:
        return f"{seconds // 86400}d"

def parse_time_duration(time_str):
    """Parse time duration string and return seconds."""
    if not time_str:
        return None
    
    time_str = time_str.lower()
    multipliers = {'s': 1, 'm': 60, 'h': 3600, 'd': 86400}
    
    for suffix, multiplier in multipliers.items():
        if time_str.endswith(suffix):
            try:
                return int(time_str[:-1]) * multiplier
            except ValueError:
                return None
    
    # If no suffix, assume minutes
    try:
        return int(time_str) * 60
    except ValueError:
        return None
