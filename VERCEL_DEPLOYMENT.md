# SMC Trading Bot - Vercel Deployment Guide

## Overview
This guide explains how to deploy the SMC Trading Bot to Vercel. The bot is converted into a serverless application that runs on Vercel's infrastructure.

## Prerequisites
- Node.js installed locally
- Vercel account (free at https://vercel.com)
- Git repository (recommended)
- Your Deriv API credentials (APP_ID)

## Step 1: Install Vercel CLI

```bash
npm install -g vercel
```

## Step 2: Prepare Your Environment Variables

Create a `.env.local` file in the project root with:

```env
APP_ID=your_actual_app_id_here
DEMO_MODE=true
```

Or use Vercel's dashboard to add these as environment variables.

## Step 3: Deploy to Vercel

### Option A: Using Vercel CLI (Recommended)

```bash
# Login to Vercel
vercel login

# Deploy the project
vercel --prod
```

### Option B: GitHub Integration

1. Push your code to GitHub
2. Go to https://vercel.com/new
3. Import your GitHub repository
4. Set environment variables in Vercel dashboard
5. Click "Deploy"

## Step 4: Verify Deployment

After deployment, Vercel will provide you with a URL like:
```
https://your-project.vercel.app
```

Test the API endpoints:

```bash
# Health check
curl https://your-project.vercel.app/api/health

# Bot status
curl https://your-project.vercel.app/api/status

# Start bot
curl -X POST https://your-project.vercel.app/api/start

# Get trades
curl https://your-project.vercel.app/api/trades
```

## Project Structure

```
SMC-Bot/
├── api/
│   └── index.py           # Main Flask app (Vercel serverless function)
├── vercel.json            # Vercel configuration
├── requirements.txt       # Python dependencies
├── config.py              # Bot configuration
├── main.py                # Original bot logic (can still run locally)
├── deriv_api.py           # Deriv API client
├── smc_engine.py          # SMC analysis engine
├── ai_analyzer.py         # AI analysis module
├── trade_manager.py       # Trade execution
└── ...other files
```

## Available API Endpoints

### GET /
Health check and service info

**Response:**
```json
{
  "status": "healthy",
  "service": "SMC Trading Bot API",
  "timestamp": "2024-01-01T00:00:00",
  "environment": "demo"
}
```

### GET /api/health
Quick health check

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2024-01-01T00:00:00"
}
```

### GET /api/status
Current bot status

**Response:**
```json
{
  "bot_status": {
    "running": false,
    "started_at": null,
    "last_price": null,
    "active_trades": 0,
    "total_pnl": 0.0,
    "message": "Bot not initialized"
  },
  "timestamp": "2024-01-01T00:00:00"
}
```

### POST /api/start
Start the trading bot

**Response:**
```json
{
  "success": true,
  "message": "Bot started successfully",
  "status": { ...bot_status }
}
```

### POST /api/stop
Stop the trading bot

**Response:**
```json
{
  "success": true,
  "message": "Bot stopped successfully"
}
```

### GET /api/trades
Get recent trades

**Response:**
```json
{
  "trades": [...],
  "total_trades": 42,
  "timestamp": "2024-01-01T00:00:00"
}
```

## Important Notes

### Limitations of Serverless Architecture

1. **Function Timeout**: Vercel functions have a 60-second timeout on Pro plan (10 seconds on free tier)
   - The bot cannot run continuous loops in a single function call
   - Solution: Use a background job service or cron jobs

2. **Persistent Connections**: WebSocket connections to Deriv API will not persist across invocations
   - Solution: Use a dedicated server for the live trading loop, or use Vercel's background functions

3. **Stateless Functions**: Each function invocation is independent
   - Bot state is not preserved between requests
   - Solution: Use a database to store bot state and trades

### Recommended Architecture for Live Trading

For live trading, use **one of these approaches**:

**Option 1: Hybrid Setup (Recommended)**
- Keep your local bot running with the current `main.py`
- Use Vercel API only for status checks and trade monitoring
- Deploy the API to Vercel for remote monitoring

**Option 2: Dedicated Server**
- Deploy to a service with persistent connections: Railway, Render, Heroku
- Use Vercel only for the API dashboard

**Option 3: Background Jobs**
- Use Vercel Cron (coming soon) or external cron service
- Make periodic API calls to trigger bot logic

## Local Development

```bash
# Run locally
python api/index.py

# Access at http://localhost:3000
```

## Troubleshooting

### Port Issues
If port 3000 is in use, specify a different port:
```bash
PORT=8000 python api/index.py
```

### Module Import Errors
Ensure all bot modules are in the root directory alongside `api/`

### Environment Variables Not Loading
Check Vercel dashboard → Settings → Environment Variables

## Next Steps

1. Test locally with `python api/index.py`
2. Deploy to Vercel with `vercel --prod`
3. For continuous live trading, deploy the bot to a persistent host (Render, Railway, or Heroku). Use the `web` process for API and the `worker` process to run `main.py` continuously.
4. Set up a database (Render Postgres, Railway, MongoDB Atlas) to persist bot state and trades

## Continuous Deployment Guide (Render / Railway / Heroku)

This section explains how to deploy the bot on a provider that supports persistent processes.

### Recommended: Render

1. Create an account on https://render.com
2. Create a new **Web Service** for the API:
  - Build Command: `pip install -r requirements.txt`
  - Start Command: `gunicorn api.index:app -b 0.0.0.0:$PORT --workers 1`
  - Set environment variables (APP_ID, DEMO_MODE, etc.) in Render's dashboard

3. Create a new **Background Worker** for the bot:
  - Repository: same repo
  - Start Command: `python main.py`
  - Set the same environment variables

### Railway

1. Create a Railway project and connect your GitHub repo
2. Add two services: one web service (API) and one worker (bot)
3. Set environment variables in Railway dashboard

### Heroku

1. Create a Heroku app
2. Add a `Procfile` (this repo already contains one):
  - `web: gunicorn api.index:app -b 0.0.0.0:$PORT --workers 1`
  - `worker: python main.py`
3. Push to Heroku Git and scale the worker: `heroku ps:scale worker=1`
4. Set environment variables in Heroku dashboard

## Support

- Vercel Docs: https://vercel.com/docs
- Flask Docs: https://flask.palletsprojects.com
- Deriv API Docs: https://api.deriv.com

