"""Technical indicator calculations."""

import numpy as np
import pandas as pd
import ta
from ta.trend import (
    SMAIndicator, EMAIndicator, WMAIndicator, MACD, ADXIndicator,
    AroonIndicator, PSARIndicator, IchimokuIndicator
)
from ta.momentum import (
    RSIIndicator, StochasticOscillator, WilliamsRIndicator,
    ROCIndicator, UltimateOscillator, StochRSIIndicator
)
from ta.volatility import (
    BollingerBands, AverageTrueRange, KeltnerChannel, DonchianChannel
)
from ta.volume import (
    OnBalanceVolumeIndicator, VolumeWeightedAveragePrice,
    MFIIndicator, AccDistIndexIndicator, ChaikinMoneyFlowIndicator,
    ForceIndexIndicator, EaseOfMovementIndicator
)


def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate all technical indicators.

    Args:
        df: DataFrame with OHLCV data

    Returns:
        DataFrame with all indicators added
    """
    print("🔧 Calculating technical indicators...")

    high = df["high"]
    low = df["low"]
    close = df["close"]
    volume = df["volume"]
    open_price = df["open"]

    # Price Metrics
    df["typical_price"] = (high + low + close) / 3
    df["weighted_close"] = (high + low + 2 * close) / 4
    df["price_range"] = high - low

    # Moving Averages
    print("   • Moving Averages...")
    for period in [5, 10, 20, 50, 100, 200]:
        df[f"sma_{period}"] = SMAIndicator(close, window=period).sma_indicator()

    for period in [5, 10, 12, 20, 26, 50, 100, 200]:
        df[f"ema_{period}"] = EMAIndicator(close, window=period).ema_indicator()

    for period in [10, 20]:
        df[f"wma_{period}"] = WMAIndicator(close, window=period).wma()

    # MACD
    print("   • MACD...")
    macd = MACD(close)
    df["macd"] = macd.macd()
    df["macd_signal"] = macd.macd_signal()
    df["macd_histogram"] = macd.macd_diff()

    # RSI
    print("   • RSI...")
    for period in [6, 14, 21]:
        df[f"rsi_{period}"] = RSIIndicator(close, window=period).rsi()

    # Stochastic
    print("   • Stochastic Oscillators...")
    stoch = StochasticOscillator(high, low, close)
    df["stoch_k"] = stoch.stoch()
    df["stoch_d"] = stoch.stoch_signal()
    stoch_rsi = StochRSIIndicator(close)
    df["stoch_rsi"] = stoch_rsi.stochrsi()

    # Bollinger Bands
    print("   • Bollinger Bands...")
    bb = BollingerBands(close)
    df["bb_upper"] = bb.bollinger_hband()
    df["bb_middle"] = bb.bollinger_mavg()
    df["bb_lower"] = bb.bollinger_lband()
    df["bb_width"] = bb.bollinger_wband()
    df["bb_percent"] = bb.bollinger_pband()

    # ATR & Volatility
    print("   • ATR & Volatility...")
    df["atr_14"] = AverageTrueRange(high, low, close, window=14).average_true_range()
    df["atr_20"] = AverageTrueRange(high, low, close, window=20).average_true_range()
    df["true_range"] = ta.volatility.average_true_range(high, low, close, window=1)
    df["natr"] = (df["atr_14"] / close) * 100

    # ADX
    print("   • ADX...")
    adx = ADXIndicator(high, low, close)
    df["adx"] = adx.adx()
    df["adx_pos"] = adx.adx_pos()
    df["adx_neg"] = adx.adx_neg()

    # Volume Indicators
    print("   • Volume Indicators...")
    df["obv"] = OnBalanceVolumeIndicator(close, volume).on_balance_volume()
    df["vwap"] = VolumeWeightedAveragePrice(high, low, close, volume).volume_weighted_average_price()
    df["mfi"] = MFIIndicator(high, low, close, volume).money_flow_index()
    df["ad"] = AccDistIndexIndicator(high, low, close, volume).acc_dist_index()
    df["cmf"] = ChaikinMoneyFlowIndicator(high, low, close, volume).chaikin_money_flow()
    df["force_index"] = ForceIndexIndicator(close, volume).force_index()
    df["eom"] = EaseOfMovementIndicator(high, low, volume).ease_of_movement()
    df["volume_sma_20"] = volume.rolling(window=20).mean()
    df["volume_ratio"] = volume / df["volume_sma_20"]

    # Momentum Indicators
    print("   • Momentum Indicators...")
    df["momentum_10"] = close - close.shift(10)
    df["roc_10"] = ROCIndicator(close, window=10).roc()
    df["roc_20"] = ROCIndicator(close, window=20).roc()
    df["williams_r"] = WilliamsRIndicator(high, low, close).williams_r()
    df["cci"] = ta.trend.CCIIndicator(high, low, close).cci()
    df["ultimate_osc"] = UltimateOscillator(high, low, close).ultimate_oscillator()
    df["trix"] = ta.trend.TRIXIndicator(close).trix()

    # Trend Indicators
    print("   • Trend Indicators...")
    psar = PSARIndicator(high, low, close)
    df["psar"] = psar.psar()

    # Supertrend
    atr = df["atr_14"]
    upper_band = ((high + low) / 2) + (2 * atr)
    lower_band = ((high + low) / 2) - (2 * atr)
    df["supertrend"] = np.where(close > upper_band.shift(1), lower_band, upper_band)
    df["supertrend_direction"] = np.where(close > df["supertrend"], 1, -1).astype(np.int8)

    # Aroon
    aroon = AroonIndicator(high, low)
    df["aroon_up"] = aroon.aroon_up()
    df["aroon_down"] = aroon.aroon_down()
    df["aroon_osc"] = df["aroon_up"] - df["aroon_down"]

    # Ichimoku
    print("   • Ichimoku Cloud...")
    ichimoku = IchimokuIndicator(high, low)
    df["ichimoku_tenkan"] = ichimoku.ichimoku_conversion_line()
    df["ichimoku_kijun"] = ichimoku.ichimoku_base_line()
    df["ichimoku_senkou_a"] = ichimoku.ichimoku_a()
    df["ichimoku_senkou_b"] = ichimoku.ichimoku_b()
    df["ichimoku_chikou"] = close.shift(-26)

    # Pivot Points
    print("   • Pivot Points...")
    df["pivot_point"] = (high + low + close) / 3
    df["pivot_r1"] = 2 * df["pivot_point"] - low
    df["pivot_s1"] = 2 * df["pivot_point"] - high
    df["pivot_r2"] = df["pivot_point"] + (high - low)
    df["pivot_s2"] = df["pivot_point"] - (high - low)
    df["pivot_r3"] = high + 2 * (df["pivot_point"] - low)
    df["pivot_s3"] = low - 2 * (high - df["pivot_point"])

    # Fibonacci Levels
    print("   • Fibonacci Levels...")
    rolling_high = high.rolling(window=20).max()
    rolling_low = low.rolling(window=20).min()
    price_diff = rolling_high - rolling_low

    df["fib_0"] = rolling_low
    df["fib_236"] = rolling_low + 0.236 * price_diff
    df["fib_382"] = rolling_low + 0.382 * price_diff
    df["fib_50"] = rolling_low + 0.5 * price_diff
    df["fib_618"] = rolling_low + 0.618 * price_diff
    df["fib_786"] = rolling_low + 0.786 * price_diff
    df["fib_100"] = rolling_high

    # Keltner & Donchian Channels
    print("   • Keltner & Donchian Channels...")
    keltner = KeltnerChannel(high, low, close)
    df["keltner_upper"] = keltner.keltner_channel_hband()
    df["keltner_middle"] = keltner.keltner_channel_mband()
    df["keltner_lower"] = keltner.keltner_channel_lband()

    donchian = DonchianChannel(high, low, close)
    df["donchian_upper"] = donchian.donchian_channel_hband()
    df["donchian_middle"] = donchian.donchian_channel_mband()
    df["donchian_lower"] = donchian.donchian_channel_lband()

    # Candlestick Patterns
    print("   • Candlestick Patterns...")
    df["pattern_doji"] = _detect_doji(open_price, high, low, close)
    df["pattern_hammer"] = _detect_hammer(open_price, high, low, close)
    df["pattern_engulfing"] = _detect_engulfing(open_price, close)
    df["pattern_morning_star"] = _detect_morning_star(open_price, close)
    df["pattern_evening_star"] = _detect_evening_star(open_price, close)
    df["pattern_three_white_soldiers"] = _detect_three_white_soldiers(open_price, close)
    df["pattern_three_black_crows"] = _detect_three_black_crows(open_price, close)

    print("   ✓ All indicators calculated")
    return df


def _detect_doji(open_price, high, low, close):
    body = abs(close - open_price)
    total_range = high - low
    return np.where((body <= 0.1 * total_range) & (total_range > 0), 1, 0).astype(np.int8)


def _detect_hammer(open_price, high, low, close):
    body = abs(close - open_price)
    lower_shadow = np.minimum(open_price, close) - low
    upper_shadow = high - np.maximum(open_price, close)
    return np.where(
        (lower_shadow >= 2 * body) & (upper_shadow <= body * 0.3),
        np.where(close > open_price, 1, -1),
        0
    ).astype(np.int8)


def _detect_engulfing(open_price, close):
    prev_open = open_price.shift(1)
    prev_close = close.shift(1)

    bullish = (prev_close < prev_open) & (close > open_price) & \
              (open_price < prev_close) & (close > prev_open)
    bearish = (prev_close > prev_open) & (close < open_price) & \
              (open_price > prev_close) & (close < prev_open)

    return (bullish.astype(int) - bearish.astype(int)).astype(np.int8)


def _detect_morning_star(open_price, close):
    day1_bearish = close.shift(2) < open_price.shift(2)
    day2_small = abs(close.shift(1) - open_price.shift(1)) < abs(close.shift(2) - open_price.shift(2)) * 0.3
    day3_bullish = close > open_price
    return np.where(day1_bearish & day2_small & day3_bullish, 1, 0).astype(np.int8)


def _detect_evening_star(open_price, close):
    day1_bullish = close.shift(2) > open_price.shift(2)
    day2_small = abs(close.shift(1) - open_price.shift(1)) < abs(close.shift(2) - open_price.shift(2)) * 0.3
    day3_bearish = close < open_price
    return np.where(day1_bullish & day2_small & day3_bearish, -1, 0).astype(np.int8)


def _detect_three_white_soldiers(open_price, close):
    bullish1 = close.shift(2) > open_price.shift(2)
    bullish2 = close.shift(1) > open_price.shift(1)
    bullish3 = close > open_price
    increasing = (close > close.shift(1)) & (close.shift(1) > close.shift(2))
    return np.where(bullish1 & bullish2 & bullish3 & increasing, 1, 0).astype(np.int8)


def _detect_three_black_crows(open_price, close):
    bearish1 = close.shift(2) < open_price.shift(2)
    bearish2 = close.shift(1) < open_price.shift(1)
    bearish3 = close < open_price
    decreasing = (close < close.shift(1)) & (close.shift(1) < close.shift(2))
    return np.where(bearish1 & bearish2 & bearish3 & decreasing, -1, 0).astype(np.int8)
