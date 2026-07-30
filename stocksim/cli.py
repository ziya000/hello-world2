"""Command-line interface for the stocksim paper-trading simulator."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from stocksim.market import Market
from stocksim.portfolio import Portfolio
from stocksim.storage import DEFAULT_STATE_PATH, load_or_create_state, save_state


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stocksim", description="A simple paper-trading stock market simulator."
    )
    parser.add_argument(
        "--state-file",
        type=Path,
        default=DEFAULT_STATE_PATH,
        help=f"Path to the simulator's state file (default: {DEFAULT_STATE_PATH})",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("quotes", help="List current prices for all tickers")

    quote = sub.add_parser("quote", help="Show the current price of a ticker")
    quote.add_argument("ticker")

    buy = sub.add_parser("buy", help="Buy shares of a ticker")
    buy.add_argument("ticker")
    buy.add_argument("quantity", type=int)

    sell = sub.add_parser("sell", help="Sell shares of a ticker")
    sell.add_argument("ticker")
    sell.add_argument("quantity", type=int)

    sub.add_parser("portfolio", help="Show cash, holdings, and total value")
    sub.add_parser("history", help="Show past transactions")

    advance = sub.add_parser("advance", help="Advance the simulated market by N ticks")
    advance.add_argument("steps", type=int, nargs="?", default=1)

    reset = sub.add_parser("reset", help="Reset the simulator to a fresh portfolio/market")
    reset.add_argument("--seed", type=int, default=None, help="Random seed for market prices")

    return parser


def cmd_quotes(market: Market, portfolio: Portfolio, args) -> str:
    lines = [f"{t:<6} ${market.quote(t):>10,.2f}" for t in market.tickers()]
    return "\n".join(lines)


def cmd_quote(market: Market, portfolio: Portfolio, args) -> str:
    return f"{args.ticker.upper()}: ${market.quote(args.ticker):,.2f}"


def cmd_buy(market: Market, portfolio: Portfolio, args) -> str:
    txn = portfolio.buy(market, args.ticker, args.quantity)
    return (
        f"Bought {txn.quantity} {txn.ticker} @ ${txn.price:,.2f} "
        f"(total ${txn.quantity * txn.price:,.2f}). Cash remaining: ${portfolio.cash:,.2f}"
    )


def cmd_sell(market: Market, portfolio: Portfolio, args) -> str:
    txn = portfolio.sell(market, args.ticker, args.quantity)
    return (
        f"Sold {txn.quantity} {txn.ticker} @ ${txn.price:,.2f} "
        f"(total ${txn.quantity * txn.price:,.2f}). Cash remaining: ${portfolio.cash:,.2f}"
    )


def cmd_portfolio(market: Market, portfolio: Portfolio, args) -> str:
    lines = [f"Cash:            ${portfolio.cash:,.2f}"]
    if portfolio.holdings:
        lines.append("Holdings:")
        for ticker in sorted(portfolio.holdings):
            qty = portfolio.holdings[ticker]
            price = market.quote(ticker)
            lines.append(f"  {ticker:<6} {qty:>6} sh  @ ${price:>10,.2f}  = ${qty * price:,.2f}")
    else:
        lines.append("Holdings:        (none)")
    lines.append(f"Holdings value:  ${portfolio.holdings_value(market):,.2f}")
    lines.append(f"Total value:     ${portfolio.total_value(market):,.2f}")
    lines.append(f"Profit / Loss:   ${portfolio.profit_loss(market):,.2f}")
    return "\n".join(lines)


def cmd_history(market: Market, portfolio: Portfolio, args) -> str:
    if not portfolio.history:
        return "No transactions yet."
    lines = []
    for txn in portfolio.history:
        lines.append(
            f"[tick {txn.tick}] {txn.kind.upper():<4} {txn.quantity} {txn.ticker} @ ${txn.price:,.2f}"
        )
    return "\n".join(lines)


def cmd_advance(market: Market, portfolio: Portfolio, args) -> str:
    market.tick(args.steps)
    return f"Market advanced to tick {market.ticks}."


def cmd_reset(market: Market, portfolio: Portfolio, args) -> str:
    return "__RESET__"


_HANDLERS = {
    "quotes": cmd_quotes,
    "quote": cmd_quote,
    "buy": cmd_buy,
    "sell": cmd_sell,
    "portfolio": cmd_portfolio,
    "history": cmd_history,
    "advance": cmd_advance,
    "reset": cmd_reset,
}

# Commands that don't need the state to already exist / don't mutate market prices.
_READ_ONLY = {"quotes", "quote", "portfolio", "history"}


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "reset":
        market, portfolio = Market.new(seed=args.seed), Portfolio()
        save_state(args.state_file, market, portfolio)
        print("Simulator reset: fresh portfolio and market.")
        return 0

    market, portfolio = load_or_create_state(args.state_file)

    try:
        output = _HANDLERS[args.command](market, portfolio, args)
    except (ValueError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.command not in _READ_ONLY:
        save_state(args.state_file, market, portfolio)

    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
