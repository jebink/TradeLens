# TradeLens Data Pipeline

Python package for fetching stock data from Yahoo Finance, calculating technical indicators, and storing in ClickHouse.

## Installation

```bash
# Install in editable mode for development
pip install -e .

# Or install with dev dependencies
pip install -e ".[dev]"
```

## Usage

### Create ClickHouse Table

```bash
tradelens create-table
```

### Fetch Stock Data

```bash
# Fetch with various durations
tradelens fetch --symbol AAPL --market US --duration 1week
tradelens fetch -s RELIANCE -m NSE -d 1month
tradelens fetch -s TCS -m BSE -d 7days

# Multiple symbols
tradelens fetch -s AAPL,GOOGL,MSFT -m US -d 1week
```

### Available Markets

| Code | Exchange | Suffix |
|------|----------|--------|
| US | NYSE/NASDAQ | (none) |
| NSE | National Stock Exchange, India | .NS |
| BSE | Bombay Stock Exchange, India | .BO |
| LSE | London Stock Exchange | .L |
| TSE | Tokyo Stock Exchange | .T |
| HKEX | Hong Kong Exchange | .HK |

## Environment Variables

```bash
CLICKHOUSE_HOST=localhost
CLICKHOUSE_PORT=8123
CLICKHOUSE_USER=default
CLICKHOUSE_PASSWORD=
CLICKHOUSE_DB=default
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black src/
ruff check src/
```
