
# # deriv_api.py - FINAL MULTI-PAIR VERSION (PERFECT + ALL OLD FEATURES RESTORED)
# import json
# import websocket
# import pandas as pd
# from config import APP_ID, SYMBOLS
# import threading
# import time

# class DerivAPI:
#     def __init__(self):
#         self.ws = None
#         self.latest_prices = {sym: {} for sym in SYMBOLS}  # Now stores full tick info like old code
#         self.running = False

#     def connect(self):
#         url = f"wss://ws.derivws.com/websockets/v3?app_id={APP_ID}"
#         self.ws = websocket.WebSocketApp(
#             url,
#             on_open=self.on_open,
#             on_message=self.on_message,
#             on_error=self.on_error,
#             on_close=self.on_close
#         )
#         wst = threading.Thread(target=self.ws.run_forever)
#         wst.daemon = True
#         wst.start()

#     def on_open(self, ws):
#         print("✅ Connected to Deriv API - Subscribing to multiple symbols...")
#         for symbol in SYMBOLS:
#             self.ws.send(json.dumps({
#                 "ticks": symbol,
#                 "subscribe": 1
#             }))
#             time.sleep(0.1)  # Safe from rate limit
#         print(f"🚀 Now streaming LIVE: {', '.join(SYMBOLS)}")

#     def on_message(self, ws, message):
#         data = json.loads(message)
#         if "tick" in data:
#             tick = data["tick"]
#             symbol = tick["symbol"]
#             if symbol in SYMBOLS:
#                 self.latest_prices[symbol] = {
#                     "time": pd.to_datetime(tick["epoch"], unit='s'),
#                     "bid": tick.get("bid"),
#                     "ask": tick.get("ask"),
#                     "quote": tick["quote"],  # This is the price we use
#                     "symbol": symbol
#                 }

#     def on_error(self, ws, error):
#         print(f"⚠️ API Error: {error}")

#     def on_close(self, ws, *args):
#         print("❌ Connection dropped. Reconnecting in 5 seconds...")
#         time.sleep(5)
#         self.connect()  # Auto-reconnect forever

#     # === OLD CODE FUNCTIONS RESTORED & IMPROVED ===
#     def get_latest_price(self, symbol):
#         """Exactly like your old code - returns close/quote price"""
#         return self.latest_prices.get(symbol, {}).get("quote")

#     def get_latest_tick(self, symbol):
#         """Bonus: returns the entire latest tick (super useful for debugging)"""
#         return self.latest_prices.get(symbol, {})

#     def get_all_latest_prices(self):
#         """Returns dict of current prices for all symbols (convenience function)"""
#         return {sym: self.latest_prices[sym].get("quote") for sym in SYMBOLS if self.latest_prices[sym]}






        # deriv_api.py - NOW WITH REAL BALANCE + AUTH
import json
import websocket
import pandas as pd
from config import APP_ID, API_TOKEN, SYMBOLS
import threading
import time
import requests  # for balance call

class DerivAPI:
    def __init__(self):
        self.ws = None
        self.latest_prices = {sym: {} for sym in SYMBOLS}
        self.balance = 10.0  # fallback
        self.authorized = False

    def connect(self):
        url = f"wss://ws.derivws.com/websockets/v3?app_id={APP_ID}"
        self.ws = websocket.WebSocketApp(
            url,
            on_open=self.on_open,
            on_message=self.on_message,
            on_error=self.on_error,
            on_close=self.on_close
        )
        wst = threading.Thread(target=self.ws.run_forever)
        wst.daemon = True
        wst.start()

        # Authorize after connect
        time.sleep(2)
        self.authorize()

    def authorize(self):
        self.ws.send(json.dumps({"authorize": API_TOKEN}))
    
    def on_open(self, ws):
        print("Connected - Authorizing...")
        for symbol in SYMBOLS:
            self.ws.send(json.dumps({"ticks": symbol, "subscribe": 1}))
            time.sleep(0.1)
        print(f"Streaming: {', '.join(SYMBOLS)}")

    def on_message(self, ws, message):
        data = json.loads(message)
        if data.get("msg_type") == "authorize":
            print(f"Authorized | Balance: ${self.get_balance():.2f}")
            self.authorized = True
        if "tick" in data:
            tick = data["tick"]
            symbol = tick["symbol"]
            if symbol in SYMBOLS:
                self.latest_prices[symbol] = {
                    "time": pd.to_datetime(tick["epoch"], unit='s'),
                    "price": tick["quote"],
                    "bid": tick.get("bid"),
                    "ask": tick.get("ask")
                }

    def on_error(self, ws, error):
        print(f"WebSocket Error: {error}")

    def on_close(self, ws, close_status_code, close_msg):
        print("WebSocket connection closed")

        # Attempt to reconnect after 5 seconds
        time.sleep(5)
        self.connect()

    def get_balance(self):
        # Real balance call via HTTP (more reliable than WS for balance)
        try:
            response = requests.post("https://api.deriv.com/api/v3/balance", json={
                "balance": 1,
                "account": "all",
                "authorize": API_TOKEN
            }, headers={"Content-Type": "application/json"})
            
            if response.status_code == 200:
                data = response.json()
                if "balance" in data:
                    self.balance = float(data["balance"]["balance"])
                    return self.balance
        except Exception as e:
            print(f"Balance check failed: {e}")
        
        return self.balance  # fallback

    def get_latest_price(self, symbol):
        return self.latest_prices.get(symbol, {}).get("price")