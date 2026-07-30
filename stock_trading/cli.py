import argparse
import json
import sys
from pathlib import Path

from .exceptions import StockTradingError
from .market import Market
from .portfolio import Portfolio

DEFAULT_SAVE_FILE = "portfolio.json"

HELP_TEXT = """\
Commands:
  quote <SYMBOL>            Show the current price of a stock
  list                      List all available symbols and prices
  buy <SYMBOL> <QTY>        Buy QTY shares of SYMBOL
  sell <SYMBOL> <QTY>       Sell QTY shares of SYMBOL
  portfolio                 Show cash, holdings, and net worth
  history                   Show transaction history
  save                      Save the current session to disk
  help                      Show this help message
  quit                      Save and exit
"""


def load_state(path: Path) -> tuple[Market, Portfolio]:
    if path.exists():
        data = json.loads(path.read_text())
        market = Market.from_dict(data.get("market", {}))
        portfolio = Portfolio.from_dict(data.get("portfolio", {}))
    else:
        market = Market()
        portfolio = Portfolio()
    return market, portfolio


def save_state(path: Path, market: Market, portfolio: Portfolio) -> None:
    data = {"market": market.to_dict(), "portfolio": portfolio.to_dict()}
    path.write_text(json.dumps(data, indent=2))


def print_portfolio(market: Market, portfolio: Portfolio) -> None:
    print(f"Cash:       ${portfolio.cash:,.2f}")
    if portfolio.holdings:
        print("Holdings:")
        for symbol, qty in sorted(portfolio.holdings.items()):
            price = market.get_price(symbol)
            print(f"  {symbol:<6} {qty:>6} shares  @ ${price:>10,.2f}  = ${price * qty:>12,.2f}")
    else:
        print("Holdings:   (none)")
    print(f"Net worth:  ${portfolio.net_worth(market):,.2f}")


def print_history(portfolio: Portfolio) -> None:
    if not portfolio.transactions:
        print("No transactions yet.")
        return
    for txn in portfolio.transactions:
        print(
            f"{txn.timestamp}  {txn.action:<4} {txn.quantity:>6} {txn.symbol:<6} "
            f"@ ${txn.price:>10,.2f}  = ${txn.total:>12,.2f}"
        )


def print_list(market: Market) -> None:
    for symbol in market.symbols():
        stock = market.get_stock(symbol)
        print(f"  {stock.symbol:<6} {stock.name:<24} ${stock.price:>10,.2f}")


def handle_command(line: str, market: Market, portfolio: Portfolio) -> bool:
    """Process one command. Returns False if the session should end."""
    parts = line.strip().split()
    if not parts:
        return True
    cmd, *args = parts
    cmd = cmd.lower()

    try:
        if cmd in ("quit", "exit"):
            return False
        elif cmd == "help":
            print(HELP_TEXT)
        elif cmd == "list":
            print_list(market)
        elif cmd == "quote":
            stock = market.get_stock(args[0])
            print(f"{stock.symbol}: ${stock.price:,.2f}")
        elif cmd == "buy":
            symbol, qty = args[0], int(args[1])
            txn = portfolio.buy(market, symbol, qty)
            print(f"Bought {txn.quantity} {txn.symbol} @ ${txn.price:,.2f} = ${txn.total:,.2f}")
        elif cmd == "sell":
            symbol, qty = args[0], int(args[1])
            txn = portfolio.sell(market, symbol, qty)
            print(f"Sold {txn.quantity} {txn.symbol} @ ${txn.price:,.2f} = ${txn.total:,.2f}")
        elif cmd == "portfolio":
            print_portfolio(market, portfolio)
        elif cmd == "history":
            print_history(portfolio)
        elif cmd == "save":
            print("Saved.")
            return True
        else:
            print(f"Unknown command: {cmd!r}. Type 'help' for a list of commands.")
    except IndexError:
        print(f"Missing arguments for {cmd!r}. Type 'help' for usage.")
    except ValueError:
        print("Quantity must be a whole number.")
    except StockTradingError as exc:
        print(f"Error: {exc}")

    market.tick()
    return True


def run_repl(save_path: Path) -> None:
    market, portfolio = load_state(save_path)
    print("Welcome to the stock trading simulator! Type 'help' for commands.")
    print_portfolio(market, portfolio)

    try:
        while True:
            try:
                line = input("\n> ")
            except EOFError:
                break
            keep_going = handle_command(line, market, portfolio)
            if line.strip().lower() == "save":
                save_state(save_path, market, portfolio)
            if not keep_going:
                break
    except KeyboardInterrupt:
        print()
    finally:
        save_state(save_path, market, portfolio)
        print(f"Session saved to {save_path}. Goodbye!")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="A simple paper-trading stock simulator.")
    parser.add_argument(
        "--save-file",
        default=DEFAULT_SAVE_FILE,
        help=f"Path to the portfolio save file (default: {DEFAULT_SAVE_FILE})",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Start a fresh portfolio, ignoring any existing save file",
    )
    args = parser.parse_args(argv)

    save_path = Path(args.save_file)
    if args.reset and save_path.exists():
        save_path.unlink()

    run_repl(save_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
