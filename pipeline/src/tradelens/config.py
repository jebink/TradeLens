"""Configuration management for TradeLens pipeline."""

import os
from dataclasses import dataclass


@dataclass
class ClickHouseConfig:
    """ClickHouse connection configuration."""

    host: str = "localhost"
    port: int = 8123
    username: str = "default"
    password: str = ""
    database: str = "default"

    @classmethod
    def from_env(cls) -> "ClickHouseConfig":
        """Create config from environment variables."""
        return cls(
            host=os.getenv("CLICKHOUSE_HOST", "localhost"),
            port=int(os.getenv("CLICKHOUSE_PORT", "8123")),
            username=os.getenv("CLICKHOUSE_USER", "default"),
            password=os.getenv("CLICKHOUSE_PASSWORD", ""),
            database=os.getenv("CLICKHOUSE_DB", "default"),
        )


# Market suffix mappings for Yahoo Finance
MARKET_SUFFIXES = {
    "US": "",
    "NSE": ".NS",
    "BSE": ".BO",
    "LSE": ".L",
    "TSE": ".T",
    "HKEX": ".HK",
    "ASX": ".AX",
    "TSX": ".TO",
    "XETRA": ".DE",
    "EURONEXT": ".PA",
    "SGX": ".SI",
    "KRX": ".KS",
}


def get_yahoo_symbol(symbol: str, market: str) -> str:
    """Convert symbol and market to Yahoo Finance compatible ticker."""
    market = market.upper()
    symbol = symbol.upper()

    if market not in MARKET_SUFFIXES:
        available = ", ".join(MARKET_SUFFIXES.keys())
        raise ValueError(f"Unknown market: {market}. Available markets: {available}")

    suffix = MARKET_SUFFIXES[market]
    return f"{symbol}{suffix}"
