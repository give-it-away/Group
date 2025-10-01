# Railway.app Deployment Guide

## Prerequisites
1. Create a Railway account at [railway.app](https://railway.app)
2. Install Railway CLI (optional)

## Deployment Steps

### Method 1: GitHub Integration (Recommended)
1. Push this project to a GitHub repository
2. Connect your GitHub account to Railway
3. Create new project in Railway dashboard
4. Select "Deploy from GitHub repo"
5. Choose your repository
6. Railway will automatically detect the Python project

### Method 2: Railway CLI
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login to Railway
railway login

# Deploy from this directory
railway deploy
```

## Environment Variables
Set these in Railway dashboard under Environment Variables:

### Required:
- `BOT_TOKEN` - Your Telegram bot token from @BotFather

### Optional:
- `DATABASE_URL` - Will be auto-generated if using Railway PostgreSQL
- `PORT` - Automatically set by Railway (usually 3000)

## Files Created for Railway
- `Procfile` - Tells Railway how to start the bot
- `runtime.txt` - Specifies Python version
- `railway.json` - Railway configuration
- `pyproject.toml` - Contains all dependencies

## Database
The bot uses SQLite by default, which works on Railway. For production, you can:
1. Add Railway PostgreSQL plugin
2. Update `database.py` to use PostgreSQL connection
3. Install `psycopg2` dependency

## Post-Deployment
1. Bot will automatically start after successful deployment
2. Railway provides a public URL (not needed for Telegram bots)
3. Bot will use webhooks if RAILWAY environment is detected
4. Check logs in Railway dashboard for any issues

## Scaling
- Railway automatically handles scaling
- Bot will restart if it crashes
- Logs are available in Railway dashboard

## Troubleshooting
1. Check Railway logs for errors
2. Ensure BOT_TOKEN is set correctly
3. Verify all dependencies are in pyproject.toml
4. Check Python version compatibility

## Cost
- Railway free tier includes 500 hours/month
- Additional usage is billed per hour
- SQLite usage is free, PostgreSQL plugin has separate pricing