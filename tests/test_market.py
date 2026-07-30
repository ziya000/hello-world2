import unittest

from stocksim.market import Market


class TestMarket(unittest.TestCase):
    def test_new_has_default_tickers(self):
        market = Market.new(seed=1)
        self.assertIn("AAPL", market.tickers())
        self.assertGreater(market.quote("AAPL"), 0)

    def test_quote_is_case_insensitive(self):
        market = Market.new(seed=1)
        self.assertEqual(market.quote("aapl"), market.quote("AAPL"))

    def test_unknown_ticker_raises(self):
        market = Market.new(seed=1)
        with self.assertRaises(KeyError):
            market.quote("NOPE")

    def test_tick_changes_prices_and_counter(self):
        market = Market.new(seed=1)
        before = dict(market.prices)
        market.tick(5)
        self.assertEqual(market.ticks, 5)
        self.assertNotEqual(before, market.prices)

    def test_prices_stay_positive_after_many_ticks(self):
        market = Market.new(seed=42)
        market.tick(1000)
        for price in market.prices.values():
            self.assertGreater(price, 0)

    def test_seeded_market_is_deterministic(self):
        m1 = Market.new(seed=7)
        m2 = Market.new(seed=7)
        m1.tick(10)
        m2.tick(10)
        self.assertEqual(m1.prices, m2.prices)

    def test_round_trip_serialization_preserves_rng(self):
        market = Market.new(seed=99)
        market.tick(3)
        restored = Market.from_dict(market.to_dict())
        self.assertEqual(market.prices, restored.prices)
        self.assertEqual(market.ticks, restored.ticks)

        # Continuing from the restored state should match continuing the original.
        market.tick(5)
        restored.tick(5)
        self.assertEqual(market.prices, restored.prices)


if __name__ == "__main__":
    unittest.main()
