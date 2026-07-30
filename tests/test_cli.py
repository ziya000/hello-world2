import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from stocksim.cli import main


class TestCli(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.state_file = Path(self._tmp.name) / "state.json"

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["--state-file", str(self.state_file), *args])
        return code, out.getvalue(), err.getvalue()

    def test_reset_creates_state_file(self):
        code, out, _ = self.run_cli("reset", "--seed", "1")
        self.assertEqual(code, 0)
        self.assertTrue(self.state_file.exists())
        self.assertIn("reset", out.lower())

    def test_quotes_lists_tickers(self):
        self.run_cli("reset", "--seed", "1")
        code, out, _ = self.run_cli("quotes")
        self.assertEqual(code, 0)
        self.assertIn("AAPL", out)

    def test_buy_then_portfolio_reflects_holding(self):
        self.run_cli("reset", "--seed", "1")
        code, out, _ = self.run_cli("buy", "AAPL", "2")
        self.assertEqual(code, 0)
        self.assertIn("Bought 2 AAPL", out)

        code, out, _ = self.run_cli("portfolio")
        self.assertEqual(code, 0)
        self.assertIn("AAPL", out)

    def test_buy_more_than_affordable_fails_cleanly(self):
        self.run_cli("reset", "--seed", "1")
        code, out, err = self.run_cli("buy", "AAPL", "1000000")
        self.assertEqual(code, 1)
        self.assertIn("Insufficient funds", err)

    def test_sell_without_owning_fails_cleanly(self):
        self.run_cli("reset", "--seed", "1")
        code, out, err = self.run_cli("sell", "AAPL", "1")
        self.assertEqual(code, 1)
        self.assertIn("Error", err)

    def test_advance_moves_tick_counter(self):
        self.run_cli("reset", "--seed", "1")
        code, out, _ = self.run_cli("advance", "3")
        self.assertEqual(code, 0)
        self.assertIn("tick 3", out)

    def test_history_reports_transactions(self):
        self.run_cli("reset", "--seed", "1")
        self.run_cli("buy", "AAPL", "1")
        code, out, _ = self.run_cli("history")
        self.assertEqual(code, 0)
        self.assertIn("BUY", out)

    def test_first_run_without_reset_autocreates_state(self):
        code, out, _ = self.run_cli("quotes")
        self.assertEqual(code, 0)
        self.assertIn("AAPL", out)


if __name__ == "__main__":
    unittest.main()
