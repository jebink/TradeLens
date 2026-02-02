"""Live data streaming service for Groww Trade API.

This module provides a background polling service for continuous live data
fetching and storage.
"""

import signal
import time
from datetime import datetime
from typing import Optional, Callable
import pandas as pd

from tradelens.config import GrowwConfig, ClickHouseConfig
from tradelens.fetchers.groww import GrowwLiveDataFetcher
from tradelens.db.client import get_client


class LiveDataStream:
    """
    Background service for continuous live data polling.

    This service polls the Groww API at configurable intervals and
    stores the data in ClickHouse.
    """

    def __init__(
        self,
        symbols: list[str],
        segment: str = "CASH",
        interval_seconds: int = 5,
        groww_config: Optional[GrowwConfig] = None,
        clickhouse_config: Optional[ClickHouseConfig] = None,
        on_data_callback: Optional[Callable[[pd.DataFrame], None]] = None,
    ):
        """
        Initialize the live data stream.

        Args:
            symbols: List of symbols to stream (format: "EXCHANGE_SYMBOL")
            segment: Market segment (CASH or FNO)
            interval_seconds: Polling interval in seconds (minimum 1)
            groww_config: Groww API configuration
            clickhouse_config: ClickHouse configuration
            on_data_callback: Optional callback for each data batch
        """
        self.symbols = symbols
        self.segment = segment.upper()
        self.interval = max(1, interval_seconds)
        self.on_data_callback = on_data_callback

        # Initialize clients
        self.fetcher = GrowwLiveDataFetcher(groww_config)
        self.clickhouse_config = clickhouse_config or ClickHouseConfig.from_env()
        self._db_client = None

        # Control flags
        self._running = False
        self._stop_requested = False

        # Statistics
        self.stats = {
            "start_time": None,
            "ticks_received": 0,
            "errors": 0,
            "last_tick_time": None,
        }

    @property
    def db_client(self):
        """Lazy-load ClickHouse client."""
        if self._db_client is None:
            self._db_client = get_client(self.clickhouse_config)
        return self._db_client

    def start(self, store_to_db: bool = True) -> None:
        """
        Start the live data stream.

        Args:
            store_to_db: Whether to store data in ClickHouse
        """
        if self._running:
            print("⚠️  Stream is already running")
            return

        self._running = True
        self._stop_requested = False
        self.stats["start_time"] = datetime.now()

        # Set up signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._handle_signal)
        signal.signal(signal.SIGTERM, self._handle_signal)

        print(f"🚀 Starting live data stream...")
        print(f"   Symbols: {', '.join(self.symbols)}")
        print(f"   Segment: {self.segment}")
        print(f"   Interval: {self.interval}s")
        print(f"   Store to DB: {store_to_db}")
        print("-" * 60)

        try:
            self._run_loop(store_to_db)
        finally:
            self._running = False
            self._print_stats()

    def stop(self) -> None:
        """Request the stream to stop."""
        print("\n🛑 Stop requested...")
        self._stop_requested = True

    def _handle_signal(self, signum, frame):
        """Handle SIGINT and SIGTERM."""
        self.stop()

    def _run_loop(self, store_to_db: bool) -> None:
        """Main polling loop."""
        while not self._stop_requested:
            try:
                # Fetch LTP data
                ltp_data = self.fetcher.get_ltp(self.symbols, self.segment)
                df = self.fetcher.ltp_to_dataframe(ltp_data)

                # Update statistics
                self.stats["ticks_received"] += len(df)
                self.stats["last_tick_time"] = datetime.now()

                # Print tick
                self._print_tick(df)

                # Store to database
                if store_to_db:
                    self._store_ltp(df)

                # Call callback if provided
                if self.on_data_callback:
                    self.on_data_callback(df)

            except Exception as e:
                self.stats["errors"] += 1
                print(f"❌ Error: {e}")

            # Wait for next interval
            time.sleep(self.interval)

    def _print_tick(self, df: pd.DataFrame) -> None:
        """Print tick data to console."""
        timestamp = df["timestamp"].iloc[0].strftime("%H:%M:%S")
        prices = [f"{row['symbol']}: ₹{row['ltp']:,.2f}" for _, row in df.iterrows()]
        print(f"[{timestamp}] {' | '.join(prices)}")

    def _store_ltp(self, df: pd.DataFrame) -> None:
        """Store LTP data to ClickHouse."""
        # This is a simplified storage - in production you might want batch inserts
        for _, row in df.iterrows():
            query = f"""
                INSERT INTO live_ltp (symbol, timestamp, ltp)
                VALUES ('{row['symbol']}', '{row['timestamp']}', {row['ltp']})
            """
            try:
                self.db_client.command(query)
            except Exception:
                # Table might not exist, which is fine for demo
                pass

    def _print_stats(self) -> None:
        """Print stream statistics."""
        print("\n" + "=" * 60)
        print("📊 Stream Statistics")
        print("=" * 60)

        if self.stats["start_time"]:
            duration = datetime.now() - self.stats["start_time"]
            print(f"   Duration: {duration}")

        print(f"   Ticks received: {self.stats['ticks_received']}")
        print(f"   Errors: {self.stats['errors']}")

        if self.stats["last_tick_time"]:
            print(f"   Last tick: {self.stats['last_tick_time']}")


class QuoteStream(LiveDataStream):
    """Stream for full quote data (more detailed than LTP)."""

    def __init__(
        self,
        symbols: list[str],
        exchange: str = "NSE",
        segment: str = "CASH",
        interval_seconds: int = 5,
        **kwargs,
    ):
        """
        Initialize quote stream.

        Args:
            symbols: List of trading symbols (e.g., ["NIFTY", "RELIANCE"])
            exchange: Stock exchange
            segment: Market segment
            interval_seconds: Polling interval
        """
        super().__init__(symbols, segment, interval_seconds, **kwargs)
        self.exchange = exchange.upper()

    def _run_loop(self, store_to_db: bool) -> None:
        """Main polling loop for quotes."""
        while not self._stop_requested:
            try:
                for symbol in self.symbols:
                    quote = self.fetcher.get_quote(
                        trading_symbol=symbol,
                        exchange=self.exchange,
                        segment=self.segment,
                    )
                    df = self.fetcher.quote_to_dataframe(quote, symbol)

                    self.stats["ticks_received"] += 1
                    self.stats["last_tick_time"] = datetime.now()

                    self._print_quote(df)

                    if self.on_data_callback:
                        self.on_data_callback(df)

            except Exception as e:
                self.stats["errors"] += 1
                print(f"❌ Error: {e}")

            time.sleep(self.interval)

    def _print_quote(self, df: pd.DataFrame) -> None:
        """Print quote data to console."""
        row = df.iloc[0]
        timestamp = row["timestamp"].strftime("%H:%M:%S")
        print(
            f"[{timestamp}] {row['symbol']}: "
            f"₹{row['last_price']:,.2f} "
            f"({row['day_change_perc']:+.2f}%) "
            f"| O:{row['open']:.2f} H:{row['high']:.2f} L:{row['low']:.2f} C:{row['close']:.2f} "
            f"| Vol:{row['volume']:,}"
        )


def create_ltp_stream(
    symbols: list[str],
    segment: str = "CASH",
    interval_seconds: int = 5,
) -> LiveDataStream:
    """
    Create an LTP stream.

    Args:
        symbols: List of symbols in format "EXCHANGE_SYMBOL"
        segment: Market segment
        interval_seconds: Polling interval

    Returns:
        Configured LiveDataStream
    """
    return LiveDataStream(
        symbols=symbols,
        segment=segment,
        interval_seconds=interval_seconds,
    )


def create_quote_stream(
    symbols: list[str],
    exchange: str = "NSE",
    segment: str = "CASH",
    interval_seconds: int = 5,
) -> QuoteStream:
    """
    Create a quote stream.

    Args:
        symbols: List of trading symbols
        exchange: Stock exchange
        segment: Market segment
        interval_seconds: Polling interval

    Returns:
        Configured QuoteStream
    """
    return QuoteStream(
        symbols=symbols,
        exchange=exchange,
        segment=segment,
        interval_seconds=interval_seconds,
    )
