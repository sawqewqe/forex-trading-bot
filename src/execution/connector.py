from flask import Flask, request, jsonify
import logging
import alpaca_trade_api as tradeapi

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Alpaca credentials (get these from your Alpaca dashboard)
ALPACA_API_KEY = "PKBMOSS1AD0BLVPYXA87"
ALPACA_SECRET_KEY = "YrAQnjU96c5o0Dtg942Y9pgAre3JTugSaJWo4BUx"
ALPACA_BASE_URL = "https://paper-api.alpaca.markets"  # Use paper trading for testing

# Initialize Alpaca API
api = tradeapi.REST(ALPACA_API_KEY, ALPACA_SECRET_KEY, ALPACA_BASE_URL, api_version='v2')

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    logging.info(f"Received data: {data}")

    action = data.get('action')
    symbol = data.get('symbol')  # Use 'symbol' for Alpaca (e.g., "EURUSD")
    quantity = data.get('quantity')

    if action and symbol and quantity:
        response = execute_trade(action, symbol, quantity)
        return jsonify(response), 200
    else:
        return jsonify({"error": "Invalid data"}), 400

def execute_trade(action, symbol, quantity):
    side = "buy" if action.lower() == "buy" else "sell"
    try:
        order = api.submit_order(
            symbol=symbol,
            qty=quantity,
            side=side,
            type='market',
            time_in_force='gtc'
        )
        logging.info(f"Trade executed: {order}")
        return {"status": "submitted", "order_id": order.id}
    except Exception as e:
        logging.error(f"Error executing trade: {e}")
        return {"error": str(e)}

if __name__ == '__main__':
    app.run(port=5000)