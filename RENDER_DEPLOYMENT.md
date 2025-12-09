# Deploy SMC Bot to Render - Complete Guide

Render is the easiest way to host your bot continuously for free. Follow these exact steps.

## What You'll Deploy

- **Web Service (API)**: Runs the Flask API on `https://your-bot.onrender.com` for monitoring
- **Background Worker**: Runs `python main.py` continuously to trade 24/7

## Prerequisites

- GitHub account (free at https://github.com)
- Render account (free at https://render.com)
- Your Deriv API credentials (APP_ID)

---

## STEP 1: Push Your Code to GitHub

### If you haven't created a GitHub repo yet:

```bash
# Navigate to your project folder
cd c:\Users\DELL\SMC-Bot

# Initialize Git
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: SMC Bot for Render deployment"

# Create a new repo on GitHub.com, then:
git remote add origin https://github.com/YOUR_USERNAME/smc-bot.git
git branch -M main
git push -u origin main
```

### If you already have a GitHub repo:

```bash
# Just push the latest changes
git add .
git commit -m "Add Render deployment files"
git push origin main
```

---

## STEP 2: Create Render Web Service (API)

1. Go to https://render.com and log in (create account if needed)
2. Click **New +** → **Web Service**
3. Click **Connect repository** and select your `smc-bot` repo
4. Fill in these details:

| Field | Value |
|-------|-------|
| **Name** | `smc-bot-api` |
| **Environment** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn api.index:app -b 0.0.0.0:$PORT --workers 1` |
| **Plan** | `Free` |

5. Click **Create Web Service**

### Add Environment Variables to Web Service:

1. After service is created, go to **Environment** tab
2. Add these variables:
   ```
   APP_ID=your_actual_app_id_here
   DEMO_MODE=true
   PYTHONUNBUFFERED=1
   ```
3. Click **Save**

---

## STEP 3: Create Render Background Worker (Bot)

1. Go back to https://render.com
2. Click **New +** → **Background Worker**
3. Click **Connect repository** and select your `smc-bot` repo again
4. Fill in these details:

| Field | Value |
|-------|-------|
| **Name** | `smc-bot-worker` |
| **Environment** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `python main.py` |
| **Plan** | `Free` |

5. Click **Create Background Worker**

### Add Environment Variables to Worker:

1. After worker is created, go to **Environment** tab
2. Add the **same** variables as the Web Service:
   ```
   APP_ID=your_actual_app_id_here
   DEMO_MODE=true
   PYTHONUNBUFFERED=1
   ```
3. Click **Save**

---

## STEP 4: Verify Deployment

### Check API is working:

After deployment finishes (~3-5 minutes), your Render dashboard will show:
- `smc-bot-api` service with a URL like `https://smc-bot-api.onrender.com`
- Click the URL and you should see:
  ```json
  {
    "status": "healthy",
    "service": "SMC Trading Bot API",
    "timestamp": "2024-01-01T...",
    "environment": "demo"
  }
  ```

### Check bot is running:

1. Go to `smc-bot-worker` service
2. Click **Logs** tab
3. You should see bot startup messages from `main.py`

### Monitor bot continuously:

1. Keep the **Logs** tab open in the worker
2. You'll see real-time trading activity
3. Bot runs 24/7 without stopping (as long as Render service is active)

---

## STEP 5: Access Your Bot (Optional)

### Check bot status via API:

```bash
curl https://smc-bot-api.onrender.com/api/status
```

### View recent trades:

```bash
curl https://smc-bot-api.onrender.com/api/trades
```

---

## Troubleshooting

### Bot not starting?

1. Check **Worker Logs** for errors
2. Verify `APP_ID` is set correctly in Environment variables
3. Check that `main.py` doesn't have hardcoded port or threading issues

### API returning 502 Bad Gateway?

1. Check **Web Service Logs** for Python errors
2. Ensure `requirements.txt` has all dependencies
3. Try restarting the service from the dashboard

### WebSocket connection failing?

If you see WebSocket errors in logs:
- This is expected if Deriv API connection has issues
- Bot will retry automatically
- Check that `DEMO_MODE=true` for testing

---

## Cost & Usage

### Free Tier Limits:
- **Web Service**: Auto-pauses after 15 minutes of inactivity (fine for API, it won't be idle)
- **Background Worker**: Runs continuously without pause ✅
- **Monthly hours**: 750 hours free (enough for 24/7 × ~30 days)

### Upgrade if needed:
- Paid tier starts at **$7/month per service**
- Worth it if you want guaranteed 24/7 uptime

---

## Next Steps

1. **Push code to GitHub** (Step 1)
2. **Create Web Service** (Step 2)
3. **Create Background Worker** (Step 3)
4. **Monitor logs** and confirm bot is trading

---

## Optional: Use Railway Instead

If you prefer Railway (similar to Render):

1. Go to https://railway.app
2. Create new project → Import from GitHub
3. Set environment variables
4. Create two services: one running `gunicorn api.index:app...` and one running `python main.py`

---

## Questions?

Check the logs in your Render dashboard. Most issues show up there with clear error messages.

Bot should start trading immediately once deployed! 🚀
