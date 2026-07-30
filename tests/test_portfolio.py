import unittest

from stocksim.market import Market
from stocksim.portfolio import Portfolio


class TestPortfolio(unittest.TestCase):
    def setUp(self):
        self.market = Market.new(seed=1, prices={"AAPL": 100.0, "TSLA": 200.0})
        self.portfolio = Portfolio(cash=1000.0, starting_cash=1000.0)

    def test_buy_deducts_cash_and_adds_holdings(self):
        self.portfolio.buy(self.market, "AAPL", 3)
        self.assertEqual(self.portfolio.cash, 700.0)
        self.assertEqual(self.portfolio.holdings["AAPL"], 3)

    def test_buy_insufficient_funds_raises(self):
        with self.assertRaises(ValueError):
            self.portfolio.buy(self.market, "TSLA", 100)

    def test_buy_nonpositive_quantity_raises(self):
        with self.assertRaises(ValueError):
            self.portfolio.buy(self.market, "AAPL", 0)
        with self.assertRaises(ValueError):
            self.portfolio.buy(self.market, "AAPL", -1)

    def test_sell_more_than_owned_raises(self):
        self.portfolio.buy(self.market, "AAPL", 1)
        with self.assertRaises(ValueError):
            self.portfolio.sell(self.market, "AAPL", 2)

    def test_sell_adds_cash_and_removes_holding_when_empty(self):
        self.portfolio.buy(self.market, "AAPL", 2)
        self.portfolio.sell(self.market, "AAPL", 2)
        self.assertEqual(self.portfolio.cash, 1000.0)
        self.assertNotIn("AAPL", self.portfolio.holdings)

    def test_partial_sell_keeps_remaining_holding(self):
        self.portfolio.buy(self.market, "AAPL", 5)
        self.portfolio.sell(self.market, "AAPL", 2)
        self.assertEqual(self.portfolio.holdings["AAPL"], 3)

    def test_total_value_and_profit_loss(self):
        self.portfolio.buy(self.market, "AAPL", 2)  # cash -> 800, holdings 200
        self.assertEqual(self.portfolio.total_value(self.market), 1000.0)
        self.assertEqual(self.portfolio.profit_loss(self.market), 0.0)

        self.market.prices["AAPL"] = 150.0
        self.assertEqual(self.portfolio.total_value(self.market), 1100.0)
        self.assertEqual(self.portfolio.profit_loss(self.market), 100.0)

    def test_history_records_transactions(self):
        self.portfolio.buy(self.market, "AAPL", 1)
        self.portfolio.sell(self.market, "AAPL", 1)
        self.assertEqual(len(self.portfolio.history), 2)
        self.assertEqual(self.portfolio.history[0].kind, "buy")
        self.assertEqual(self.portfolio.history[1].kind, "sell")

    def test_round_trip_serialization(self):
        self.portfolio.buy(self.market, "AAPL", 2)
        restored = Portfolio.from_dict(self.portfolio.to_dict())
        self.assertEqual(restored.cash, self.portfolio.cash)
        self.assertEqual(restored.holdings, self.portfolio.holdings)
        self.assertEqual(len(restored.history), len(self.portfolio.history))


if __name__ == "__main__":
    unittest.main()
