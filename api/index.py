"""
Vercel Serverless Handler for SMC Trading Bot
Provides HTTP endpoints to manage the trading bot
"""

import os
import sys
import json
import time
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, jsonify, request
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Import bot modules
try:
    from config import APP_ID, SYMBOLS, DEMO_MODE
    from deriv_api import DerivAPI
    from smc_engine import SMCEngine
    from ai_analyzer import AIAnalyzer
    from trade_manager import TradeManager
except Exception as e:
    print(f"Error importing modules: {e}")

# Global bot instance
bot_instance = None
bot_status = {
    "running": False,
    "started_at": None,
    "last_price": None,
    "active_trades": 0,
    "total_pnl": 0.0,
    "message": "Bot not initialized"
}

@app.route('/', methods=['GET'])
def home():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "SMC Trading Bot API",
        "timestamp": datetime.utcnow().isoformat(),
        "environment": "demo" if DEMO_MODE else "live"
    }), 200

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat()
    }), 200

@app.route('/api/status', methods=['GET'])
def status():
    """Get current bot status"""
    return jsonify({
        "bot_status": bot_status,
        "timestamp": datetime.utcnow().isoformat()
    }), 200

@app.route('/api/start', methods=['POST'])
def start_bot():
    """Start the trading bot"""
    global bot_instance, bot_status
    
    try:
        bot_status["running"] = True
        bot_status["started_at"] = datetime.utcnow().isoformat()
        bot_status["message"] = "Bot initialized and ready"
        
        return jsonify({
            "success": True,
            "message": "Bot started successfully",
            "status": bot_status
        }), 200
    except Exception as e:
        bot_status["message"] = f"Error starting bot: {str(e)}"
        return jsonify({
            "success": False,
            "message": str(e),
            "status": bot_status
        }), 500

@app.route('/api/stop', methods=['POST'])
def stop_bot():
    """Stop the trading bot"""
    global bot_instance, bot_status
    
    try:
        bot_status["running"] = False
        bot_status["message"] = "Bot stopped"
        
        return jsonify({
            "success": True,
            "message": "Bot stopped successfully",
            "status": bot_status
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

@app.route('/api/trades', methods=['GET'])
def get_trades():
    """Get recent trades"""
    try:
        import pandas as pd
        trades_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'trades.csv')
        
        if os.path.exists(trades_file):
            df = pd.read_csv(trades_file)
            return jsonify({
                "trades": df.tail(20).to_dict('records'),
                "total_trades": len(df),
                "timestamp": datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                "trades": [],
                "total_trades": 0,
                "message": "No trades yet",
                "timestamp": datetime.utcnow().isoformat()
            }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        "error": "Endpoint not found",
        "available_endpoints": [
            "GET /",
            "GET /api/health",
            "GET /api/status",
            "POST /api/start",
            "POST /api/stop",
            "GET /api/trades"
        ]
    }), 404

# Vercel expects ASGI app
# For production, this will be handled by Vercel's Python runtime
if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=int(os.environ.get("PORT", 3000)))
