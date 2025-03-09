import ccxt

timeframes = ["5m", "15m", "1h", "4h"]

currency_pair = "BTC/USDT"

table_names = {
    "5m": "btc_usdt_5m",
    "15m": "btc_usdt_15m",
    "1h": "btc_usdt_1h",
    "4h": "btc_usdt_4h"
}

check_tables = {
    "5m": "check_order_blocks_5m",
    "15m": "check_order_blocks_15m",
    "1h": "check_order_blocks_1h",
    "4h": "check_order_blocks_4h" 
}

db_filename = "btc_data.db"

binance = ccxt.binance({"options": {"defaultType": "future"}})

DATABASE_URL= "postgresql://postgres:aweZX95XkN@db.xuccaqgktluebtvlmqzs.supabase.co:5432/postgres"
