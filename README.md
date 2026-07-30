# hello-world2

yo wut up, I am GOAT

## stocksim

A simple offline paper-trading stock market simulator, built with the Python
standard library only (no external dependencies, no network/API calls).

Prices move via a seeded random walk, so a simulator session is fully
reproducible and works without internet access.

### Usage

```bash
# Start a fresh simulator (optionally with a seed for reproducible prices)
python3 -m stocksim reset --seed 42

# See current prices
python3 -m stocksim quotes
python3 -m stocksim quote AAPL

# Trade
python3 -m stocksim buy AAPL 10
python3 -m stocksim sell AAPL 4

# Advance the simulated market by N ticks (prices move randomly)
python3 -m stocksim advance 5

# Check your portfolio and past trades
python3 -m stocksim portfolio
python3 -m stocksim history
```

State (cash, holdings, transaction history, and current market prices) is
persisted between runs to `~/.stocksim/state.json` by default. Pass
`--state-file PATH` to use a different location, e.g. to run multiple
independent simulations.

### Running tests

```bash
python3 -m unittest discover -s tests -v
```

