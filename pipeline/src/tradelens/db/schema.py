"""ClickHouse table schema management."""

from clickhouse_connect.driver import Client


CREATE_TABLE_QUERY = """
CREATE TABLE IF NOT EXISTS stock_data_1min (
    -- Primary identifiers
    id UUID DEFAULT generateUUIDv4(),
    symbol String,
    timestamp DateTime,
    interval String DEFAULT '1m',
    
    -- Yahoo Finance OHLCV Data
    open Float64,
    high Float64,
    low Float64,
    close Float64,
    adj_close Float64,
    volume UInt64,
    
    -- Price metrics
    typical_price Nullable(Float64),
    weighted_close Nullable(Float64),
    price_range Nullable(Float64),
    
    -- Moving Averages
    sma_5 Nullable(Float64),
    sma_10 Nullable(Float64),
    sma_20 Nullable(Float64),
    sma_50 Nullable(Float64),
    sma_100 Nullable(Float64),
    sma_200 Nullable(Float64),
    ema_5 Nullable(Float64),
    ema_10 Nullable(Float64),
    ema_12 Nullable(Float64),
    ema_20 Nullable(Float64),
    ema_26 Nullable(Float64),
    ema_50 Nullable(Float64),
    ema_100 Nullable(Float64),
    ema_200 Nullable(Float64),
    wma_10 Nullable(Float64),
    wma_20 Nullable(Float64),
    
    -- MACD Indicators
    macd Nullable(Float64),
    macd_signal Nullable(Float64),
    macd_histogram Nullable(Float64),
    
    -- RSI Indicators
    rsi_6 Nullable(Float64),
    rsi_14 Nullable(Float64),
    rsi_21 Nullable(Float64),
    
    -- Stochastic Oscillators
    stoch_k Nullable(Float64),
    stoch_d Nullable(Float64),
    stoch_rsi Nullable(Float64),
    
    -- Bollinger Bands
    bb_upper Nullable(Float64),
    bb_middle Nullable(Float64),
    bb_lower Nullable(Float64),
    bb_width Nullable(Float64),
    bb_percent Nullable(Float64),
    
    -- Average True Range & Volatility
    atr_14 Nullable(Float64),
    atr_20 Nullable(Float64),
    true_range Nullable(Float64),
    natr Nullable(Float64),
    
    -- ADX - Average Directional Index
    adx Nullable(Float64),
    adx_pos Nullable(Float64),
    adx_neg Nullable(Float64),
    
    -- Volume Indicators
    obv Nullable(Float64),
    vwap Nullable(Float64),
    mfi Nullable(Float64),
    ad Nullable(Float64),
    cmf Nullable(Float64),
    force_index Nullable(Float64),
    eom Nullable(Float64),
    volume_sma_20 Nullable(Float64),
    volume_ratio Nullable(Float64),
    
    -- Momentum Indicators
    momentum_10 Nullable(Float64),
    roc_10 Nullable(Float64),
    roc_20 Nullable(Float64),
    williams_r Nullable(Float64),
    cci Nullable(Float64),
    ultimate_osc Nullable(Float64),
    trix Nullable(Float64),
    
    -- Trend Indicators
    psar Nullable(Float64),
    supertrend Nullable(Float64),
    supertrend_direction Nullable(Int8),
    aroon_up Nullable(Float64),
    aroon_down Nullable(Float64),
    aroon_osc Nullable(Float64),
    
    -- Ichimoku Cloud
    ichimoku_tenkan Nullable(Float64),
    ichimoku_kijun Nullable(Float64),
    ichimoku_senkou_a Nullable(Float64),
    ichimoku_senkou_b Nullable(Float64),
    ichimoku_chikou Nullable(Float64),
    
    -- Pivot Points
    pivot_point Nullable(Float64),
    pivot_r1 Nullable(Float64),
    pivot_r2 Nullable(Float64),
    pivot_r3 Nullable(Float64),
    pivot_s1 Nullable(Float64),
    pivot_s2 Nullable(Float64),
    pivot_s3 Nullable(Float64),
    
    -- Fibonacci Levels
    fib_0 Nullable(Float64),
    fib_236 Nullable(Float64),
    fib_382 Nullable(Float64),
    fib_50 Nullable(Float64),
    fib_618 Nullable(Float64),
    fib_786 Nullable(Float64),
    fib_100 Nullable(Float64),
    
    -- Additional Indicators
    keltner_upper Nullable(Float64),
    keltner_middle Nullable(Float64),
    keltner_lower Nullable(Float64),
    donchian_upper Nullable(Float64),
    donchian_middle Nullable(Float64),
    donchian_lower Nullable(Float64),
    
    -- Candlestick Pattern Detection
    pattern_doji Nullable(Int8),
    pattern_hammer Nullable(Int8),
    pattern_engulfing Nullable(Int8),
    pattern_morning_star Nullable(Int8),
    pattern_evening_star Nullable(Int8),
    pattern_three_white_soldiers Nullable(Int8),
    pattern_three_black_crows Nullable(Int8),
    
    -- Metadata
    data_source String DEFAULT 'yahoo_finance',
    created_at DateTime DEFAULT now(),
    updated_at DateTime DEFAULT now()
)
ENGINE = MergeTree()
PARTITION BY toYYYYMM(timestamp)
ORDER BY (symbol, timestamp)
SETTINGS index_granularity = 8192
"""


def create_table(client: Client, drop_existing: bool = False) -> None:
    """Create the stock_data_1min table in ClickHouse."""
    if drop_existing:
        print("🗑️  Dropping existing table if exists...")
        client.command("DROP TABLE IF EXISTS stock_data_1min")

    client.command(CREATE_TABLE_QUERY)
    print("✅ Table 'stock_data_1min' created successfully!")

    # Verify table creation
    result = client.query("DESCRIBE TABLE stock_data_1min")
    print(f"\n📋 Table structure ({len(result.result_rows)} columns)")
