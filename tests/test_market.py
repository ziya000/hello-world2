import pytest

from stock_trading.exceptions import UnknownSymbolError
from stock_trading.market import Market
from stock_trading.models import Stock


def test_get_price_returns_known_stock_price():
    market = Market(stocks=[Stock("AAPL", "Apple Inc.", 100.0)])
    assert market.get_price("AAPL") == 100.0


def test_get_price_is_case_insensitive():
    market = Market(stocks=[Stock("AAPL", "Apple Inc.", 100.0)])
    assert market.get_price("aapl") == 100.0


def test_unknown_symbol_raises():
    market = Market(stocks=[Stock("AAPL", "Apple Inc.", 100.0)])
    with pytest.raises(UnknownSymbolError):
        market.get_price("ZZZZ")


def test_tick_changes_prices_deterministically_with_seed():
    market_a = Market(stocks=[Stock("AAPL", "Apple Inc.", 100.0)], seed=42)
    market_b = Market(stocks=[Stock("AAPL", "Apple Inc.", 100.0)], seed=42)
    market_a.tick()
    market_b.tick()
    assert market_a.get_price("AAPL") == market_b.get_price("AAPL")


def test_tick_never_drops_price_to_zero_or_below():
    market = Market(stocks=[Stock("AAPL", "Apple Inc.", 0.02)], volatility=5.0, seed=1)
    for _ in range(50):
        market.tick()
    assert market.get_price("AAPL") > 0


def test_roundtrip_to_dict_from_dict():
    market = Market(stocks=[Stock("AAPL", "Apple Inc.", 123.45)], volatility=0.03)
    restored = Market.from_dict(market.to_dict())
    assert restored.get_price("AAPL") == 123.45
    assert restored.volatility == 0.03
