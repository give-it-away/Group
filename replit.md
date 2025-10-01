# Group Management Telegram Bot

## Overview

This is a comprehensive Python-based Telegram bot designed for advanced group management and moderation. The bot provides extensive admin tools, user management features, automated moderation capabilities, and interactive systems for Telegram groups. It uses the python-telegram-bot library and SQLite for data persistence.

**Status:** Fully functional with working inline keyboard buttons and all major features implemented.

## User Preferences

Preferred communication style: Simple, everyday language.

## Recent Changes (July 27, 2025)

✓ Fixed inline keyboard button callback system - buttons now respond correctly
✓ Added comprehensive warning system with auto-ban after 3 warnings  
✓ Implemented notes system for saving and retrieving custom messages
✓ Added message filters for automatic responses to keywords
✓ Built welcome message system with variable substitution
✓ Added kick command and enhanced moderation tools
✓ Implemented clean command mode for automatic message deletion
✓ Added utility commands: echo, random, about, adminlist, chatinfo
✓ Enhanced help system with detailed command documentation
✓ All commands registered and working properly
✓ **FIXED CRITICAL:** Command parsing errors - now handles reply-to-message commands like @missrose_bot
✓ **NEW:** Professional web-based admin dashboard with real-time statistics and management
✓ **NEW:** Railway.app deployment support with all necessary configuration files
✓ **NEW:** Interactive charts, group management, warning analytics, and activity logs in dashboard

## System Architecture

### Backend Architecture
- **Framework**: Python with python-telegram-bot library
- **Language Support**: Multi-language support (English and Hindi implemented)
- **Asynchronous Design**: Uses async/await pattern for handling Telegram API calls
- **Modular Structure**: Code is organized into separate modules for different functionalities
- **Command Parsing**: Enhanced @missrose_bot-style reply-to-message command handling

### Database Architecture
- **Database**: SQLite for local data storage (PostgreSQL ready for production)
- **Schema Design**: Relational database with tables for groups, warnings, muted users, admin logs, notes, and filters
- **Data Persistence**: All group settings, user actions, and moderation data are stored locally

### Web Dashboard Architecture
- **Framework**: Express.js with EJS templating
- **Real-time Updates**: Socket.IO for live statistics and activity monitoring
- **Frontend**: Bootstrap 5 with Chart.js for interactive analytics
- **Port**: Runs on port 5000 with responsive design
- **Features**: Group management, warning analytics, notes/filters management, activity logs

## Available Commands

### Moderation Commands (Admin Only)
- `/ban <user_id> [reason]` - Ban a user from the group
- `/unban <user_id>` - Unban a user from the group  
- `/mute <user_id> [duration] [reason]` - Mute a user (default 10 minutes)
- `/unmute <user_id>` - Unmute a user
- `/kick <user_id> [reason]` - Kick a user from the group

### Warning System (Admin Only)
- `/warn <user_id> [reason]` - Warn a user (auto-ban after 3 warnings)
- `/warns <user_id>` - Check warnings for a user
- `/resetwarns <user_id>` - Clear all warnings for a user

### Notes System
- `/save <note_name> <content>` - Save a note (admin only)
- `/get <note_name>` - Retrieve a saved note
- `/clear <note_name>` - Delete a note (admin only)
- `/notes` - List all available notes

### Filter System (Admin Only)
- `/filter <trigger> <response>` - Add an automatic response filter
- `/stop <trigger>` - Remove a filter
- `/filters` - List all active filters

### Group Settings (Admin Only)
- `/rules` - Show group rules
- `/setrules <rules>` - Set new group rules
- `/welcome` - Show current welcome message
- `/setwelcome <message>` - Set welcome message (supports variables)
- `/cleancommand <on/off>` - Toggle automatic command deletion

### Utility Commands
- `/start` - Show welcome message with help buttons
- `/help` - Interactive help system with categories
- `/ping` - Check bot response time
- `/id` - Get user and chat IDs
- `/echo <text>` - Make bot repeat text
- `/random [max]` - Generate random number
- `/about` - Show bot information
- `/adminlist` - List all administrators
- `/chatinfo` - Show chat information

## Key Components

### 1. Core Bot Module (`bot.py`)
- Main bot initialization and configuration
- All command handlers and message processing
- Inline keyboard callback system for interactive help
- Warning system with automatic ban enforcement
- Notes and filters system with database integration
- Welcome message system with variable substitution
- Clean mode decorator for automatic message cleanup

### 2. Database Management (`database.py`)
- SQLite database initialization and schema creation
- CRUD operations for group settings and user data
- Tables: groups, warnings, muted_users, admin_logs, notes, filters
- Default configuration management

### 3. Admin Utilities (`admin_utils.py`)
- Permission checking functions for admin operations
- User role verification (creator, administrator)
- Specific permission checks (delete messages, restrict members)
- Error handling for permission-related operations

### 4. Help System (`help_content.py`)
- Comprehensive help content for all bot features
- Category-based help sections (admin, bans, warnings, etc.)
- Structured help text with examples and formatting
- Support for markdown formatting in help content

## Data Flow

### 1. Command Processing
1. User sends command in Telegram group
2. Bot receives update via webhook/polling
3. Command handler processes the request
4. Permission checks are performed using admin_utils
5. Database operations are executed as needed
6. Response is sent back to user
7. Clean mode decorator optionally deletes command message

### 2. User Management
1. Admin initiates moderation action (ban, mute, warn)
2. Permission validation ensures admin privileges
3. Action is logged to admin_logs table
4. User status is updated in relevant tables
5. Confirmation message is sent to group

### 3. Group Configuration
1. Admin modifies group settings (rules, welcome message)
2. Settings are validated and stored in groups table
3. Changes take effect immediately for new events
4. Existing users are notified of changes if applicable

## External Dependencies

### Core Dependencies
- **python-telegram-bot**: Telegram Bot API wrapper
- **sqlite3**: Database operations (built-in Python module)
- **logging**: Error tracking and debugging (built-in)
- **datetime**: Time-based operations and scheduling
- **os**: Environment variable management
- **functools**: Decorator utilities
- **asyncio**: Asynchronous programming support

### Telegram Bot API Integration
- Bot token authentication via environment variables
- Webhook or polling-based message reception
- Rich message formatting with ParseMode support
- Inline keyboard support for interactive features

## Deployment Strategy

### Environment Configuration
- Bot token stored in environment variable `BOT_TOKEN`
- Fallback token provided for development/testing
- Database file (`group_bot.db`) created locally

### Runtime Architecture
- Single-process application with async event loop
- SQLite database for lightweight, serverless storage (PostgreSQL for production)
- File-based logging for debugging and monitoring
- Graceful error handling with try-catch blocks

### Railway.app Deployment
- **Configuration Files**: Procfile, railway.json, runtime.txt
- **Dependencies**: All dependencies listed in pyproject.toml
- **Environment Variables**: BOT_TOKEN required for deployment
- **Database**: SQLite works on Railway, PostgreSQL plugin available
- **Scaling**: Automatic scaling and restart handling by Railway
- **Deployment Guide**: Complete guide provided in RAILWAY_DEPLOY.md

### Scalability Considerations
- SQLite suitable for small to medium-sized deployments
- Database schema designed for efficient queries
- Modular code structure allows for easy feature expansion
- Clean separation of concerns enables component replacement

### Security Features
- Admin permission verification for all moderation commands
- Input validation and sanitization
- Error logging without exposing sensitive information
- Role-based access control for different bot functions

## Development Notes

- The application uses SQLite but may be upgraded to PostgreSQL for production deployments
- Multi-language support framework is in place with English and Hindi translations
- Clean mode functionality automatically removes command messages to reduce chat clutter
- Comprehensive logging system for debugging and audit trails
- Modular help system allows easy addition of new command categories