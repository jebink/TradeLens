"""Yahoo Finance data fetcher."""

import re
import pandas as pd
import yfinance as yf


def parse_duration(duration_str: str) -> tuple[str, str]:
    """
    Parse duration string into Yahoo Finance compatible period and interval.

    Args:
        duration_str: Duration like '1week', '2weeks', '1month', '3months', '1year'

    Returns:
        (period, interval): Tuple with yfinance period and interval strings
    """
    duration_str = duration_str.lower().strip()

    # Pattern to match number + unit
    match = re.match(
        r"(\d+)\s*(day|days|d|week|weeks|w|month|months|mo|m|year|years|y)", duration_str
    )

    if not match:
        raise ValueError(
            f"Invalid duration format: {duration_str}. "
            "Use formats like: 7days, 1week, 2weeks, 1month, 3months, 1year"
        )

    number = int(match.group(1))
    unit = match.group(2)

    # Normalize unit
    if unit in ["day", "days", "d"]:
        unit = "day"
    elif unit in ["week", "weeks", "w"]:
        unit = "week"
    elif unit in ["month", "months", "mo", "m"]:
        unit = "month"
    elif unit in ["year", "years", "y"]:
        unit = "year"

    # Determine appropriate interval based on duration
    if unit == "day":
        if number <= 7:
            period, interval = f"{number}d", "1m"
        elif number <= 60:
            period, interval = f"{number}d", "5m"
        else:
            period, interval = f"{number}d", "1h"
    elif unit == "week":
        days = number * 7
        if days <= 7:
            period, interval = f"{days}d", "1m"
        elif days <= 60:
            period, interval = f"{days}d", "5m"
        else:
            period, interval = f"{number}wk", "1h"
    elif unit == "month":
        if number <= 2:
            period, interval = f"{number}mo", "5m"
        elif number <= 24:
            period, interval = f"{number}mo", "1h"
        else:
            period, interval = f"{number}mo", "1d"
    elif unit == "year":
        if number <= 2:
            period, interval = f"{number}y", "1h"
        else:
            period, interval = f"{number}y", "1d"
    else:
        period, interval = "7d", "1m"

    return period, interval


def fetch_stock_data(symbol: str, period: str = "7d", interval: str = "1m") -> pd.DataFrame:
    """
    Fetch stock data from Yahoo Finance.

    Args:
        symbol: Stock ticker symbol
        period: Data period (1d, 5d, 7d, 1mo, etc.)
        interval: Data interval (1m, 5m, 15m, 1h, 1d, etc.)

    Returns:
        DataFrame with OHLCV data
    """
    print(f"📊 Fetching {interval} data for {symbol} (period: {period})...")

    ticker = yf.Ticker(symbol)
    df = ticker.history(period=period, interval=interval)

    if df.empty:
        raise ValueError(f"No data found for {symbol}")

    # Reset index to get timestamp as column
    df = df.reset_index()

    # Rename columns to lowercase
    df.columns = [col.lower().replace(" ", "_") for col in df.columns]

    # Handle datetime column
    if "datetime" in df.columns:
        df = df.rename(columns={"datetime": "timestamp"})
    elif "date" in df.columns:
        df = df.rename(columns={"date": "timestamp"})

    # Add symbol column
    df["symbol"] = symbol

    # Add adjusted close if not present
    if "adj_close" not in df.columns:
        df["adj_close"] = df["close"]

    print(f"   ✓ Retrieved {len(df)} rows")
    return df
