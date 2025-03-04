import ccxt

timeframes = ["5m", "15m", "1h", "4h"]

currency_pair = "BTC/USDT"

table_names = {
    "5m": "btc_usdt_5m",
    "15m": "btc_usdt_15m",
    "1h": "btc_usdt_1h",
    "4h": "btc_usdt_4h"
}

db_filename = "btc_data.db"

binance = ccxt.binance({"options": {"defaultType": "future"}})