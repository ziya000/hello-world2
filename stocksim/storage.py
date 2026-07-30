"""Persistence for combined market + portfolio simulator state."""

from __future__ import annotations

import json
from pathlib import Path

from stocksim.market import Market
from stocksim.portfolio import Portfolio

DEFAULT_STATE_PATH = Path.home() / ".stocksim" / "state.json"


def save_state(path: Path, market: Market, portfolio: Portfolio) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"market": market.to_dict(), "portfolio": portfolio.to_dict()}
    path.write_text(json.dumps(data, indent=2))


def load_state(path: Path) -> tuple[Market, Portfolio]:
    data = json.loads(path.read_text())
    market = Market.from_dict(data["market"])
    portfolio = Portfolio.from_dict(data["portfolio"])
    return market, portfolio


def load_or_create_state(
    path: Path, seed: int | None = None
) -> tuple[Market, Portfolio]:
    if path.exists():
        return load_state(path)
    return Market.new(seed=seed), Portfolio()
