class StockTradingError(Exception):
    """Base class for trading errors."""


class UnknownSymbolError(StockTradingError):
    def __init__(self, symbol: str):
        super().__init__(f"Unknown ticker symbol: {symbol!r}")
        self.symbol = symbol


class InsufficientFundsError(StockTradingError):
    def __init__(self, required: float, available: float):
        super().__init__(
            f"Insufficient funds: need ${required:,.2f}, have ${available:,.2f}"
        )
        self.required = required
        self.available = available


class InsufficientSharesError(StockTradingError):
    def __init__(self, symbol: str, requested: int, owned: int):
        super().__init__(
            f"Cannot sell {requested} shares of {symbol}: only {owned} owned"
        )
        self.symbol = symbol
        self.requested = requested
        self.owned = owned


class InvalidQuantityError(StockTradingError):
    def __init__(self, quantity: int):
        super().__init__(f"Quantity must be a positive integer, got {quantity}")
        self.quantity = quantity
