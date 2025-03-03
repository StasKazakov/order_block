import ccxt

# Function to get the current BTC price and timestamp at the futures market
def get_current_price():
    exchange = ccxt.binance({
        "options": {"defaultType": "future"} 
    })

    ticker = exchange.fetch_ticker("BTC/USDT")
    current_price = ticker["last"]
    timestamp = ticker["timestamp"]

    return current_price, timestamp