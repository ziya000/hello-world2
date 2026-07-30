from stock_trading.cli import handle_command
from stock_trading.market import Market
from stock_trading.models import Stock
from stock_trading.portfolio import Portfolio


def make_market():
    return Market(stocks=[Stock("AAPL", "Apple Inc.", 100.0)], seed=7)


def test_buy_command_updates_portfolio(capsys):
    market = make_market()
    portfolio = Portfolio(cash=1000.0)

    handle_command("buy AAPL 2", market, portfolio)

    assert portfolio.holdings["AAPL"] == 2
    assert "Bought 2 AAPL" in capsys.readouterr().out


def test_sell_command_updates_portfolio(capsys):
    market = make_market()
    portfolio = Portfolio(cash=1000.0)
    handle_command("buy AAPL 2", market, portfolio)

    handle_command("sell AAPL 1", market, portfolio)

    assert portfolio.holdings["AAPL"] == 1
    assert "Sold 1 AAPL" in capsys.readouterr().out


def test_unknown_command_does_not_raise(capsys):
    market = make_market()
    portfolio = Portfolio(cash=1000.0)

    keep_going = handle_command("frobnicate", market, portfolio)

    assert keep_going is True
    assert "Unknown command" in capsys.readouterr().out


def test_quit_command_ends_session():
    market = make_market()
    portfolio = Portfolio(cash=1000.0)
    assert handle_command("quit", market, portfolio) is False


def test_buy_error_is_reported_not_raised(capsys):
    market = make_market()
    portfolio = Portfolio(cash=1.0)

    keep_going = handle_command("buy AAPL 5", market, portfolio)

    assert keep_going is True
    assert "Error" in capsys.readouterr().out
