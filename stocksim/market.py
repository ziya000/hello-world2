"""A simulated stock market with random-walk pricing.

No network access or external data is used: prices evolve from a seeded
pseudo-random walk so runs are reproducible and the simulator works fully
offline.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

DEFAULT_PRICES = {
    "AAPL": 190.00,
    "GOOG": 140.00,
    "AMZN": 145.00,
    "MSFT": 370.00,
    "TSLA": 250.00,
}

# Max fraction a price can move (up or down) in a single tick.
VOLATILITY = 0.02
MIN_PRICE = 0.01


@dataclass
class Market:
    prices: dict[str, float] = field(default_factory=lambda: dict(DEFAULT_PRICES))
    ticks: int = 0
    _rng: random.Random = field(default_factory=random.Random, repr=False)

    @classmethod
    def new(cls, seed: int | None = None, prices: dict[str, float] | None = None) -> "Market":
        market = cls(prices=dict(prices) if prices else dict(DEFAULT_PRICES))
        market._rng = random.Random(seed)
        return market

    def tickers(self) -> list[str]:
        return sorted(self.prices)

    def quote(self, ticker: str) -> float:
        ticker = ticker.upper()
        if ticker not in self.prices:
            raise KeyError(f"Unknown ticker: {ticker}")
        return self.prices[ticker]

    def tick(self, steps: int = 1) -> None:
        """Advance the market by `steps` random-walk price updates."""
        for _ in range(steps):
            for ticker, price in self.prices.items():
                change = self._rng.uniform(-VOLATILITY, VOLATILITY)
                self.prices[ticker] = max(MIN_PRICE, round(price * (1 + change), 2))
            self.ticks += 1

    def to_dict(self) -> dict:
        return {
            "prices": self.prices,
            "ticks": self.ticks,
            "rng_state": _state_to_json(self._rng.getstate()),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Market":
        market = cls(prices=dict(data["prices"]), ticks=data.get("ticks", 0))
        market._rng = random.Random()
        if data.get("rng_state") is not None:
            market._rng.setstate(_state_from_json(data["rng_state"]))
        return market


def _state_to_json(state):
    """Convert random.getstate()'s tuple-of-tuples into JSON-friendly lists."""
    version, internal_state, gauss_next = state
    return [version, list(internal_state), gauss_next]


def _state_from_json(state):
    version, internal_state, gauss_next = state
    return (version, tuple(internal_state), gauss_next)
