from dataclasses import dataclass, field


@dataclass
class Stock:
    symbol: str
    name: str
    price: float

    def to_dict(self) -> dict:
        return {"symbol": self.symbol, "name": self.name, "price": self.price}

    @classmethod
    def from_dict(cls, data: dict) -> "Stock":
        return cls(symbol=data["symbol"], name=data["name"], price=data["price"])


@dataclass
class Transaction:
    timestamp: str
    action: str  # "BUY" or "SELL"
    symbol: str
    quantity: int
    price: float
    total: float = field(init=False)

    def __post_init__(self):
        self.total = round(self.quantity * self.price, 2)

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "action": self.action,
            "symbol": self.symbol,
            "quantity": self.quantity,
            "price": self.price,
            "total": self.total,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Transaction":
        txn = cls(
            timestamp=data["timestamp"],
            action=data["action"],
            symbol=data["symbol"],
            quantity=data["quantity"],
            price=data["price"],
        )
        return txn
