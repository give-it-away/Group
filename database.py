import sqlite3
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Default messages
DEFAULT_WELCOME_MESSAGE = "Welcome {user} to {chat}!\nPlease read the rules using /rules"
DEFAULT_RULES = "1. Be respectful\n2. No spam\n3. No NSFW content\n4. No advertising without permission"

def setup_database():
    """Initialize the database with required tables."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    
    # Create tables
    c.execute('''CREATE TABLE IF NOT EXISTS groups
                 (chat_id TEXT PRIMARY KEY, welcome_message TEXT, rules TEXT, 
                  clean_mode INTEGER DEFAULT 0)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS warnings
                 (id INTEGER PRIMARY KEY, user_id TEXT, group_id TEXT,
                  reason TEXT, warned_by TEXT, warned_at TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS muted_users
                 (id INTEGER PRIMARY KEY, user_id TEXT, chat_id TEXT,
                  muted_until TIMESTAMP, muted_by TEXT, reason TEXT,
                  muted_at TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS admin_logs
                 (id INTEGER PRIMARY KEY, chat_id TEXT, admin_id TEXT,
                  action TEXT, target_user TEXT, reason TEXT,
                  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS notes
                 (id INTEGER PRIMARY KEY, chat_id TEXT, note_name TEXT,
                  note_content TEXT, created_by TEXT, created_at TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS filters
                 (id INTEGER PRIMARY KEY, chat_id TEXT, trigger_text TEXT,
                  response_text TEXT, created_by TEXT, created_at TIMESTAMP)''')
    
    conn.commit()
    conn.close()
    logger.info("Database initialized successfully")

def get_group(chat_id):
    """Get group settings or create default ones."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('SELECT * FROM groups WHERE chat_id = ?', (str(chat_id),))
    group = c.fetchone()
    conn.close()
    
    if not group:
        conn = sqlite3.connect('group_bot.db')
        c = conn.cursor()
        c.execute('INSERT INTO groups (chat_id, welcome_message, rules, clean_mode) VALUES (?, ?, ?, ?)',
                 (str(chat_id), DEFAULT_WELCOME_MESSAGE, DEFAULT_RULES, 0))
        conn.commit()
        conn.close()
        return (str(chat_id), DEFAULT_WELCOME_MESSAGE, DEFAULT_RULES, 0)
    return group

def get_cleanmode(chat_id):
    """Get clean mode setting for a chat."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('SELECT clean_mode FROM groups WHERE chat_id = ?', (str(chat_id),))
    result = c.fetchone()
    conn.close()
    
    if result:
        return bool(result[0])
    return False

def set_cleanmode(chat_id, enabled):
    """Set clean mode for a chat."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    
    # Ensure group exists
    get_group(chat_id)
    
    c.execute('UPDATE groups SET clean_mode = ? WHERE chat_id = ?', 
              (1 if enabled else 0, str(chat_id)))
    conn.commit()
    conn.close()

def log_admin_action(chat_id, admin_id, action, target_user, reason):
    """Log admin actions to database."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('''INSERT INTO admin_logs 
                 (chat_id, admin_id, action, target_user, reason, timestamp)
                 VALUES (?, ?, ?, ?, ?, ?)''',
              (str(chat_id), str(admin_id), action, str(target_user), reason, datetime.now()))
    conn.commit()
    conn.close()

def add_warning(user_id, group_id, reason, warned_by):
    """Add a warning to a user."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('''INSERT INTO warnings 
                 (user_id, group_id, reason, warned_by, warned_at)
                 VALUES (?, ?, ?, ?, ?)''',
              (str(user_id), str(group_id), reason, str(warned_by), datetime.now()))
    conn.commit()
    conn.close()

def get_warnings(user_id, group_id):
    """Get all warnings for a user in a group."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('SELECT * FROM warnings WHERE user_id = ? AND group_id = ?',
              (str(user_id), str(group_id)))
    warnings = c.fetchall()
    conn.close()
    return warnings

def clear_warnings(user_id, group_id):
    """Clear all warnings for a user in a group."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('DELETE FROM warnings WHERE user_id = ? AND group_id = ?',
              (str(user_id), str(group_id)))
    conn.commit()
    conn.close()

def add_note(chat_id, note_name, note_content, created_by):
    """Add a note to a chat."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('''INSERT OR REPLACE INTO notes 
                 (chat_id, note_name, note_content, created_by, created_at)
                 VALUES (?, ?, ?, ?, ?)''',
              (str(chat_id), note_name.lower(), note_content, str(created_by), datetime.now()))
    conn.commit()
    conn.close()

def get_note(chat_id, note_name):
    """Get a note from a chat."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('SELECT note_content FROM notes WHERE chat_id = ? AND note_name = ?',
              (str(chat_id), note_name.lower()))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

def delete_note(chat_id, note_name):
    """Delete a note from a chat."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('DELETE FROM notes WHERE chat_id = ? AND note_name = ?',
              (str(chat_id), note_name.lower()))
    rows_affected = c.rowcount
    conn.commit()
    conn.close()
    return rows_affected > 0

def get_all_notes(chat_id):
    """Get all notes for a chat."""
    conn = sqlite3.connect('group_bot.db')
    c = conn.cursor()
    c.execute('SELECT note_name FROM notes WHERE chat_id = ?', (str(chat_id),))
    results = c.fetchall()
    conn.close()
    return [row[0] for row in results]
