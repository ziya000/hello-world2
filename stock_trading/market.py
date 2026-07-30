import random

from .exceptions import UnknownSymbolError
from .models import Stock

DEFAULT_STOCKS = [
    Stock("AAPL", "Apple Inc.", 195.00),
    Stock("MSFT", "Microsoft Corp.", 425.00),
    Stock("GOOGL", "Alphabet Inc.", 165.00),
    Stock("AMZN", "Amazon.com Inc.", 185.00),
    Stock("TSLA", "Tesla Inc.", 245.00),
    Stock("NVDA", "NVIDIA Corp.", 120.00),
    Stock("META", "Meta Platforms Inc.", 480.00),
    Stock("NFLX", "Netflix Inc.", 650.00),
]


class Market:
    """A simulated market with randomly fluctuating stock prices."""

    def __init__(self, stocks=None, volatility: float = 0.02, seed=None):
        self.stocks = {s.symbol: s for s in (stocks or DEFAULT_STOCKS)}
        self.volatility = volatility
        self._rng = random.Random(seed)

    def symbols(self):
        return sorted(self.stocks)

    def get_stock(self, symbol: str) -> Stock:
        symbol = symbol.upper()
        try:
            return self.stocks[symbol]
        except KeyError:
            raise UnknownSymbolError(symbol) from None

    def get_price(self, symbol: str) -> float:
        return self.get_stock(symbol).price

    def tick(self) -> None:
        """Advance every stock's price by one random step."""
        for stock in self.stocks.values():
            change_pct = self._rng.gauss(0, self.volatility)
            new_price = stock.price * (1 + change_pct)
            stock.price = round(max(new_price, 0.01), 2)

    def to_dict(self) -> dict:
        return {
            "volatility": self.volatility,
            "stocks": [s.to_dict() for s in self.stocks.values()],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Market":
        stocks = [Stock.from_dict(s) for s in data.get("stocks", [])]
        return cls(stocks=stocks or None, volatility=data.get("volatility", 0.02))
