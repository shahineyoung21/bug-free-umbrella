
import requests
from datetime import datetime, timezone


class BinanceMarketAgent:
    """
    Binance market data agent.
    Read-only: no account access and no trading orders.
    """

    BASE_URL = "https://data-api.binance.vision"

    def __init__(self, symbols=None, interval="1h"):
        self.symbols = symbols or ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
        self.interval = interval
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Binance-Market-Agent/1.0"
        })

    def get_market_data(self, symbol):
        try:
            price_response = self.session.get(
                f"{self.BASE_URL}/api/v3/ticker/price",
                params={"symbol": symbol},
                timeout=10
            )
            price_response.raise_for_status()
            price = price_response.json()

            candles_response = self.session.get(
                f"{self.BASE_URL}/api/v3/klines",
                params={
                    "symbol": symbol,
                    "interval": self.interval,
                    "limit": 100
                },
                timeout=10
            )
            candles_response.raise_for_status()
            candles = candles_response.json()

            return {
                "symbol": symbol,
                "price": float(price["price"]),
                "interval": self.interval,
                "candles": [
                    {
                        "time": datetime.fromtimestamp(
                            candle[0] / 1000,
                            tz=timezone.utc
                        ).isoformat(),
                        "open": float(candle[1]),
                        "high": float(candle[2]),
                        "low": float(candle[3]),
                        "close": float(candle[4]),
                        "volume": float(candle[5])
                    }
                    for candle in candles
                ]
            }

        except requests.RequestException as error:
            return {
                "symbol": symbol,
                "error": str(error)
            }

    def run(self):
        print("=== BINANCE MARKET AGENT ===")

        for symbol in self.symbols:
            data = self.get_market_data(symbol)

            if "error" in data:
                print(f"\n{symbol}: ERROR - {data['error']}")
                continue

            print(f"\nSymbol: {data['symbol']}")
            print(f"Price: {data['price']}")
            print(f"Interval: {data['interval']}")
            print(f"Candles received: {len(data['candles'])}")

            if data["candles"]:
                print("Latest candle:", data["candles"][-1])


if __name__ == "__main__":
    agent = BinanceMarketAgent()
    agent.run()
              
