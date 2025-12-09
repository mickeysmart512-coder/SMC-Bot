# SMC-Bot

This repository contains the SMC trading bot. This README provides quick deployment instructions for continuous hosting platforms (Render/Railway/Heroku).

## Quick Deploy (Render)

1. Push your repo to GitHub
2. Create a Render account and connect your GitHub repo
3. Create a Web Service for the API with:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn api.index:app -b 0.0.0.0:$PORT --workers 1`
4. Create a Background Worker for the bot with Start Command: `python main.py`
5. Set environment variables in Render dashboard (APP_ID, DEMO_MODE, etc.)

## Local testing

```bash
# Run API locally
python api/index.py

# Run bot locally
python main.py
```
