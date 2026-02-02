"""ClickHouse schema for live data tables."""


def create_live_ltp_table(client, drop_existing: bool = False) -> None:
    """
    Create table for storing live LTP data.

    Args:
        client: ClickHouse client
        drop_existing: Whether to drop existing table first
    """
    if drop_existing:
        client.command("DROP TABLE IF EXISTS live_ltp")

    query = """
    CREATE TABLE IF NOT EXISTS live_ltp (
        symbol String,
        timestamp DateTime,
        ltp Float64
    )
    ENGINE = MergeTree()
    ORDER BY (symbol, timestamp)
    """
    client.command(query)
    print("   ✅ Created table: live_ltp")


def create_live_quotes_table(client, drop_existing: bool = False) -> None:
    """
    Create table for storing live quote snapshots.

    Args:
        client: ClickHouse client
        drop_existing: Whether to drop existing table first
    """
    if drop_existing:
        client.command("DROP TABLE IF EXISTS live_quotes")

    query = """
    CREATE TABLE IF NOT EXISTS live_quotes (
        symbol String,
        timestamp DateTime,
        open Nullable(Float64),
        high Nullable(Float64),
        low Nullable(Float64),
        close Nullable(Float64),
        last_price Nullable(Float64),
        average_price Nullable(Float64),
        volume Nullable(Int64),
        total_buy_quantity Nullable(Int64),
        total_sell_quantity Nullable(Int64),
        bid_price Nullable(Float64),
        bid_quantity Nullable(Int64),
        offer_price Nullable(Float64),
        offer_quantity Nullable(Int64),
        day_change Nullable(Float64),
        day_change_perc Nullable(Float64),
        upper_circuit_limit Nullable(Float64),
        lower_circuit_limit Nullable(Float64),
        open_interest Nullable(Int64),
        implied_volatility Nullable(Float64)
    )
    ENGINE = MergeTree()
    ORDER BY (symbol, timestamp)
    """
    client.command(query)
    print("   ✅ Created table: live_quotes")


def create_option_chain_table(client, drop_existing: bool = False) -> None:
    """
    Create table for storing option chain snapshots.

    Args:
        client: ClickHouse client
        drop_existing: Whether to drop existing table first
    """
    if drop_existing:
        client.command("DROP TABLE IF EXISTS option_chain_data")

    query = """
    CREATE TABLE IF NOT EXISTS option_chain_data (
        timestamp DateTime,
        underlying String,
        underlying_ltp Nullable(Float64),
        strike_price Float64,
        option_type String,
        trading_symbol String,
        ltp Nullable(Float64),
        open_interest Nullable(Int64),
        volume Nullable(Int64),
        delta Nullable(Float64),
        gamma Nullable(Float64),
        theta Nullable(Float64),
        vega Nullable(Float64),
        rho Nullable(Float64),
        iv Nullable(Float64)
    )
    ENGINE = MergeTree()
    ORDER BY (underlying, strike_price, option_type, timestamp)
    """
    client.command(query)
    print("   ✅ Created table: option_chain_data")


def create_all_live_tables(client, drop_existing: bool = False) -> None:
    """
    Create all live data tables.

    Args:
        client: ClickHouse client
        drop_existing: Whether to drop existing tables first
    """
    print("📊 Creating live data tables...")
    create_live_ltp_table(client, drop_existing)
    create_live_quotes_table(client, drop_existing)
    create_option_chain_table(client, drop_existing)
    print("   ✅ All live data tables created!")
