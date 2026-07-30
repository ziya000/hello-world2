import pytest

from stock_trading.exceptions import (
    InsufficientFundsError,
    InsufficientSharesError,
    InvalidQuantityError,
)
from stock_trading.market import Market
from stock_trading.models import Stock
from stock_trading.portfolio import Portfolio


@pytest.fixture
def market():
    return Market(stocks=[Stock("AAPL", "Apple Inc.", 100.0)])


def test_buy_deducts_cash_and_adds_holding(market):
    portfolio = Portfolio(cash=1000.0)
    txn = portfolio.buy(market, "AAPL", 3)

    assert txn.total == 300.0
    assert portfolio.cash == 700.0
    assert portfolio.holdings["AAPL"] == 3
    assert portfolio.transactions == [txn]


def test_buy_more_than_can_afford_raises(market):
    portfolio = Portfolio(cash=50.0)
    with pytest.raises(InsufficientFundsError):
        portfolio.buy(market, "AAPL", 1)


def test_buy_zero_or_negative_quantity_raises(market):
    portfolio = Portfolio(cash=1000.0)
    with pytest.raises(InvalidQuantityError):
        portfolio.buy(market, "AAPL", 0)
    with pytest.raises(InvalidQuantityError):
        portfolio.buy(market, "AAPL", -5)


def test_sell_adds_cash_and_reduces_holding(market):
    portfolio = Portfolio(cash=1000.0)
    portfolio.buy(market, "AAPL", 5)
    txn = portfolio.sell(market, "AAPL", 2)

    assert txn.total == 200.0
    assert portfolio.cash == 700.0
    assert portfolio.holdings["AAPL"] == 3


def test_sell_all_shares_removes_holding_entry(market):
    portfolio = Portfolio(cash=1000.0)
    portfolio.buy(market, "AAPL", 2)
    portfolio.sell(market, "AAPL", 2)
    assert "AAPL" not in portfolio.holdings


def test_sell_more_than_owned_raises(market):
    portfolio = Portfolio(cash=1000.0)
    portfolio.buy(market, "AAPL", 1)
    with pytest.raises(InsufficientSharesError):
        portfolio.sell(market, "AAPL", 2)


def test_net_worth_combines_cash_and_holdings(market):
    portfolio = Portfolio(cash=1000.0)
    portfolio.buy(market, "AAPL", 4)  # cash -> 600, holdings worth 400
    assert portfolio.net_worth(market) == 1000.0


def test_roundtrip_to_dict_from_dict(market):
    portfolio = Portfolio(cash=1000.0)
    portfolio.buy(market, "AAPL", 2)
    restored = Portfolio.from_dict(portfolio.to_dict())

    assert restored.cash == portfolio.cash
    assert restored.holdings == portfolio.holdings
    assert len(restored.transactions) == 1
    assert restored.transactions[0].symbol == "AAPL"
