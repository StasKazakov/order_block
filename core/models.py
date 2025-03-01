class OrderCandle:
    def __init__(self, timestamp, open_price, high, low, close, volume):
        self.timestamp = timestamp
        self.open = open_price
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume
        self.type = None

    def __repr__(self):
        return (f"OrderCandle(timestamp={self.timestamp}, open={self.open}, "
                f"high={self.high}, low={self.low}, close={self.close}, "
                f"volume={self.volume}, type={self.type})")


class Candle:
    def __init__(self, timestamp, open_price, high, low, close, volume):
        self.timestamp = timestamp
        self.open = open_price
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume

    def __repr__(self):
        return (f"Candle(timestamp={self.timestamp}, open={self.open}, "
                f"high={self.high}, low={self.low}, close={self.close}, volume={self.volume})")

class OrderBlock:
    def __init__(self, timestamp,high, low, type_):
        self.timestamp = timestamp
        self.high = high
        self.low = low
        self.type = type_

    def __repr__(self):
        return f"OrderBlock(timestamp={self.timestamp}, high={self.high}, low={self.low}, type={self.type})"