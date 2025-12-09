# # config.py
# APP_ID = 111409  # ← Change this to your real app_id after registering
# SYMBOL = "R_75"  # Volatility 75 (change to "R_100", "1HZ100V", etc. later)
# TIMEFRAMES = ["5m", "15m", "1h", "4h"]  # We will use all
# CONFLUENCE_THRESHOLD = 4  # Minimum score to consider a setup valid
# RISK_PERCENT = 1.0  # % of account per trade (for future money management)
# DEMO_MODE = True  # Keep True until you're rich






# # config.py - FINAL OPTIMIZED FOR YOUR SMC BOT (November 2025)
# APP_ID = 111409  # Your real app_id (keep it safe)

# # THE 3 DEADLIEST PAIRS FOR YOUR SMC BOT RIGHT NOW
# SYMBOLS = [
#     "1HZ100V",   # Volatility 100 (1s) ← GOD TIER for scalping (fastest, cleanest moves)
#     "R_100",     # Volatility 100 ← Perfect balance of speed + structure (your main cash cow)
#     "R_75"       # Volatility 75 ← The most respected SMC pair on Deriv (insane accuracy)
# ]

# # Optional 4th pair if you want chaos (uncomment to activate)
# # "1HZ10V"     # Volatility 10 (1s) ← Super fast scalps, lower vol but deadly with your OTE

# CONFLUENCE_THRESHOLD = 8          # Keep at 8+ → only god setups (your additions made this nuclear)
# MAX_CONCURRENT_TRADES = 3          # Now you can run 3 trades at once safely
# RISK_PERCENT = 1.0                 # Keep for now
# DEMO_MODE = True                   # Stay True until you're ready to go live

# # Bonus settings you can play with later
# TIMEFRAME_PRIMARY = "5m"           # Entry timeframe
# TIMEFRAME_BIAS = "4h"              # Directional bias






# config.py - FINAL PROFESSIONAL VERSION
APP_ID = 111409                              # Your app_id
API_TOKEN = "N6559b5t7s72fZ7"  # ← GET THIS FROM Deriv → Settings → API Token (create one with "Read" + "Trade" permissions)

SYMBOLS = ["1HZ100V", "R_100", "R_75"]        

CONFLUENCE_THRESHOLD = 8
MAX_CONCURRENT_TRADES_BASE = 1               # At $10-$29
MAX_CONCURRENT_TRADES_TIER2 = 3              # At $30+
MAX_CONCURRENT_TRADES_TIER3 = 6              # At $100+

BASE_STAKE = 0.35                            # Starting stake at $10 capital
RISK_PER_TRADE = 0.01                        # 1% max risk per trade (will be calculated dynamically)
MIN_STAKE = 0.35
MAX_STAKE = 50.0

DEMO_MODE = True                             # Set False when you're ready to go nuclear

# Dashboard settings
DASHBOARD_PORT = 5000