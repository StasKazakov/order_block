""""This module defines the buy/sell order block type"""
import sqlite3
import pandas as pd
from openpyxl import Workbook
from core.models import OrderCandle, Candle, OrderBlock
from core.setings import timeframes
  
# Connecting to the database
def check_order_block(timeframe):
    db_filename = "btc_data.db"
    conn = sqlite3.connect(db_filename)

    # Loading data from two tables into a DataFrame
    query_order_blocks = f"""SELECT timestamp, open, high, low, close, volume FROM order_block_btc_{timeframe}"""
    query_candles = f"""SELECT timestamp, open, high, low, close, volume FROM btc_usdt_{timeframe}"""

    df_order_blocks = pd.read_sql(query_order_blocks, conn)
    df_candles = pd.read_sql(query_candles, conn)

    # Creating OrderBlock and Candle objects
    order_candles = [OrderCandle(row.timestamp, row.open, row.high, row.low, row.close, row.volume) for _, row in df_order_blocks.iterrows()]
    candles = [Candle(row.timestamp, row.open, row.high, row.low, row.close, row.volume) for _, row in df_candles.iterrows()]

    order_blocks = []  

    for order_candle in order_candles:
        next_candles = [c for c in candles if c.timestamp > order_candle.timestamp][:5]

        if len(next_candles) < 5:
            order_type = "Neutral"  
        else:
            
            next_highs = [c.high for c in next_candles]
            next_lows = [c.low for c in next_candles]

            # Logic for determining Buy/Sell
            if order_candle.low < min(next_lows):
                order_type = "buy"
            elif order_candle.high > max(next_highs):
                order_type = "sell"
            else:
                order_type = "Neutral"

        order_blocks.append((order_candle.timestamp, order_type))


    # Assigning a type to each OrderCandle
    for oc in order_candles:
        for ob in order_blocks:
            if oc.timestamp == ob[0]:  
                oc.type = ob[1]  
                break

    # Creating OrderBlock only for Buy/Sell
    order_blocks = []
    for oc in order_candles:
        if oc.type == "buy":
            high = (oc.high + oc.low) / 2
            low = oc.low
        elif oc.type == "sell":
            high = oc.high
            low = (oc.high + oc.low) / 2
        else:
            continue  

        order_blocks.append(OrderBlock(oc.timestamp, high, low, oc.type))


    # Checking for order block breakouts
    order_blocks_to_remove = []

    for ob in order_blocks:
        if ob.type == "buy":
            
            if any(candle.low < ob.low for candle in candles if candle.timestamp > ob.timestamp):
                order_blocks_to_remove.append(ob)
            
        elif ob.type == "sell":
            
            if any(candle.high > ob.high for candle in candles if candle.timestamp > ob.timestamp):
                order_blocks_to_remove.append(ob)

    order_blocks = [ob for ob in order_blocks if ob not in order_blocks_to_remove]
    buy_order_blocks = [ob for ob in order_blocks if ob.type.lower() == "buy"]
    sell_order_blocks = [ob for ob in order_blocks if ob.type.lower() == "sell"]

    print(f"Всего Buy: {len(buy_order_blocks)}, Sell: {len(sell_order_blocks)}")

    buy_order_blocks = buy_order_blocks[-5:]
    sell_order_blocks = sell_order_blocks[-5:]

    order_blocks = buy_order_blocks + sell_order_blocks
    for ob in order_blocks:
        print(type(ob.low))

    print(f"После объединения: {len(order_blocks)}")

    order_blocks = order_blocks[-10:]

    print(f"Итоговое количество order_blocks: {len(order_blocks)}")

    # Создание DataFrame из списка ордер-блоков
    order_blocks_df = pd.DataFrame.from_records(
        [(ob.timestamp, ob.high, ob.low, ob.type) for ob in order_blocks],
        columns=['timestamp', 'high', 'low', 'type']
    )

    # Запись данных в базу данных
    order_blocks_df.to_sql(f'check_order_blocks_{timeframe}', conn, if_exists='replace', index=False)
    conn.close()
    

for timeframe in timeframes:
    check_order_block(timeframe)
    