"""Command-line interface for TradeLens data pipeline."""

import argparse
import json
import warnings
import numpy as np
import pandas as pd

from tradelens.config import ClickHouseConfig, GrowwConfig, get_yahoo_symbol
from tradelens.db.client import get_client
from tradelens.db.schema import create_table
from tradelens.db.live_data_schema import create_all_live_tables
from tradelens.fetchers.yahoo import fetch_stock_data, parse_duration
from tradelens.fetchers.groww import GrowwLiveDataFetcher
from tradelens.indicators.technical import calculate_indicators
from tradelens.services.live_stream import create_ltp_stream, create_quote_stream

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


# =============================================================================
# Groww Live Data Commands
# =============================================================================


def cmd_groww_quote(args) -> None:
    """Fetch live quote from Groww API."""
    try:
        fetcher = GrowwLiveDataFetcher()
        quote = fetcher.get_quote(
            trading_symbol=args.symbol,
            exchange=args.exchange,
            segment=args.segment,
        )
        print(f"\n📊 Quote for {args.symbol} ({args.exchange})")
        print("=" * 60)
        print(json.dumps(quote, indent=2))
    except Exception as e:
        print(f"❌ Error: {e}")


def cmd_groww_ltp(args) -> None:
    """Fetch live LTP from Groww API."""
    try:
        symbols = [s.strip() for s in args.symbols.split(",")]
        fetcher = GrowwLiveDataFetcher()
        ltp_data = fetcher.get_ltp(symbols, segment=args.segment)

        print(f"\n📈 LTP Data ({args.segment})")
        print("=" * 60)
        for symbol, ltp in ltp_data.items():
            print(f"  {symbol}: ₹{ltp:,.2f}")
    except Exception as e:
        print(f"❌ Error: {e}")


def cmd_groww_ohlc(args) -> None:
    """Fetch live OHLC from Groww API."""
    try:
        symbols = [s.strip() for s in args.symbols.split(",")]
        fetcher = GrowwLiveDataFetcher()
        ohlc_data = fetcher.get_ohlc(symbols, segment=args.segment)

        print(f"\n📊 OHLC Data ({args.segment})")
        print("=" * 60)
        for symbol, ohlc in ohlc_data.items():
            print(f"\n  {symbol}:")
            print(f"    Open:  ₹{ohlc['open']:,.2f}")
            print(f"    High:  ₹{ohlc['high']:,.2f}")
            print(f"    Low:   ₹{ohlc['low']:,.2f}")
            print(f"    Close: ₹{ohlc['close']:,.2f}")
    except Exception as e:
        print(f"❌ Error: {e}")


def cmd_groww_options(args) -> None:
    """Fetch option chain from Groww API."""
    try:
        fetcher = GrowwLiveDataFetcher()
        option_chain = fetcher.get_option_chain(
            underlying=args.underlying,
            expiry_date=args.expiry,
            exchange=args.exchange,
        )

        print(f"\n🎯 Option Chain for {args.underlying} (Expiry: {args.expiry})")
        print("=" * 60)
        print(f"Underlying LTP: ₹{option_chain.get('underlying_ltp', 'N/A'):,.2f}")
        print("-" * 60)

        strikes = option_chain.get("strikes", {})
        # Show top 5 strikes by default
        strike_keys = sorted(strikes.keys(), key=float)
        for strike in strike_keys[:10]:
            data = strikes[strike]
            ce = data.get("CE", {})
            pe = data.get("PE", {})
            print(
                f"  {strike}: "
                f"CE ₹{ce.get('ltp', 0):,.2f} (OI: {ce.get('open_interest', 0):,}) | "
                f"PE ₹{pe.get('ltp', 0):,.2f} (OI: {pe.get('open_interest', 0):,})"
            )

        if len(strike_keys) > 10:
            print(f"  ... and {len(strike_keys) - 10} more strikes")
    except Exception as e:
        print(f"❌ Error: {e}")


def cmd_groww_stream(args) -> None:
    """Start live data stream from Groww API."""
    try:
        symbols = [s.strip() for s in args.symbols.split(",")]

        if args.mode == "ltp":
            stream = create_ltp_stream(
                symbols=symbols,
                segment=args.segment,
                interval_seconds=args.interval,
            )
        else:
            stream = create_quote_stream(
                symbols=symbols,
                exchange=args.exchange,
                segment=args.segment,
                interval_seconds=args.interval,
            )

        print("\n🔴 Starting live stream (Ctrl+C to stop)...")
        stream.start(store_to_db=not args.no_store)
    except Exception as e:
        print(f"❌ Error: {e}")


def cmd_create_live_tables(args) -> None:
    """Create ClickHouse tables for live data."""
    config = ClickHouseConfig.from_env()
    client = get_client(config)
    print("✅ Connected to ClickHouse")
    create_all_live_tables(client, drop_existing=args.drop)


def cmd_groww_test(args) -> None:
    """Test Groww API connection and debug issues."""
    import traceback
    from tradelens.config import GrowwConfig
    
    print("\n🔍 Groww API Diagnostic Test")
    print("=" * 60)
    
    # Check config
    config = GrowwConfig.from_env()
    token = config.api_token
    
    print(f"\n1️⃣  Token Check:")
    if not token:
        print("   ❌ GROWW_API_TOKEN is empty!")
        return
    
    # Mask token for display
    masked = token[:8] + "..." + token[-4:] if len(token) > 12 else "***"
    print(f"   ✅ Token loaded: {masked}")
    print(f"   Token length: {len(token)} characters")
    
    # Try to create API client
    print(f"\n2️⃣  API Client Test:")
    try:
        from growwapi import GrowwAPI
        api = GrowwAPI(token)
        print("   ✅ GrowwAPI client created")
    except Exception as e:
        print(f"   ❌ Failed to create client: {e}")
        return
    
    # Try a simple API call
    print(f"\n3️⃣  API Call Test (get_ltp for NSE_RELIANCE):")
    try:
        # Try with the simplest possible call
        result = api.get_ltp(
            segment=api.SEGMENT_CASH,
            exchange_trading_symbols="NSE_RELIANCE"
        )
        print(f"   ✅ Success! Response: {result}")
    except Exception as e:
        print(f"   ❌ API Error: {e}")
        print(f"\n   Full traceback:")
        traceback.print_exc()
        
        # Check if it's a HTTP error
        error_str = str(e).lower()
        if "forbidden" in error_str or "403" in error_str:
            print("\n   💡 Possible causes for 'Access Forbidden':")
            print("      - API token may be invalid or expired")
            print("      - Your Groww account may not have API access enabled")
            print("      - The API subscription may have expired")
            print("      - Rate limiting may be in effect")
            print("\n   📝 Please verify:")
            print("      1. Your API token is correct (check Groww Trade API dashboard)")
            print("      2. Your API subscription is active")
            print("      3. The token has permissions for Live Data API")



def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="TradeLens Data Pipeline - Fetch and store stock data with technical indicators",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Yahoo Finance (Historical Data)
  tradelens create-table
  tradelens fetch -s AAPL -m US -d 1week
  tradelens fetch --symbol RELIANCE --market NSE --duration 1month

  # Groww API (Live Data)
  tradelens groww-quote --symbol NIFTY --exchange NSE
  tradelens groww-ltp --symbols "NSE_NIFTY,NSE_RELIANCE"
  tradelens groww-ohlc --symbols "NSE_NIFTY"
  tradelens groww-options --underlying NIFTY --expiry 2025-02-27
  tradelens groww-stream --symbols "NSE_NIFTY,NSE_RELIANCE" --interval 5

Available Markets (Yahoo):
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

    # =========================================================================
    # Groww Live Data Commands
    # =========================================================================

    # groww-quote command
    quote_parser = subparsers.add_parser("groww-quote", help="Fetch live quote from Groww")
    quote_parser.add_argument("-s", "--symbol", type=str, required=True,
                              help="Trading symbol (e.g., NIFTY, RELIANCE)")
    quote_parser.add_argument("-e", "--exchange", type=str, default="NSE",
                              help="Exchange (NSE or BSE, default: NSE)")
    quote_parser.add_argument("--segment", type=str, default="CASH",
                              help="Segment (CASH or FNO, default: CASH)")
    quote_parser.set_defaults(func=cmd_groww_quote)

    # groww-ltp command
    ltp_parser = subparsers.add_parser("groww-ltp", help="Fetch live LTP from Groww")
    ltp_parser.add_argument("-s", "--symbols", type=str, required=True,
                            help="Symbols in EXCHANGE_SYMBOL format, comma-separated")
    ltp_parser.add_argument("--segment", type=str, default="CASH",
                            help="Segment (CASH or FNO, default: CASH)")
    ltp_parser.set_defaults(func=cmd_groww_ltp)

    # groww-ohlc command
    ohlc_parser = subparsers.add_parser("groww-ohlc", help="Fetch live OHLC from Groww")
    ohlc_parser.add_argument("-s", "--symbols", type=str, required=True,
                             help="Symbols in EXCHANGE_SYMBOL format, comma-separated")
    ohlc_parser.add_argument("--segment", type=str, default="CASH",
                             help="Segment (CASH or FNO, default: CASH)")
    ohlc_parser.set_defaults(func=cmd_groww_ohlc)

    # groww-options command
    options_parser = subparsers.add_parser("groww-options", help="Fetch option chain from Groww")
    options_parser.add_argument("-u", "--underlying", type=str, required=True,
                                help="Underlying symbol (e.g., NIFTY, BANKNIFTY)")
    options_parser.add_argument("--expiry", type=str, required=True,
                                help="Expiry date in YYYY-MM-DD format")
    options_parser.add_argument("-e", "--exchange", type=str, default="NSE",
                                help="Exchange (NSE or BSE, default: NSE)")
    options_parser.set_defaults(func=cmd_groww_options)

    # groww-stream command
    stream_parser = subparsers.add_parser("groww-stream", help="Start live data stream")
    stream_parser.add_argument("-s", "--symbols", type=str, required=True,
                               help="Symbols, comma-separated")
    stream_parser.add_argument("-i", "--interval", type=int, default=5,
                               help="Polling interval in seconds (default: 5)")
    stream_parser.add_argument("-m", "--mode", type=str, default="ltp",
                               choices=["ltp", "quote"],
                               help="Stream mode (default: ltp)")
    stream_parser.add_argument("-e", "--exchange", type=str, default="NSE",
                               help="Exchange for quote mode (default: NSE)")
    stream_parser.add_argument("--segment", type=str, default="CASH",
                               help="Segment (CASH or FNO, default: CASH)")
    stream_parser.add_argument("--no-store", action="store_true",
                               help="Don't store data to ClickHouse")
    stream_parser.set_defaults(func=cmd_groww_stream)

    # create-live-tables command
    live_tables_parser = subparsers.add_parser("create-live-tables",
                                                help="Create ClickHouse tables for live data")
    live_tables_parser.add_argument("--drop", action="store_true",
                                     help="Drop existing tables first")
    live_tables_parser.set_defaults(func=cmd_create_live_tables)

    # groww-test command
    test_parser = subparsers.add_parser("groww-test",
                                        help="Test Groww API connection and debug issues")
    test_parser.set_defaults(func=cmd_groww_test)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    args.func(args)


if __name__ == "__main__":
    main()

