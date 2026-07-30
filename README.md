# hello-world2

A simple command-line stock trading simulator (paper trading), written in Python
with no external dependencies for running the program itself.

## Features

- Simulated market of well-known tickers with prices that fluctuate on a random
  walk each time you act
- Buy and sell shares against a starting cash balance
- Portfolio view showing cash, holdings, and total net worth
- Full transaction history
- Session state (cash, holdings, prices, history) is saved to `portfolio.json`
  and restored automatically next time you run it

## Usage

```bash
python3 main.py
```

Then use commands at the prompt:

```
> list
> quote AAPL
> buy AAPL 10
> sell AAPL 5
> portfolio
> history
> help
> quit
```

Start over with a clean portfolio:

```bash
python3 main.py --reset
```

Use a different save file:

```bash
python3 main.py --save-file my_portfolio.json
```

## Running tests

```bash
pip install -r requirements.txt
pytest
```
