from datetime import datetime, timezone

from .exceptions import (
    InsufficientFundsError,
    InsufficientSharesError,
    InvalidQuantityError,
)
from .market import Market
from .models import Transaction


class Portfolio:
    """Tracks cash, share holdings, and transaction history for one trader."""

    def __init__(self, cash: float = 10_000.0, holdings=None, transactions=None):
        self.cash = cash
        self.holdings: dict[str, int] = holdings or {}
        self.transactions: list[Transaction] = transactions or []

    def buy(self, market: Market, symbol: str, quantity: int) -> Transaction:
        if quantity <= 0:
            raise InvalidQuantityError(quantity)
        stock = market.get_stock(symbol)
        cost = round(stock.price * quantity, 2)
        if cost > self.cash:
            raise InsufficientFundsError(cost, self.cash)

        self.cash = round(self.cash - cost, 2)
        self.holdings[stock.symbol] = self.holdings.get(stock.symbol, 0) + quantity
        txn = Transaction(
            timestamp=_now(),
            action="BUY",
            symbol=stock.symbol,
            quantity=quantity,
            price=stock.price,
        )
        self.transactions.append(txn)
        return txn

    def sell(self, market: Market, symbol: str, quantity: int) -> Transaction:
        if quantity <= 0:
            raise InvalidQuantityError(quantity)
        stock = market.get_stock(symbol)
        owned = self.holdings.get(stock.symbol, 0)
        if quantity > owned:
            raise InsufficientSharesError(stock.symbol, quantity, owned)

        proceeds = round(stock.price * quantity, 2)
        self.cash = round(self.cash + proceeds, 2)
        remaining = owned - quantity
        if remaining:
            self.holdings[stock.symbol] = remaining
        else:
            self.holdings.pop(stock.symbol, None)
        txn = Transaction(
            timestamp=_now(),
            action="SELL",
            symbol=stock.symbol,
            quantity=quantity,
            price=stock.price,
        )
        self.transactions.append(txn)
        return txn

    def holdings_value(self, market: Market) -> float:
        total = 0.0
        for symbol, quantity in self.holdings.items():
            try:
                total += market.get_price(symbol) * quantity
            except Exception:
                continue
        return round(total, 2)

    def net_worth(self, market: Market) -> float:
        return round(self.cash + self.holdings_value(market), 2)

    def to_dict(self) -> dict:
        return {
            "cash": self.cash,
            "holdings": self.holdings,
            "transactions": [t.to_dict() for t in self.transactions],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Portfolio":
        transactions = [Transaction.from_dict(t) for t in data.get("transactions", [])]
        return cls(
            cash=data.get("cash", 10_000.0),
            holdings=data.get("holdings", {}),
            transactions=transactions,
        )


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
