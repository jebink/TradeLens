"""Groww Trade API live data fetcher.

This module provides wrappers for the Groww Trade API Python SDK to fetch
real-time market data including quotes, LTP, OHLC, option chains, and Greeks.
"""

from typing import Optional, Union
from datetime import datetime
import pandas as pd

from growwapi import GrowwAPI

from tradelens.config import GrowwConfig


class GrowwLiveDataFetcher:
    """Wrapper for Groww Trade API live data endpoints."""

    # Exchange constants
    EXCHANGE_NSE = "NSE"
    EXCHANGE_BSE = "BSE"

    # Segment constants
    SEGMENT_CASH = "CASH"
    SEGMENT_FNO = "FNO"

    def __init__(self, config: Optional[GrowwConfig] = None):
        """
        Initialize the Groww API client.

        Args:
            config: GrowwConfig instance. If None, loads from environment.
        """
        if config is None:
            config = GrowwConfig.from_env()

        if not config.is_configured():
            raise ValueError(
                "Groww API token not configured. Set GROWW_API_TOKEN environment variable."
            )

        self._api = GrowwAPI(config.api_token)
        self._config = config

    @property
    def api(self) -> GrowwAPI:
        """Get the underlying GrowwAPI instance."""
        return self._api

    def get_quote(
        self,
        trading_symbol: str,
        exchange: str = "NSE",
        segment: str = "CASH",
    ) -> dict:
        """
        Fetch real-time quote for an individual instrument.

        Args:
            trading_symbol: Trading symbol (e.g., "NIFTY", "RELIANCE")
            exchange: Stock exchange (NSE or BSE)
            segment: Market segment (CASH or FNO)

        Returns:
            Quote data including OHLC, depth, volume, etc.
        """
        exchange_const = (
            self._api.EXCHANGE_NSE if exchange.upper() == "NSE" else self._api.EXCHANGE_BSE
        )
        segment_const = (
            self._api.SEGMENT_CASH if segment.upper() == "CASH" else self._api.SEGMENT_FNO
        )

        response = self._api.get_quote(
            exchange=exchange_const,
            segment=segment_const,
            trading_symbol=trading_symbol.upper(),
        )
        return response

    def get_ltp(
        self,
        symbols: Union[str, tuple, list],
        segment: str = "CASH",
    ) -> dict:
        """
        Fetch last traded price for multiple instruments.

        Args:
            symbols: Single symbol or tuple/list of symbols in format "EXCHANGE_SYMBOL"
                     (e.g., "NSE_NIFTY" or ("NSE_NIFTY", "NSE_RELIANCE"))
            segment: Market segment (CASH or FNO)

        Returns:
            Dictionary mapping symbols to their LTP values

        Note:
            Maximum 50 instruments supported per call.
        """
        segment_const = (
            self._api.SEGMENT_CASH if segment.upper() == "CASH" else self._api.SEGMENT_FNO
        )

        # Convert to tuple if list
        if isinstance(symbols, list):
            symbols = tuple(symbols)
        elif isinstance(symbols, str):
            symbols = (symbols,)

        # Validate limit
        if len(symbols) > 50:
            raise ValueError(f"Maximum 50 instruments per call (got {len(symbols)})")

        response = self._api.get_ltp(
            segment=segment_const,
            exchange_trading_symbols=symbols if len(symbols) > 1 else symbols[0],
        )
        return response

    def get_ohlc(
        self,
        symbols: Union[str, tuple, list],
        segment: str = "CASH",
    ) -> dict:
        """
        Fetch OHLC data for multiple instruments.

        Args:
            symbols: Single symbol or tuple/list of symbols in format "EXCHANGE_SYMBOL"
            segment: Market segment (CASH or FNO)

        Returns:
            Dictionary mapping symbols to their OHLC data

        Note:
            Maximum 50 instruments supported per call.
            This returns real-time snapshot, not historical candles.
        """
        segment_const = (
            self._api.SEGMENT_CASH if segment.upper() == "CASH" else self._api.SEGMENT_FNO
        )

        if isinstance(symbols, list):
            symbols = tuple(symbols)
        elif isinstance(symbols, str):
            symbols = (symbols,)

        if len(symbols) > 50:
            raise ValueError(f"Maximum 50 instruments per call (got {len(symbols)})")

        response = self._api.get_ohlc(
            segment=segment_const,
            exchange_trading_symbols=symbols if len(symbols) > 1 else symbols[0],
        )
        return response

    def get_option_chain(
        self,
        underlying: str,
        expiry_date: str,
        exchange: str = "NSE",
    ) -> dict:
        """
        Fetch complete option chain for an underlying.

        Args:
            underlying: Underlying symbol (e.g., "NIFTY", "BANKNIFTY")
            expiry_date: Expiry date in YYYY-MM-DD format
            exchange: Stock exchange (NSE or BSE)

        Returns:
            Option chain data including Greeks, LTP, OI, volume for all strikes
        """
        exchange_const = (
            self._api.EXCHANGE_NSE if exchange.upper() == "NSE" else self._api.EXCHANGE_BSE
        )

        response = self._api.get_option_chain(
            exchange=exchange_const,
            underlying=underlying.upper(),
            expiry_date=expiry_date,
        )
        return response

    def get_greeks(
        self,
        underlying: str,
        trading_symbol: str,
        expiry: str,
        exchange: str = "NSE",
    ) -> dict:
        """
        Fetch Greeks for a specific FNO contract.

        Args:
            underlying: Underlying symbol (e.g., "NIFTY")
            trading_symbol: Full trading symbol (e.g., "NIFTY25O1425100CE")
            expiry: Expiry date in YYYY-MM-DD format
            exchange: Stock exchange (NSE or BSE)

        Returns:
            Greeks data (delta, gamma, theta, vega, rho, iv)
        """
        exchange_const = (
            self._api.EXCHANGE_NSE if exchange.upper() == "NSE" else self._api.EXCHANGE_BSE
        )

        response = self._api.get_greeks(
            exchange=exchange_const,
            underlying=underlying.upper(),
            trading_symbol=trading_symbol.upper(),
            expiry=expiry,
        )
        return response

    # -------------------------------------------------------------------------
    # DataFrame Conversion Methods
    # -------------------------------------------------------------------------

    def quote_to_dataframe(self, quote: dict, symbol: str) -> pd.DataFrame:
        """
        Convert quote response to DataFrame.

        Args:
            quote: Quote response from get_quote
            symbol: Symbol name for the DataFrame

        Returns:
            DataFrame with quote data
        """
        timestamp = datetime.now()

        # Flatten OHLC
        ohlc = quote.get("ohlc", {})

        row = {
            "symbol": symbol,
            "timestamp": timestamp,
            "open": ohlc.get("open"),
            "high": ohlc.get("high"),
            "low": ohlc.get("low"),
            "close": ohlc.get("close"),
            "last_price": quote.get("last_price"),
            "average_price": quote.get("average_price"),
            "volume": quote.get("volume"),
            "bid_price": quote.get("bid_price"),
            "bid_quantity": quote.get("bid_quantity"),
            "offer_price": quote.get("offer_price"),
            "offer_quantity": quote.get("offer_quantity"),
            "day_change": quote.get("day_change"),
            "day_change_perc": quote.get("day_change_perc"),
            "total_buy_quantity": quote.get("total_buy_quantity"),
            "total_sell_quantity": quote.get("total_sell_quantity"),
            "upper_circuit_limit": quote.get("upper_circuit_limit"),
            "lower_circuit_limit": quote.get("lower_circuit_limit"),
            "open_interest": quote.get("open_interest"),
            "implied_volatility": quote.get("implied_volatility"),
        }

        return pd.DataFrame([row])

    def ltp_to_dataframe(self, ltp_data: dict) -> pd.DataFrame:
        """
        Convert LTP response to DataFrame.

        Args:
            ltp_data: LTP response from get_ltp

        Returns:
            DataFrame with LTP data for all symbols
        """
        timestamp = datetime.now()
        rows = []

        for symbol, ltp in ltp_data.items():
            rows.append({
                "symbol": symbol,
                "timestamp": timestamp,
                "ltp": ltp,
            })

        return pd.DataFrame(rows)

    def ohlc_to_dataframe(self, ohlc_data: dict) -> pd.DataFrame:
        """
        Convert OHLC response to DataFrame.

        Args:
            ohlc_data: OHLC response from get_ohlc

        Returns:
            DataFrame with OHLC data for all symbols
        """
        timestamp = datetime.now()
        rows = []

        for symbol, ohlc in ohlc_data.items():
            rows.append({
                "symbol": symbol,
                "timestamp": timestamp,
                "open": ohlc.get("open"),
                "high": ohlc.get("high"),
                "low": ohlc.get("low"),
                "close": ohlc.get("close"),
            })

        return pd.DataFrame(rows)

    def option_chain_to_dataframe(
        self,
        option_chain: dict,
        underlying: str,
    ) -> pd.DataFrame:
        """
        Convert option chain response to DataFrame.

        Args:
            option_chain: Option chain response from get_option_chain
            underlying: Underlying symbol

        Returns:
            DataFrame with option chain data flattened
        """
        timestamp = datetime.now()
        underlying_ltp = option_chain.get("underlying_ltp")
        strikes = option_chain.get("strikes", {})

        rows = []
        for strike_price, options in strikes.items():
            for option_type in ["CE", "PE"]:
                if option_type in options:
                    opt = options[option_type]
                    greeks = opt.get("greeks", {})

                    rows.append({
                        "timestamp": timestamp,
                        "underlying": underlying,
                        "underlying_ltp": underlying_ltp,
                        "strike_price": float(strike_price),
                        "option_type": option_type,
                        "trading_symbol": opt.get("trading_symbol"),
                        "ltp": opt.get("ltp"),
                        "open_interest": opt.get("open_interest"),
                        "volume": opt.get("volume"),
                        "delta": greeks.get("delta"),
                        "gamma": greeks.get("gamma"),
                        "theta": greeks.get("theta"),
                        "vega": greeks.get("vega"),
                        "rho": greeks.get("rho"),
                        "iv": greeks.get("iv"),
                    })

        return pd.DataFrame(rows)


def create_groww_fetcher(config: Optional[GrowwConfig] = None) -> GrowwLiveDataFetcher:
    """
    Factory function to create a GrowwLiveDataFetcher.

    Args:
        config: Optional GrowwConfig instance

    Returns:
        Configured GrowwLiveDataFetcher instance
    """
    return GrowwLiveDataFetcher(config)
