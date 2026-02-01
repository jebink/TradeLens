"""Command-line interface for TradeLens data pipeline."""

import argparse
import warnings
import numpy as np
import pandas as pd

from tradelens.config import ClickHouseConfig, get_yahoo_symbol
from tradelens.db.client import get_client
from tradelens.db.schema import create_table
from tradelens.fetchers.yahoo import fetch_stock_data, parse_duration
from tradelens.indicators.technical import calculate_indicators

warnings.filterwarnings("ignore")


# Column order for ClickHouse insertion
COLUMN_ORDER = [
    "symbol", "timestamp", "open", "high", "low", "close", "adj_close", "volume",
    "typical_price", "weighted_close", "price_range",
    "sma_5", "sma_10", "sma_20", "sma_50", "sma_100", "sma_200",
    "ema_5", "ema_10", "ema_12", "ema_20", "ema_26", "ema_50", "ema_100", "ema_200",
    "wma_10", "wma_20",
    "macd", "macd_signal", "macd_histogram",
    "rsi_6", "rsi_14", "rsi_21",
    "stoch_k", "stoch_d", "stoch_rsi",
    "bb_upper", "bb_middle", "bb_lower", "bb_width", "bb_percent",
    "atr_14", "atr_20", "true_range", "natr",
    "adx", "adx_pos", "adx_neg",
    "obv", "vwap", "mfi", "ad", "cmf", "force_index", "eom", "volume_sma_20", "volume_ratio",
    "momentum_10", "roc_10", "roc_20", "williams_r", "cci", "ultimate_osc", "trix",
    "psar", "supertrend", "supertrend_direction", "aroon_up", "aroon_down", "aroon_osc",
    "ichimoku_tenkan", "ichimoku_kijun", "ichimoku_senkou_a", "ichimoku_senkou_b", "ichimoku_chikou",
    "pivot_point", "pivot_r1", "pivot_r2", "pivot_r3", "pivot_s1", "pivot_s2", "pivot_s3",
    "fib_0", "fib_236", "fib_382", "fib_50", "fib_618", "fib_786", "fib_100",
    "keltner_upper", "keltner_middle", "keltner_lower",
    "donchian_upper", "donchian_middle", "donchian_lower",
    "pattern_doji", "pattern_hammer", "pattern_engulfing",
    "pattern_morning_star", "pattern_evening_star",
    "pattern_three_white_soldiers", "pattern_three_black_crows"
]


def prepare_for_insert(df: pd.DataFrame) -> pd.DataFrame:
    """Prepare DataFrame for ClickHouse insertion."""
    print("📦 Preparing data for insertion...")

    # Ensure all columns exist
    for col in COLUMN_ORDER:
        if col not in df.columns:
            df[col] = None

    # Select only needed columns in order
    df = df[COLUMN_ORDER].copy()

    # Replace NaN with None
    df = df.replace({np.nan: None, np.inf: None, -np.inf: None})

    # Convert timestamp
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    print(f"   ✓ Prepared {len(df)} rows with {len(COLUMN_ORDER)} columns")
    return df


def insert_data(client, df: pd.DataFrame) -> None:
    """Insert data into ClickHouse."""
    print("💾 Inserting data into ClickHouse...")

    columns = list(df.columns)
    columns_str = ", ".join(columns)

    rows_inserted = 0
    batch_size = 500

    for i in range(0, len(df), batch_size):
        batch_df = df.iloc[i:i + batch_size]
        values_list = []

        for _, row in batch_df.iterrows():
            values = []
            for col in columns:
                val = row[col]
                if val is None or (isinstance(val, float) and np.isnan(val)):
                    values.append("NULL")
                elif col == "timestamp":
                    ts = pd.to_datetime(val)
                    values.append(f"'{ts.strftime('%Y-%m-%d %H:%M:%S')}'")
                elif isinstance(val, str):
                    values.append(f"'{val}'")
                elif isinstance(val, (int, np.integer)):
                    values.append(str(int(val)))
                elif isinstance(val, (float, np.floating)):
                    if np.isnan(val) or np.isinf(val):
                        values.append("NULL")
                    else:
                        values.append(str(float(val)))
                else:
                    values.append(str(val))

            values_list.append(f"({', '.join(values)})")

        insert_query = f"INSERT INTO stock_data_1min ({columns_str}) VALUES {', '.join(values_list)}"
        client.command(insert_query)
        rows_inserted += len(batch_df)
        print(f"   ... inserted {rows_inserted}/{len(df)} rows")

    print(f"   ✅ Inserted {rows_inserted} rows successfully!")


def cmd_create_table(args) -> None:
    """Create ClickHouse table command."""
    config = ClickHouseConfig.from_env()
    client = get_client(config)
    print("✅ Connected to ClickHouse")
    create_table(client, drop_existing=args.drop)


def cmd_fetch(args) -> None:
    """Fetch stock data command."""
    # Parse duration
    try:
        period, interval = parse_duration(args.duration)
        print(f"📅 Duration: {args.duration} → Period: {period}, Interval: {interval}")
    except ValueError as e:
        print(f"❌ {e}")
        return

    # Parse symbols
    symbols = [s.strip() for s in args.symbol.split(",")]

    # Connect to ClickHouse
    config = ClickHouseConfig.from_env()
    client = get_client(config)
    print("✅ Connected to ClickHouse")

    # Process each symbol
    for symbol in symbols:
        try:
            yahoo_symbol = get_yahoo_symbol(symbol, args.market)

            print(f"\n{'=' * 60}")
            print(f"Processing {symbol} ({yahoo_symbol}) from {args.market}")
            print(f"Duration: {args.duration} | Period: {period} | Interval: {interval}")
            print("=" * 60)

            # Fetch data
            df = fetch_stock_data(yahoo_symbol, period=period, interval=interval)

            # Calculate indicators
            df = calculate_indicators(df)

            # Prepare and insert
            df = prepare_for_insert(df)
            insert_data(client, df)

            print(f"\n🎉 Successfully stored {len(df)} rows for {yahoo_symbol}!")

        except ValueError as e:
            print(f"❌ Error with {symbol}: {e}")
        except Exception as e:
            print(f"❌ Error fetching {symbol}: {e}")

    print("\n" + "=" * 60)
    print("✅ All done!")
    print("=" * 60)


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="TradeLens Data Pipeline - Fetch and store stock data with technical indicators",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  tradelens create-table
  tradelens fetch -s AAPL -m US -d 1week
  tradelens fetch --symbol RELIANCE --market NSE --duration 1month
  tradelens fetch -s GOOGL,MSFT,TSLA -m US -d 7days

Available Markets:
  US, NSE, BSE, LSE, TSE, HKEX, ASX, TSX, XETRA, EURONEXT, SGX, KRX
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # create-table command
    create_parser = subparsers.add_parser("create-table", help="Create ClickHouse table")
    create_parser.add_argument("--drop", action="store_true", help="Drop existing table first")
    create_parser.set_defaults(func=cmd_create_table)

    # fetch command
    fetch_parser = subparsers.add_parser("fetch", help="Fetch stock data")
    fetch_parser.add_argument("-s", "--symbol", type=str, required=True,
                              help="Stock symbol(s), comma-separated for multiple")
    fetch_parser.add_argument("-m", "--market", type=str, default="US",
                              help="Market code (default: US)")
    fetch_parser.add_argument("-d", "--duration", type=str, default="1week",
                              help="Time duration (default: 1week)")
    fetch_parser.set_defaults(func=cmd_fetch)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    args.func(args)


if __name__ == "__main__":
    main()
