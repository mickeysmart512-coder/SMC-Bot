# real_trade_test.py - FIXED VERSION
import json
import websocket
import time
from config import APP_ID, API_TOKEN

def place_real_trade_test():
    print("🧪 PLACING REAL TRADE TEST...")
    
    trade_placed = False
    trade_result = None
    authorized = False  # Track authorization state
    
    def on_message(ws, message):
        nonlocal trade_placed, trade_result, authorized
        
        # Debug: Print raw message first
        print(f"📨 RAW MESSAGE: {message}")
        
        try:
            # Parse JSON data
            if isinstance(message, str):
                data = json.loads(message)
            else:
                print(f"❌ Unexpected message type: {type(message)}")
                return
                
            print(f"📊 PARSED DATA: {data}")
            
            # Handle different message types
            msg_type = data.get("msg_type")
            
            if msg_type == "authorize":
                if authorized:
                    print("🔄 Already authorized, ignoring duplicate message")
                    return
                    
                if data.get("error"):
                    print(f"❌ AUTH ERROR: {data['error']['message']}")
                    return
                    
                print("✅ Authorization SUCCESSFUL!")
                print(f"💰 Balance: {data.get('authorize', {}).get('balance', {}).get('balance', 'N/A')}")
                authorized = True
                
                # Wait a bit then place trade
                time.sleep(2)
                
                # PLACE A REAL TRADE - SIMPLE CALL OPTION
                trade_request = {
                    "buy": 1,
                    "price": 10,  # $1 stake
                    "parameters": {
                        "amount": 1,
                        "basis": "stake",
                        "contract_type": "CALL",
                        "currency": "USD",
                        "duration": 1,  # 1 minute
                        "duration_unit": "m",
                        "symbol": "R_100",  # Use Volatility 100
                        "barrier": "+0.00"
                    }
                }
                
                print("🎯 SENDING REAL TRADE REQUEST...")
                print(f"📤 Trade: {trade_request}")
                ws.send(json.dumps(trade_request))
                
            elif msg_type == "buy":
                if data.get("error"):
                    print(f"❌ TRADE ERROR: {data['error']['message']}")
                    return
                    
                trade_placed = True
                trade_result = data
                print("🎉 ✅ TRADE PLACED SUCCESSFULLY!")
                print(f"📊 Contract ID: {data.get('buy', {}).get('contract_id')}")
                print(f"💵 Buy Price: ${data.get('buy', {}).get('buy_price', 0)}")
                
                # Check contract details after a delay
                if data.get('buy', {}).get('contract_id'):
                    time.sleep(2)
                    ws.send(json.dumps({"proposal_open_contract": 1, "contract_id": data['buy']['contract_id']}))
                else:
                    # If no contract ID, close after a delay
                    time.sleep(3)
                    ws.close()
                    
            elif msg_type == "proposal_open_contract":
                print("📊 CONTRACT DETAILS:")
                contract_data = data.get('proposal_open_contract', {})
                print(f"   Status: {contract_data.get('status')}")
                print(f"   Current Spot: {contract_data.get('current_spot')}")
                print(f"   Payout: {contract_data.get('payout')}")
                print(f"   Profit: {contract_data.get('profit')}")
                
                # Close connection after getting contract details
                time.sleep(3)
                ws.close()
                
            elif data.get("error"):
                print(f"❌ ERROR: {data.get('error', {}).get('message')}")
                
        except json.JSONDecodeError as e:
            print(f"❌ JSON Parse Error: {e}")
            print(f"📨 Raw message that failed: {message}")
        except Exception as e:
            print(f"❌ Unexpected error in on_message: {e}")
            import traceback
            print(f"🔍 Stack trace: {traceback.format_exc()}")
    
    def on_error(ws, error):
        print(f"❌ WebSocket Error: {error}")
    
    def on_close(ws, close_status_code, close_msg):
        print("🔌 Connection closed")
        if trade_placed:
            print("🎯 TEST COMPLETE: Trade was placed successfully!")
            print("   Check your Deriv account → Portfolio → Open Positions")
        else:
            print("❌ TEST FAILED: No trade was placed")
    
    def on_open(ws):
        print("🔗 Connected to Deriv - Authorizing...")
        # Send authorization immediately upon connection
        auth_message = {"authorize": API_TOKEN}
        print(f"📤 Sending auth: {auth_message}")
        ws.send(json.dumps(auth_message))
    
    # Use the same WebSocket setup as the working test
    ws = websocket.WebSocketApp(
        f"wss://ws.derivws.com/websockets/v3?app_id={APP_ID}",
        on_open=on_open,
        on_message=on_message,
        on_error=on_error,
        on_close=on_close
    )
    
    print("🔄 Starting WebSocket connection...")
    ws.run_forever()

# Alternative simpler version that's more robust
def simple_working_trade_test():
    """Simplified version that should work"""
    print("🧪 SIMPLE WORKING TRADE TEST...")
    
    def on_message(ws, message):
        print(f"📨 {message}")
        data = json.loads(message)
        
        if data.get("msg_type") == "authorize" and not data.get("error"):
            print("✅ Authorized! Placing trade...")
            time.sleep(1)
            
            # Simple trade
            trade = {
                "buy": 1,
                "price": 10,
                "parameters": {
                    "amount": 10,
                    "basis": "stake",
                    "contract_type": "CALL", 
                    "currency": "USD",
                    "duration": 1,
                    "duration_unit": "m",
                    "symbol": "R_100",
                    "barrier": "+0.00"
                }
            }
            print("🎯 Sending trade...")
            ws.send(json.dumps(trade))
            
        elif data.get("msg_type") == "buy":
            if data.get("error"):
                print(f"❌ Trade error: {data['error']}")
            else:
                print("🎉 TRADE SUCCESS!")
                print(f"Contract ID: {data.get('buy', {}).get('contract_id')}")
                # Wait and check contract
                time.sleep(2)
                ws.send(json.dumps({
                    "proposal_open_contract": 1, 
                    "contract_id": data['buy']['contract_id']
                }))
                
        elif data.get("msg_type") == "proposal_open_contract":
            print("📊 Contract details received")
            print(f"Status: {data.get('proposal_open_contract', {}).get('status')}")
            time.sleep(2)
            ws.close()
    
    def on_error(ws, error):
        print(f"❌ Error: {error}")
    
    def on_open(ws):
        print("🔗 Connected")
        ws.send(json.dumps({"authorize": API_TOKEN}))
    
    ws = websocket.WebSocketApp(
        f"wss://ws.derivws.com/websockets/v3?app_id={APP_ID}",
        on_message=on_message,
        on_error=on_error,
        on_open=on_open
    )
    
    ws.run_forever()

if __name__ == "__main__":
    # Use the simple version first
    print("🚀 RUNNING SIMPLE VERSION...")
    simple_working_trade_test()