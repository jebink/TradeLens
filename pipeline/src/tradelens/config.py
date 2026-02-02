"""Configuration management for TradeLens pipeline."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Load .env file from project root or pipeline directory
_project_root = Path(__file__).parent.parent.parent.parent.parent  # TradeLens root
_pipeline_root = Path(__file__).parent.parent.parent  # pipeline root

# Try to load .env from multiple locations
for env_path in [_project_root / ".env", _pipeline_root / ".env", Path.cwd() / ".env"]:
    if env_path.exists():
        load_dotenv(env_path)
        break
else:
    load_dotenv()  # Try default locations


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


@dataclass
class GrowwConfig:
    """Groww Trade API configuration."""

    api_token: str = ""

    @classmethod
    def from_env(cls) -> "GrowwConfig":
        """Create config from environment variables."""
        return cls(
            api_token=os.getenv("GROWW_API_TOKEN", ""),
        )

    def is_configured(self) -> bool:
        """Check if API token is configured."""
        return bool(self.api_token and self.api_token != "your_groww_api_token")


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
