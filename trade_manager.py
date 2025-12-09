
# # trade_manager.py - FINAL MULTI-PAIR VERSION (PERFECT)
# import time
# from deriv_api import DerivAPI
# from config import MAX_CONCURRENT_TRADES

# class TradeManager:
#     def __init__(self, api: DerivAPI):
#         self.api = api
#         self.open_trades = {}      # {symbol: trade_dict}
#         self.trade_history = []

#     def can_open_new_trade(self):
#         return len(self.open_trades) < MAX_CONCURRENT_TRADES

#     def execute_trade(self, signal: dict, symbol: str):
#         if not self.open_trades.get(symbol):
#             print(f"⚠️  {symbol} already has an open trade. Skipping.")
#             return False

#         if not self.can_open_new_trade():
#             print(f"⚠️ Global max concurrent trades reached ({MAX_CONCURRENT_TRADES}) - skipping {symbol}")
#             return False

#         # Add metadata
#         signal['entry_time'] = time.time()
#         signal['contract_id'] = f"DEMO_{symbol}_{int(time.time())}"
#         signal['symbol'] = symbol

#         self.open_trades[symbol] = signal

#         print(f"\n🚀 {symbol} TRADE EXECUTED 🚀")
#         print(f"Direction: {signal['signal']}")
#         print(f"Entry: {signal['entry']:.4f} | SL: {signal['sl']:.4f} | TP: {signal['tp']:.4f}")
#         print(f"POI: {signal.get('poi_type', 'N/A')} | Confluence: {signal['confluence']:.1f}")
#         print(f"Reason: {signal['reason']}\n")

#         self.trade_history.append(signal.copy())
#         return True

#     def update_trailing_sl(self, current_price: float, trade: dict, poi_price: float = None):
#         """Your sacred 75% rule with retest protection - now works per trade"""
#         entry = trade['entry']
#         tp = trade['tp']
#         current_sl = trade['sl']

#         if trade['signal'] == 'BUY':
#             profit_so_far = current_price - entry
#             distance_to_tp = tp - entry

#             if profit_so_far >= 0.75 * distance_to_tp:
#                 if poi_price and abs(current_price - poi_price) < distance_to_tp * 0.15:
#                     new_sl = entry  # Breakeven if retest risk
#                 else:
#                     new_sl = entry + (profit_so_far * 0.1)  # Lock 10% profit

#                 if new_sl > current_sl:
#                     old_sl = current_sl
#                     trade['sl'] = new_sl
#                     print(f"🛡️  {trade['symbol']} SL trailed {old_sl:.4f} → {new_sl:.4f} (75% rule + retest protection)")

#         elif trade['signal'] == 'SELL':
#             profit_so_far = entry - current_price
#             distance_to_tp = entry - tp

#             if profit_so_far >= 0.75 * distance_to_tp:
#                 if poi_price and abs(current_price - poi_price) < distance_to_tp * 0.15:
#                     new_sl = entry
#                 else:
#                     new_sl = entry - (profit_so_far * 0.1)

#                 if new_sl < current_sl:
#                     old_sl = current_sl
#                     trade['sl'] = new_sl
#                     print(f"🛡️  {trade['symbol']} SL trailed {old_sl:.4f} → {new_sl:.4f} (75% rule + retest protection)")

#     def check_exit_and_trail_all(self, current_prices: dict, poi_dict: dict):
#         """Check exits + trailing for ALL open trades"""
#         for symbol in list(self.open_trades.keys()):
#             trade = self.open_trades[symbol]
#             price = current_prices.get(symbol)
#             poi_price = poi_dict.get(symbol)

#             if price is None:
#                 continue

#             # Update trailing SL first
#             self.update_trailing_sl(price, trade, poi_price)

#             # Check exit conditions
#             entry = trade['entry']
#             sl = trade['sl']
#             tp = trade['tp']

#             hit_tp = (trade['signal'] == 'BUY' and price >= tp) or (trade['signal'] == 'SELL' and price <= tp)
#             hit_sl = (trade['signal'] == 'BUY' and price <= sl) or (trade['signal'] == 'SELL' and price >= sl)

#             if hit_tp or hit_sl:
#                 reason = "TAKE PROFIT HIT 🔥🔥🔥" if hit_tp else "STOP LOSS 😤"
#                 exit_price = tp if hit_tp else sl
#                 profit = (exit_price - entry) if trade['signal'] == 'BUY' else (entry - exit_price)

#                 print(f"\n{reason} on {symbol}")
#                 print(f"Entry: {entry:.4f} → Exit: {exit_price:.4f} | Profit: {profit:+.4f} points\n")

#                 # Update history
#                 for hist_trade in self.trade_history:
#                     if hist_trade.get('contract_id') == trade['contract_id']:
#                         hist_trade['profit'] = profit
#                         hist_trade['exit_price'] = exit_price
#                         break

#                 del self.open_trades[symbol]

#     def get_stats(self):
#         wins = len([t for t in self.trade_history if t.get('profit', 0) > 0])
#         total = len(self.trade_history)
#         winrate = (wins / total * 100) if total > 0 else 0
#         return {
#             "total_trades": total,
#             "wins": wins,
#             "winrate": round(winrate, 2),
#             "active_trades": len(self.open_trades)
#         }










# trade_manager.py - NOW WITH REAL RISK MANAGEMENT + AUTO COMPOUNDING
import time
import csv
import os
from datetime import datetime
from config import BASE_STAKE, RISK_PER_TRADE, MAX_CONCURRENT_TRADES_BASE, MAX_CONCURRENT_TRADES_TIER2, MAX_CONCURRENT_TRADES_TIER3

class TradeManager:
    def __init__(self, api):
        self.api = api
        self.open_trades = {}
        self.trade_history = []
        self.starting_balance = 10.0
        self.current_balance = 10.0
        self.peak_balance = 10.0
        self.load_history()

    def load_history(self):
        """Load trade history from CSV file if it exists"""
        try:
            if os.path.exists("trades.csv"):
                with open("trades.csv", "r") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        # Convert string values to appropriate types
                        trade = {
                            'entry_time': row.get('Time', ''),
                            'symbol': row.get('Symbol', ''),
                            'direction': row.get('Direction', ''),
                            'entry': float(row.get('Entry', 0)),
                            'sl': float(row.get('SL', 0)),
                            'tp': float(row.get('TP', 0)),
                            'stake': float(row.get('Stake', 0.35)),
                            'profit': float(row.get('Profit', 0)) if row.get('Profit') else None,
                            'balance': float(row.get('Balance', 10.0))
                        }
                        self.trade_history.append(trade)
                print(f"📊 Loaded {len(self.trade_history)} historical trades")
        except Exception as e:
            print(f"⚠️ Could not load trade history: {e}")

    def get_dynamic_stake(self):
        balance = self.api.get_balance()
        if balance >= 300:
            return min(BASE_STAKE * 10, 50)
        elif balance >= 100:
            return min(BASE_STAKE * 5, 20)
        elif balance >= 30:
            return min(BASE_STAKE * 3, 10)
        return BASE_STAKE

    def get_max_concurrent(self):
        balance = self.api.get_balance()
        if balance >= 100:
            return MAX_CONCURRENT_TRADES_TIER3
        elif balance >= 30:
            return MAX_CONCURRENT_TRADES_TIER2
        return MAX_CONCURRENT_TRADES_BASE

    def execute_trade(self, signal: dict, symbol: str):
        stake = self.get_dynamic_stake()
        max_trades = self.get_max_concurrent()

        current_on_symbol = len([t for t in self.open_trades.values() if t.get('symbol') == symbol])

        # DUPLICATION LOGIC WHEN BALANCE HIGH
        if self.api.get_balance() >= 30 and current_on_symbol == 0:
            duplicates = 2 if self.api.get_balance() >= 100 else 1
            for i in range(duplicates + 1):
                self._place_real_contract(signal, symbol, stake)

        # Normal execution
        if len(self.open_trades) >= max_trades:
            return False

        # Add trade details
        signal['stake'] = stake
        signal['entry_time'] = datetime.now().strftime("%H:%M:%S")
        signal['symbol'] = symbol
        signal['entry'] = self.api.get_latest_price(symbol)

        trade_id = f"{symbol}_{datetime.now().strftime('%H%M%S')}"
        self.open_trades[trade_id] = signal
        self.log_trade(signal)
        print(f"EXECUTED {symbol} | Stake: ${stake} | Balance: ${self.api.get_balance():.2f}")

    def log_trade(self, trade):
        with open("trades.csv", "a", newline='') as f:
            writer = csv.writer(f)
            if f.tell() == 0:
                writer.writerow(["Time", "Symbol", "Direction", "Entry", "SL", "TP", "Stake", "Profit", "Balance"])
            writer.writerow([
                trade['entry_time'], 
                trade['symbol'], 
                trade.get('signal', ''), 
                trade.get('entry', 0),
                trade.get('sl', 0), 
                trade.get('tp', 0), 
                trade.get('stake', 0.35), 
                trade.get('profit', ''), 
                self.api.get_balance()
            ])

    def _place_real_contract(self, signal, symbol, stake):
        """Place real contract with Deriv API (placeholder method)"""
        print(f"📊 Placing real contract: {symbol} {signal.get('signal')} @ ${stake}")

    def check_exit_and_trail_all(self, current_prices, poi_for_trailing):
        """Check exit conditions for all open trades and update trailing SL"""
        trades_to_remove = []
        
        for trade_id, trade in self.open_trades.items():
            symbol = trade.get('symbol')
            current_price = current_prices.get(symbol)
            
            if current_price is None:
                continue
                
            # Update trailing stop loss based on POI
            self.update_trailing_sl(trade_id, current_price, poi_for_trailing.get(symbol))
            
            # Check exit conditions
            if self.should_exit_trade(trade_id, current_price):
                trades_to_remove.append(trade_id)
        
        # Remove closed trades
        for trade_id in trades_to_remove:
            self.close_trade(trade_id)

    def update_trailing_sl(self, trade_id, current_price, poi_price):
        """Update trailing stop loss based on price movement and POI"""
        trade = self.open_trades.get(trade_id)
        if not trade:
            return
            
        # Basic trailing logic - adjust based on your strategy
        if trade.get('signal') == 'buy':
            if poi_price and current_price > poi_price:
                trade['sl'] = max(trade.get('sl', 0), poi_price)
        elif trade.get('signal') == 'sell':
            if poi_price and current_price < poi_price:
                trade['sl'] = min(trade.get('sl', float('inf')), poi_price)

    def should_exit_trade(self, trade_id, current_price):
        """Check if trade should be exited based on SL/TP or other conditions"""
        trade = self.open_trades.get(trade_id)
        if not trade:
            return True
            
        sl = trade.get('sl')
        tp = trade.get('tp')
        
        if trade.get('signal') == 'buy':
            if current_price <= sl or current_price >= tp:
                return True
        elif trade.get('signal') == 'sell':
            if current_price >= sl or current_price <= tp:
                return True
                
        return False

    def close_trade(self, trade_id):
        """Close a trade and record P&L"""
        trade = self.open_trades.get(trade_id)
        if not trade:
            return
            
        # Calculate P&L (simplified - adjust based on your contract specifics)
        entry = trade.get('entry', 0)
        current_price = self.api.get_latest_price(trade.get('symbol'))
        stake = trade.get('stake', 0.35)
        
        if trade.get('signal') == 'buy':
            profit = (current_price - entry) * stake * 100  # Simplified P&L calculation
        else:  # sell
            profit = (entry - current_price) * stake * 100
            
        trade['profit'] = profit
        trade['exit_time'] = datetime.now().strftime("%H:%M:%S")
        
        # Update balance
        self.current_balance = self.api.get_balance()
        self.update_peak_balance()
        
        # Move to history
        self.trade_history.append(trade)
        del self.open_trades[trade_id]
        
        # Update log with profit
        self.log_trade(trade)
        
        print(f"📊 CLOSED {trade.get('symbol')} | P&L: ${profit:.2f} | Balance: ${self.current_balance:.2f}")

    def get_winrate(self):
        """Calculate win rate from trade history"""
        if not self.trade_history:
            return 0
        wins = len([t for t in self.trade_history if t.get('profit', 0) > 0])
        return round((wins / len(self.trade_history)) * 100, 1)

    def get_drawdown(self):
        """Calculate current drawdown percentage"""
        if self.peak_balance <= 0:
            return 0
        current_balance = self.api.get_balance()
        drawdown = ((self.peak_balance - current_balance) / self.peak_balance) * 100
        return round(max(0, drawdown), 1)

    def update_peak_balance(self):
        """Update peak balance for drawdown calculation"""
        current_balance = self.api.get_balance()
        if current_balance > self.peak_balance:
            self.peak_balance = current_balance

    def get_stats(self):
        """Get comprehensive trading statistics"""
        return {
            'winrate': self.get_winrate(),
            'drawdown': self.get_drawdown(),
            'total_trades': len(self.trade_history),
            'open_trades': len(self.open_trades),
            'total_profit': round(self.api.get_balance() - self.starting_balance, 2),
            'peak_balance': self.peak_balance
        }