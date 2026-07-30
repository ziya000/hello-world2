import tempfile
import unittest
from pathlib import Path

from stocksim.market import Market
from stocksim.portfolio import Portfolio
from stocksim.storage import load_or_create_state, load_state, save_state


class TestStorage(unittest.TestCase):
    def test_save_and_load_round_trip(self):
        market = Market.new(seed=5)
        market.tick(2)
        portfolio = Portfolio()
        portfolio.buy(market, "AAPL", 1)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "nested" / "state.json"
            save_state(path, market, portfolio)
            self.assertTrue(path.exists())

            loaded_market, loaded_portfolio = load_state(path)
            self.assertEqual(loaded_market.prices, market.prices)
            self.assertEqual(loaded_market.ticks, market.ticks)
            self.assertEqual(loaded_portfolio.cash, portfolio.cash)
            self.assertEqual(loaded_portfolio.holdings, portfolio.holdings)

    def test_load_or_create_creates_fresh_state_when_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            market, portfolio = load_or_create_state(path, seed=1)
            self.assertFalse(path.exists())
            self.assertEqual(portfolio.cash, portfolio.starting_cash)
            self.assertGreater(len(market.tickers()), 0)

    def test_load_or_create_loads_existing_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            market = Market.new(seed=1)
            portfolio = Portfolio()
            portfolio.buy(market, "AAPL", 1)
            save_state(path, market, portfolio)

            loaded_market, loaded_portfolio = load_or_create_state(path)
            self.assertEqual(loaded_portfolio.holdings, {"AAPL": 1})


if __name__ == "__main__":
    unittest.main()
