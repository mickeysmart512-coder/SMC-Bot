# check_trade_status.py
import json
import websocket
from config import APP_ID, API_TOKEN

def check_trade_status(contract_id):
    print(f"🔍 Checking status of contract: {contract_id}")
    
    def on_message(ws, message):
        data = json.loads(message)
        print(f"📊 {data}")
        
        if data.get("msg_type") == "proposal_open_contract":
            contract = data.get('proposal_open_contract', {})
            print("\n🎯 TRADE STATUS:")
            print(f"   Contract ID: {contract.get('contract_id')}")
            print(f"   Status: {contract.get('status')}")
            print(f"   Entry Spot: {contract.get('entry_spot')}")
            print(f"   Current Spot: {contract.get('current_spot')}")
            print(f"   Payout: ${contract.get('payout')}")
            print(f"   Profit: ${contract.get('profit')}")
            print(f"   Is Expired: {contract.get('is_expired')}")
            
        ws.close()
    
    def on_open(ws):
        ws.send(json.dumps({"authorize": API_TOKEN}))
        # Wait for auth then check contract
        import time
        time.sleep(1)
        ws.send(json.dumps({"proposal_open_contract": 1, "contract_id": contract_id}))
    
    ws = websocket.WebSocketApp(
        f"wss://ws.derivws.com/websockets/v3?app_id={APP_ID}",
        on_message=on_message,
        on_open=on_open
    )
    
    ws.run_forever()

# Check your specific trade
check_trade_status(299809401588)