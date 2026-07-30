"""Paper-trading portfolio: cash, holdings, and transaction history."""

from __future__ import annotations

from dataclasses import dataclass, field

from stocksim.market import Market

DEFAULT_STARTING_CASH = 10_000.00


@dataclass
class Transaction:
    kind: str  # "buy" or "sell"
    ticker: str
    quantity: int
    price: float
    tick: int

    def to_dict(self) -> dict:
        return {
            "kind": self.kind,
            "ticker": self.ticker,
            "quantity": self.quantity,
            "price": self.price,
            "tick": self.tick,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Transaction":
        return cls(**data)


@dataclass
class Portfolio:
    cash: float = DEFAULT_STARTING_CASH
    starting_cash: float = DEFAULT_STARTING_CASH
    holdings: dict[str, int] = field(default_factory=dict)
    history: list[Transaction] = field(default_factory=list)

    def buy(self, market: Market, ticker: str, quantity: int) -> Transaction:
        ticker = ticker.upper()
        if quantity <= 0:
            raise ValueError("Quantity must be a positive integer")
        price = market.quote(ticker)
        cost = round(price * quantity, 2)
        if cost > self.cash:
            raise ValueError(
                f"Insufficient funds: need ${cost:,.2f}, have ${self.cash:,.2f}"
            )
        self.cash = round(self.cash - cost, 2)
        self.holdings[ticker] = self.holdings.get(ticker, 0) + quantity
        txn = Transaction("buy", ticker, quantity, price, market.ticks)
        self.history.append(txn)
        return txn

    def sell(self, market: Market, ticker: str, quantity: int) -> Transaction:
        ticker = ticker.upper()
        if quantity <= 0:
            raise ValueError("Quantity must be a positive integer")
        owned = self.holdings.get(ticker, 0)
        if quantity > owned:
            raise ValueError(f"Cannot sell {quantity} shares of {ticker}, only own {owned}")
        price = market.quote(ticker)
        proceeds = round(price * quantity, 2)
        self.cash = round(self.cash + proceeds, 2)
        remaining = owned - quantity
        if remaining == 0:
            del self.holdings[ticker]
        else:
            self.holdings[ticker] = remaining
        txn = Transaction("sell", ticker, quantity, price, market.ticks)
        self.history.append(txn)
        return txn

    def holdings_value(self, market: Market) -> float:
        return round(
            sum(market.quote(ticker) * qty for ticker, qty in self.holdings.items()), 2
        )

    def total_value(self, market: Market) -> float:
        return round(self.cash + self.holdings_value(market), 2)

    def profit_loss(self, market: Market) -> float:
        return round(self.total_value(market) - self.starting_cash, 2)

    def to_dict(self) -> dict:
        return {
            "cash": self.cash,
            "starting_cash": self.starting_cash,
            "holdings": self.holdings,
            "history": [t.to_dict() for t in self.history],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Portfolio":
        return cls(
            cash=data["cash"],
            starting_cash=data.get("starting_cash", DEFAULT_STARTING_CASH),
            holdings=dict(data.get("holdings", {})),
            history=[Transaction.from_dict(t) for t in data.get("history", [])],
        )
