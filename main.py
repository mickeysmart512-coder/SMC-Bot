# # main.py - THE FULL AI SMC TRADING BOT (November 2025 Edition)
# import time
# import pandas as pd
# import plotly.graph_objects as go
# from plotly.subplots import make_subplots
# from deriv_api import DerivAPI
# from smc_engine import SMCEngine
# from ai_analyzer import AIAnalyzer
# from trade_manager import TradeManager
# from config import SYMBOL, CONFLUENCE_THRESHOLD

# # ====================== INITIALIZE EVERYTHING ======================
# print("🚀 INITIALIZING GOD-TIER SMC AI BOT...")
# api = DerivAPI()
# smc = SMCEngine(lookback=300, swing_length=20)
# ai = AIAnalyzer()
# trader = TradeManager(api)

# # Connect to Deriv
# api.connect()
# time.sleep(3)  # Wait for connection

# # Data storage for multi-timeframe data
# ohlc_5m = pd.DataFrame()
# ohlc_15m = pd.DataFrame()
# ohlc_1h = pd.DataFrame()
# ohlc_4h = pd.DataFrame()

# # Live Plotly Dashboard Setup
# fig = make_subplots(
#     rows=3, cols=1,
#     shared_xaxes=True,
#     subplot_titles=("Live Price + SMC Zones", "Confluence Score (Higher = Stronger Setup)", "Trade History P&L"),
#     vertical_spacing=0.05,
#     row_heights=[0.6, 0.2, 0.2]
# )
# fig.update_layout(height=900, title_text=f"🔥 LIVE SMC AI BOT - {SYMBOL} 🔥", template="plotly_dark")
# fig.show()

# print("✅ BOT IS LIVE. Waiting for the perfect setup...\n")

# # ====================== MAIN LIVE LOOP ======================
# while True:
#     try:
#         price = api.get_latest_price()
#         if price is None:
#             time.sleep(1)
#             continue

#         # === Build 5m candle from ticks (simplified for speed) ===
#         new_row = pd.DataFrame([{
#             'time': pd.Timestamp.now(),
#             'open': price,
#             'high': price,
#             'low': price,
#             'close': price
#         }])
        
#         ohlc_5m = pd.concat([ohlc_5m, new_row], ignore_index=True)
#         ohlc_5m = ohlc_5m.last(500)  # keep memory low

#         # Resample to higher timeframes
#         ohlc_15m = ohlc_5m['close'].resample('15T').ohlc()
#         ohlc_1h = ohlc_5m['close'].resample('1H').ohlc()
#         ohlc_4h = ohlc_5m['close'].resample('4H').ohlc()

#         # Drop NaN rows after resample
#         ohlc_15m.dropna(inplace=True)
#         ohlc_1h.dropna(inplace=True)
#         ohlc_4h.dropna(inplace=True)

#         if len(ohlc_5m) < 100:  # Wait for enough data
#             time.sleep(1)
#             continue

#         # === RUN SMC ENGINE ON ALL TIMEFRAMES ===
#         df_5m = smc.process(ohlc_5m.copy())
#         df_15m = smc.process(ohlc_15m.copy())
#         df_1h = smc.process(ohlc_1h.copy())
#         df_4h = smc.process(ohlc_4h.copy())

#         # === UPDATE AI CONTEXT ===
#         ai.update_multi_timeframe_context(df_4h, df_1h, df_15m, df_5m)

#         # === GENERATE SIGNAL ===
#         signal = ai.generate_signal(df_5m)

#         # === EXECUTE IF SIGNAL ===
#         if signal and trader.open_trade is None:
#             trader.execute_trade(signal)

#         # === MANAGE OPEN TRADE (Trailing SL, exit) ===
#         if trader.open_trade:
#             trader.update_trailing_sl(price, ai.poi[1] if ai.poi else None)
#             trader.check_exit_conditions(price)

#         # ====================== LIVE DASHBOARD UPDATE ======================
#         fig.data = []  # Clear

#         # Candles
#         fig.add_trace(go.Candlestick(
#             x=df_5m.index[-100:],
#             open=df_5m['open'][-100:],
#             high=df_5m['high'][-100:],
#             low=df_5m['low'][-100:],
#             close=df_5m['close'][-100:],
#             name="Price"
#         ), row=1, col=1)

#         # SMC Zones (example: bullish OB, FVG, etc.)
#         latest = df_5m.iloc[-1]
#         if not pd.isna(latest['bullish_ob']):
#             fig.add_hline(y=latest['bullish_ob'], line=dict(color="green", dash="dash"), row=1, col=1)
#         if not pd.isna(latest['fvg_up']):
#             fig.add_hline(y=latest['fvg_up'], line=dict(color="lime", width=3), row=1, col=1)

#         # Confluence Score
#         fig.add_trace(go.Scatter(
#             x=df_5m.index[-100:],
#             y=df_5m['confluence_score'][-100:],
#             mode='lines',
#             name='Confluence Score',
#             line=dict(color='purple')
#         ), row=2, col=1)

#         # P&L if trade closed
#         if trader.trade_history:
#             profits = [t.get('profit', 0) for t in trader.trade_history]
#             fig.add_trace(go.Bar(
#                 x=list(range(len(profits))),
#                 y=profits,
#                 name="Trade P&L",
#                 marker_color=['green' if p > 0 else 'red' for p in profits]
#             ), row=3, col=1)

#         fig.update_layout(title_text=f"🔥 LIVE SMC AI BOT - {SYMBOL} | Last Price: {price:.4f} | Confluence: {latest['confluence_score']:.1f}")
#         fig.update_xaxes(rangeslider_visible=False)

#         time.sleep(0.5)  # Smooth update

#     except Exception as e:
#         print(f"Error: {e}")
#         time.sleep(5)










# main.py - FINAL MULTI-PAIR SMC AI BOT (November 2025 - PERFECTION ACHIEVED)
import time
import pandas as pd
import threading
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from flask import Flask, jsonify, render_template_string

from deriv_api import DerivAPI
from smc_engine import SMCEngine
from ai_analyzer import AIAnalyzer
from trade_manager import TradeManager
from config import SYMBOLS

print("🔥 INITIALIZING MULTI-PAIR SMC AI BOT - 4 MARKETS HUNTED SIMULTANEOUSLY 🔥")

# Initialize core components
api = DerivAPI()
smc = SMCEngine(lookback=300, swing_length=20)
ai = AIAnalyzer()
trader = TradeManager(api)

# Connect to Deriv
api.connect()
time.sleep(4)

# Data storage for all symbols
data_store = {sym: pd.DataFrame() for sym in SYMBOLS}

# ===================== PLOTLY DASHBOARD (Hottest Pair) =====================
fig = make_subplots(
    rows=3, cols=1,
    shared_xaxes=True,
    subplot_titles=("Live Price + SMC Zones (Hottest Pair)", "Confluence Score", "Global Trade History P&L"),
    vertical_spacing=0.05,
    row_heights=[0.6, 0.2, 0.2]
)
fig.update_layout(height=950, title_text="🚀 MULTI-PAIR SMC AI BOT LIVE", template="plotly_dark")
fig.show()



# ===================== PROFESSIONAL FLASK DASHBOARD =====================
app = Flask(__name__)

@app.route('/')
def dashboard():
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>SMC Dashboard</title>
  <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
  <style>
    :root {
      --primary: #00ff88;
      --secondary: #0088ff;
      --dark-bg: #0a0a0a;
      --card-bg: #1a1a1a;
      --danger: #ff4444;
      --warning: #ffaa00;
      --text: #ffffff;
    }
    
    * {
      margin: 0;
      padding: 0;
      box-sizing: border-box;
    }
    
    body {
      background: var(--dark-bg);
      color: var(--text);
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      min-height: 100vh;
      overflow-x: hidden;
    }
    
    .dashboard {
      padding: 20px;
      max-width: 1400px;
      margin: 0 auto;
    }
    
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 30px;
      padding: 20px;
      background: linear-gradient(135deg, var(--card-bg) 0%, #2a2a2a 100%);
      border-radius: 16px;
      border: 1px solid #333;
    }
    
    .logo {
      display: flex;
      align-items: center;
      gap: 15px;
    }
    
    .logo i {
      font-size: 2.5rem;
      color: var(--primary);
    }
    
    .logo h1 {
      font-size: 2rem;
      background: linear-gradient(45deg, var(--primary), var(--secondary));
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      font-weight: 700;
    }
    
    .status-badge {
      background: var(--primary);
      color: var(--dark-bg);
      padding: 8px 16px;
      border-radius: 20px;
      font-weight: 600;
      font-size: 0.9rem;
    }
    
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 20px;
      margin-bottom: 30px;
    }
    
    .card {
      background: var(--card-bg);
      padding: 25px;
      border-radius: 16px;
      border: 1px solid #333;
      transition: all 0.3s ease;
      position: relative;
      overflow: hidden;
    }
    
    .card::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      height: 3px;
      background: linear-gradient(90deg, var(--primary), var(--secondary));
    }
    
    .card:hover {
      transform: translateY(-5px);
      box-shadow: 0 10px 30px rgba(0, 255, 136, 0.1);
    }
    
    .card-header {
      display: flex;
      justify-content: between;
      align-items: center;
      margin-bottom: 15px;
    }
    
    .card-title {
      font-size: 1rem;
      color: #888;
      font-weight: 500;
    }
    
    .card-icon {
      width: 40px;
      height: 40px;
      border-radius: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      background: rgba(0, 255, 136, 0.1);
      color: var(--primary);
    }
    
    .card-value {
      font-size: 2.2rem;
      font-weight: 700;
      margin: 10px 0;
    }
    
    .positive { color: var(--primary); }
    .negative { color: var(--danger); }
    .neutral { color: var(--text); }
    
    .card-change {
      font-size: 0.9rem;
      display: flex;
      align-items: center;
      gap: 5px;
    }
    
    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 15px;
      margin-top: 20px;
    }
    
    .stat-item {
      text-align: center;
      padding: 15px;
      background: rgba(255, 255, 255, 0.05);
      border-radius: 10px;
    }
    
    .stat-value {
      font-size: 1.5rem;
      font-weight: 700;
      margin-bottom: 5px;
    }
    
    .stat-label {
      font-size: 0.8rem;
      color: #888;
    }
    
    .chart-container {
      background: var(--card-bg);
      padding: 25px;
      border-radius: 16px;
      border: 1px solid #333;
      margin-bottom: 30px;
    }
    
    .chart-placeholder {
      height: 200px;
      background: linear-gradient(45deg, rgba(0, 255, 136, 0.1), rgba(0, 136, 255, 0.1));
      border-radius: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #888;
      font-size: 1.1rem;
    }
    
    .trades-table {
      width: 100%;
      background: var(--card-bg);
      border-radius: 16px;
      border: 1px solid #333;
      overflow: hidden;
    }
    
    .table-header {
      padding: 20px;
      border-bottom: 1px solid #333;
      font-weight: 600;
    }
    
    .table-content {
      padding: 20px;
    }
    
    .trade-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 15px 0;
      border-bottom: 1px solid #333;
    }
    
    .trade-item:last-child {
      border-bottom: none;
    }
    
    .trade-pair {
      font-weight: 600;
    }
    
    .trade-profit {
      font-weight: 700;
    }
    
    .loading {
      opacity: 0.7;
      pointer-events: none;
    }
    
    @media (max-width: 768px) {
      .header {
        flex-direction: column;
        gap: 15px;
        text-align: center;
      }
      
      .grid {
        grid-template-columns: 1fr;
      }
      
      .card-value {
        font-size: 1.8rem;
      }
    }
  </style>
</head>
<body>
  <div class="dashboard">
    <!-- Header -->
    <div class="header">
      <div class="logo">
        <i class="fas fa-robot"></i>
        <h1>SMC </h1>
      </div>
      <div class="status-badge" id="status">
        <i class="fas fa-circle"></i> LIVE
      </div>
    </div>
    
    <!-- Main Metrics Grid -->
    <div class="grid">
      <!-- Balance Card -->
      <div class="card">
        <div class="card-header">
          <div class="card-title">PORTFOLIO BALANCE</div>
          <div class="card-icon">
            <i class="fas fa-wallet"></i>
          </div>
        </div>
        <div class="card-value positive" id="balance">$0.00</div>
        <div class="card-change">
          <i class="fas fa-arrow-up"></i>
          <span id="balanceChange">+0.0% today</span>
        </div>
      </div>
      
      <!-- Total Profit Card -->
      <div class="card">
        <div class="card-header">
          <div class="card-title">TOTAL PROFIT</div>
          <div class="card-icon">
            <i class="fas fa-chart-line"></i>
          </div>
        </div>
        <div class="card-value positive" id="profit">$0.00</div>
        <div class="card-change">
          <i class="fas fa-calendar"></i>
          <span>All time</span>
        </div>
      </div>
      
      <!-- Win Rate Card -->
      <div class="card">
        <div class="card-header">
          <div class="card-title">WIN RATE</div>
          <div class="card-icon">
            <i class="fas fa-trophy"></i>
          </div>
        </div>
        <div class="card-value positive" id="winrate">0%</div>
        <div class="stats-grid">
          <div class="stat-item">
            <div class="stat-value" id="winTrades">0</div>
            <div class="stat-label">Wins</div>
          </div>
          <div class="stat-item">
            <div class="stat-value" id="lossTrades">0</div>
            <div class="stat-label">Losses</div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Secondary Metrics Grid -->
    <div class="grid">
      <div class="card">
        <div class="card-header">
          <div class="card-title">ACTIVE TRADES</div>
          <div class="card-icon">
            <i class="fas fa-play-circle"></i>
          </div>
        </div>
        <div class="card-value neutral" id="runningTrades">0</div>
        <div class="card-change">
          <i class="fas fa-sync"></i>
          <span>Real-time</span>
        </div>
      </div>
      
      <div class="card">
        <div class="card-header">
          <div class="card-title">TOTAL TRADES</div>
          <div class="card-icon">
            <i class="fas fa-exchange-alt"></i>
          </div>
        </div>
        <div class="card-value neutral" id="totalTrades">0</div>
        <div class="card-change">
          <i class="fas fa-history"></i>
          <span>Lifetime</span>
        </div>
      </div>
      
      <div class="card">
        <div class="card-header">
          <div class="card-title">MAX DRAWDOWN</div>
          <div class="card-icon">
            <i class="fas fa-chart-area"></i>
          </div>
        </div>
        <div class="card-value positive" id="drawdown">0%</div>
        <div class="card-change">
          <i class="fas fa-shield-alt"></i>
          <span>Risk Management</span>
        </div>
      </div>
    </div>
    
    <!-- Performance Chart -->
    <div class="chart-container">
      <div class="card-header">
        <div class="card-title">PERFORMANCE CHART</div>
        <div class="card-icon">
          <i class="fas fa-chart-bar"></i>
        </div>
      </div>
      <div class="chart-placeholder">
        <i class="fas fa-chart-line"></i>
        Real-time Performance Monitoring
      </div>
    </div>
    
    <!-- Recent Trades -->
    <div class="trades-table">
      <div class="table-header">
        RECENT TRADES
      </div>
      <div class="table-content" id="recentTrades">
        <div class="trade-item">
          <div class="trade-pair">No trades yet</div>
          <div class="trade-profit">-</div>
        </div>
      </div>
    </div>
  </div>

  <script>
    async function updateDashboard() {
      try {
        document.body.classList.add('loading');
        const response = await fetch('/api/stats');
        const data = await response.json();
        
        if (data.error) {
          console.error('API Error:', data.error);
          return;
        }
        
        // Update main metrics
        document.getElementById('balance').textContent = '$' + data.balance.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2});
        document.getElementById('profit').textContent = (data.total_profit >= 0 ? '+' : '') + '$' + Math.abs(data.total_profit).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2});
        document.getElementById('profit').className = 'card-value ' + (data.total_profit >= 0 ? 'positive' : 'negative');
        
        document.getElementById('winrate').textContent = data.winrate + '%';
        document.getElementById('totalTrades').textContent = data.total_trades;
        document.getElementById('runningTrades').textContent = data.running_trades;
        document.getElementById('drawdown').textContent = data.drawdown.toFixed(1) + '%';
        document.getElementById('drawdown').className = 'card-value ' + (data.drawdown <= 5 ? 'positive' : data.drawdown <= 10 ? 'warning' : 'negative');
        
        // Update additional stats
        document.getElementById('winTrades').textContent = data.win_trades || 0;
        document.getElementById('lossTrades').textContent = data.loss_trades || 0;
        
        // Update recent trades
        if (data.recent_trades && data.recent_trades.length > 0) {
          const tradesHtml = data.recent_trades.map(trade => `
            <div class="trade-item">
              <div class="trade-pair">${trade.pair} - ${trade.type}</div>
              <div class="trade-profit ${trade.profit >= 0 ? 'positive' : 'negative'}">
                ${trade.profit >= 0 ? '+' : ''}${trade.profit.toFixed(2)}%
              </div>
            </div>
          `).join('');
          document.getElementById('recentTrades').innerHTML = tradesHtml;
        }
        
      } catch (error) {
        console.error('Dashboard update error:', error);
      } finally {
        document.body.classList.remove('loading');
      }
    }
    
    // Update every 3 seconds
    setInterval(updateDashboard, 3000);
    updateDashboard();
    
    // Add some visual effects
    document.addEventListener('DOMContentLoaded', function() {
      const cards = document.querySelectorAll('.card');
      cards.forEach((card, index) => {
        card.style.animationDelay = (index * 0.1) + 's';
      });
    });
  </script>
</body>
</html>
''')

@app.route('/api/stats')
def stats():
    try:
        current_balance = api.get_balance()
        total_trades = len(trader.trade_history)
        win_trades = len([t for t in trader.trade_history if t.get('profit', 0) > 0])
        loss_trades = len([t for t in trader.trade_history if t.get('profit', 0) <= 0])
        
        # Get recent trades (last 5)
        recent_trades = trader.trade_history[-5:] if trader.trade_history else []
        
        return jsonify({
            "balance": current_balance,
            "total_profit": current_balance - 10.0,  # Adjust starting balance as needed
            "total_trades": total_trades,
            "winrate": round((win_trades / total_trades * 100) if total_trades > 0 else 0, 1),
            "running_trades": len(trader.open_trades),
            "drawdown": trader.get_drawdown(),
            "win_trades": win_trades,
            "loss_trades": loss_trades,
            "recent_trades": [
                {
                    "pair": trade.get('pair', 'N/A'),
                    "type": trade.get('type', 'N/A'),
                    "profit": trade.get('profit', 0)
                }
                for trade in recent_trades
            ]
        })
    except Exception as e:
        print(f"Stats error: {e}")
        return jsonify({"error": str(e)})

def run_flask():
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False, threaded=True)

def open_browser_tab():
    import webbrowser
    time.sleep(3)
    webbrowser.open_new_tab('http://127.0.0.1:5000')

# Start Flask server in background
flask_thread = threading.Thread(target=run_flask, daemon=True)
flask_thread.start()

# Open custom dashboard automatically
browser_thread = threading.Thread(target=open_browser_tab, daemon=True)
browser_thread.start()

print("✅ Plotly Chart Dashboard → Opened")
print("✅ Custom Live Stats Dashboard → http://127.0.0.1:5000 (opening in new tab now...)")
print("✅ BOT IS LIVE ON ALL PAIRS:", ", ".join(SYMBOLS))
print("   Hunting the strongest SMC setup across every market... \n")



# ===================== MAIN BOT LOOP =====================
while True:
    try:
        current_prices = {}
        confluence_scores = {}
        poi_for_trailing = {}
        best_symbol = SYMBOLS[0]
        best_confluence = -999
        best_df_5m = None

        for symbol in SYMBOLS:
            price = api.get_latest_price(symbol)
            if price is None:
                continue

            current_prices[symbol] = price

            # Append new tick
            new_tick = pd.DataFrame([{
                "time": pd.Timestamp.now(),
                "open": price, "high": price, "low": price, "close": price
            }])
            data_store[symbol] = pd.concat([data_store[symbol], new_tick], ignore_index=True)
            data_store[symbol] = data_store[symbol].tail(600)

            if len(data_store[symbol]) < 150:
                continue

            # Resample to multiple timeframes
            df_5m = data_store[symbol].set_index('time')['close'].resample('5T').ohlc().dropna()
            df_15m = data_store[symbol].set_index('time')['close'].resample('15T').ohlc().dropna()
            df_1h = data_store[symbol].set_index('time')['close'].resample('1H').ohlc().dropna()
            df_4h = data_store[symbol].set_index('time')['close'].resample('4H').ohlc().dropna()

            if len(df_5m) < 50:
                continue

            # Run SMC analysis
            df_5m_smc = smc.process(df_5m.reset_index())
            df_15m_smc = smc.process(df_15m.reset_index())
            df_1h_smc = smc.process(df_1h.reset_index())
            df_4h_smc = smc.process(df_4h.reset_index())

            # Update AI context
            ai.update_multi_timeframe_context(df_4h_smc, df_1h_smc, df_15m_smc, df_5m_smc)

            # Generate signal
            signal = ai.generate_signal(df_5m_smc)
            if signal:
                trader.execute_trade({**signal, "symbol": symbol}, symbol)

           
            latest_confluence = df_5m_smc['confluence_score'].iloc[-1]
            confluence_scores[symbol] = latest_confluence
            if abs(latest_confluence) > abs(best_confluence):
                best_confluence = latest_confluence
                best_symbol = symbol
                best_df_5m = df_5m_smc

            # Store POI for trailing
            latest = df_5m_smc.iloc[-1]
            poi_for_trailing[symbol] = (
                latest.get('bullish_ob') or latest.get('bearish_ob') or
                latest.get('fvg_up') or latest.get('fvg_down') or latest.get('inverse_fvg_up')
            )

        # Manage open trades (trailing + exit)
        trader.check_exit_and_trail_all(current_prices, poi_for_trailing)

        # Update Plotly dashboard with hottest pair
        if best_df_5m is not None:
            fig.data = []
            recent = best_df_5m.tail(100)

            # Candlesticks
            fig.add_trace(go.Candlestick(
                x=recent.index,
                open=recent['open'], high=recent['high'],
                low=recent['low'], close=recent['close'],
                name=f"{best_symbol} Price"
            ), row=1, col=1)

            # SMC Zones
            l = recent.iloc[-1]
            if not pd.isna(l['bullish_ob']):
                fig.add_hline(y=l['bullish_ob'], line=dict(color="green", dash="dash"), row=1, col=1)
            if not pd.isna(l['bearish_ob']):
                fig.add_hline(y=l['bearish_ob'], line=dict(color="red", dash="dash"), row=1, col=1)
            if not pd.isna(l['fvg_up']):
                fig.add_hline(y=l['fvg_up'], line=dict(color="lime", width=3), row=1, col=1)
            if not pd.isna(l['fvg_down']):
                fig.add_hline(y=l['fvg_down'], line=dict(color="orange", width=3), row=1, col=1)

            # Confluence score line
            fig.add_trace(go.Scatter(x=recent.index, y=recent['confluence_score'],
                                    mode='lines', name='Confluence',
                                    line=dict(color='purple', width=3)), row=2, col=1)

            # P&L bars
            if trader.trade_history:
                profits = [t.get('profit', 0) for t in trader.trade_history]
                fig.add_trace(go.Bar(
                    x=list(range(len(profits))), y=profits,
                    marker_color=['green' if p > 0 else 'red' for p in profits],
                    name="P&L"
                ), row=3, col=1)

            # Live title
            price_str = " | ".join([f"{s}: {current_prices.get(s,0):.5f} ({confluence_scores.get(s,0):+.1f})" for s in SYMBOLS])
            fig.update_layout(title_text=f"🔥 {best_symbol} LIVE (Confluence: {best_confluence:+.1f}) | {price_str}")

        time.sleep(0.5)

    except Exception as e:
        print(f"⚠️ Loop error: {e}")
        time.sleep(5)