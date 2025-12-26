"""
Technical indicators for market analysis.

Calculates moving averages, RSI, volatility, and trend signals.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional

from config.settings import (
    MA_SHORT_PERIOD,
    MA_LONG_PERIOD,
    RSI_PERIOD,
    VOLATILITY_WINDOW,
    VOLATILITY_MULTIPLIER
)
from utils.logger import setup_logger

logger = setup_logger(__name__)


def calculate_moving_averages(df: pd.DataFrame) -> Dict[str, float]:
    """
    Calculate short-term and long-term moving averages.

    Args:
        df: DataFrame with 'Close' column

    Returns:
        Dictionary with MA values and current price
    """
    try:
        if df is None or df.empty:
            logger.warning("Empty DataFrame provided for MA calculation")
            return {}

        if len(df) < MA_LONG_PERIOD:
            logger.warning(f"Insufficient data for MA calculation: {len(df)} rows, need {MA_LONG_PERIOD}")
            return {}

        # Calculate moving averages
        ma_short = df['Close'].rolling(window=MA_SHORT_PERIOD).mean().iloc[-1]
        ma_long = df['Close'].rolling(window=MA_LONG_PERIOD).mean().iloc[-1]
        current_price = df['Close'].iloc[-1]

        return {
            "ma_short": float(ma_short),
            "ma_long": float(ma_long),
            "current_price": float(current_price),
            "ma_short_period": MA_SHORT_PERIOD,
            "ma_long_period": MA_LONG_PERIOD
        }

    except Exception as e:
        logger.error(f"Error calculating moving averages: {e}")
        return {}


def calculate_rsi(df: pd.DataFrame, period: int = RSI_PERIOD) -> Optional[float]:
    """
    Calculate Relative Strength Index (RSI).

    RSI measures momentum on a scale of 0-100:
    - Above 70: Overbought (potential reversal down)
    - Below 30: Oversold (potential reversal up)

    Args:
        df: DataFrame with 'Close' column
        period: RSI calculation period (default from config)

    Returns:
        RSI value or None if calculation fails
    """
    try:
        if df is None or df.empty:
            logger.warning("Empty DataFrame provided for RSI calculation")
            return None

        if len(df) < period + 1:
            logger.warning(f"Insufficient data for RSI calculation: {len(df)} rows, need {period + 1}")
            return None

        # Calculate price changes
        delta = df['Close'].diff()

        # Separate gains and losses
        gains = delta.where(delta > 0, 0)
        losses = -delta.where(delta < 0, 0)

        # Calculate average gains and losses
        avg_gains = gains.rolling(window=period).mean()
        avg_losses = losses.rolling(window=period).mean()

        # Calculate RS and RSI
        rs = avg_gains / avg_losses
        rsi = 100 - (100 / (1 + rs))

        current_rsi = rsi.iloc[-1]

        if pd.isna(current_rsi):
            logger.warning("RSI calculation resulted in NaN")
            return None

        return float(current_rsi)

    except Exception as e:
        logger.error(f"Error calculating RSI: {e}")
        return None


def calculate_volatility(df: pd.DataFrame, window: int = VOLATILITY_WINDOW) -> Dict[str, float]:
    """
    Calculate rolling volatility (standard deviation of returns).

    Args:
        df: DataFrame with 'Close' column
        window: Rolling window size

    Returns:
        Dictionary with current volatility, average, and volatility ratio
    """
    try:
        if df is None or df.empty:
            logger.warning("Empty DataFrame provided for volatility calculation")
            return {}

        if len(df) < window + 1:
            logger.warning(f"Insufficient data for volatility calculation: {len(df)} rows, need {window + 1}")
            return {}

        # Calculate daily returns
        returns = df['Close'].pct_change()

        # Calculate rolling volatility (standard deviation)
        rolling_vol = returns.rolling(window=window).std()

        # Get current and average volatility
        current_vol = rolling_vol.iloc[-1]
        avg_vol = rolling_vol.mean()

        # Calculate volatility ratio (current vs average)
        vol_ratio = current_vol / avg_vol if avg_vol > 0 else 0

        return {
            "current_volatility": float(current_vol * 100),  # Convert to percentage
            "average_volatility": float(avg_vol * 100),
            "volatility_ratio": float(vol_ratio),
            "window": window
        }

    except Exception as e:
        logger.error(f"Error calculating volatility: {e}")
        return {}


def detect_trend(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Detect market trend using moving average crossover.

    Trend signals:
    - Bullish: Short MA > Long MA (uptrend)
    - Bearish: Short MA < Long MA (downtrend)
    - Neutral: MAs very close or insufficient data

    Args:
        df: DataFrame with 'Close' column

    Returns:
        Dictionary with trend signal and supporting data
    """
    try:
        ma_data = calculate_moving_averages(df)

        if not ma_data:
            return {
                "trend": "unknown",
                "signal": "No data available"
            }

        ma_short = ma_data["ma_short"]
        ma_long = ma_data["ma_long"]
        current_price = ma_data["current_price"]

        # Calculate percentage difference between MAs
        ma_diff_pct = ((ma_short - ma_long) / ma_long) * 100

        # Determine trend
        if ma_diff_pct > 0.5:
            trend = "bullish"
            signal = f"Uptrend: Short MA ({ma_short:.2f}) > Long MA ({ma_long:.2f})"
        elif ma_diff_pct < -0.5:
            trend = "bearish"
            signal = f"Downtrend: Short MA ({ma_short:.2f}) < Long MA ({ma_long:.2f})"
        else:
            trend = "neutral"
            signal = "MAs converged: No clear trend"

        return {
            "trend": trend,
            "signal": signal,
            "ma_short": ma_short,
            "ma_long": ma_long,
            "ma_diff_percent": float(ma_diff_pct),
            "price_above_ma_short": current_price > ma_short,
            "price_above_ma_long": current_price > ma_long
        }

    except Exception as e:
        logger.error(f"Error detecting trend: {e}")
        return {
            "trend": "error",
            "signal": f"Error: {str(e)}"
        }


def get_rsi_signal(rsi: Optional[float]) -> str:
    """
    Interpret RSI value into actionable signal.

    Args:
        rsi: RSI value (0-100)

    Returns:
        Human-readable signal string
    """
    if rsi is None:
        return "Insufficient data for RSI"

    if rsi >= 70:
        return f"Overbought (RSI: {rsi:.1f}) - Potential reversal down"
    elif rsi <= 30:
        return f"Oversold (RSI: {rsi:.1f}) - Potential reversal up"
    else:
        return f"Neutral (RSI: {rsi:.1f}) - No extreme momentum"


def is_high_volatility(volatility_data: Dict[str, float]) -> bool:
    """
    Check if current volatility is abnormally high.

    Args:
        volatility_data: Dictionary from calculate_volatility()

    Returns:
        True if volatility exceeds threshold
    """
    if not volatility_data:
        return False

    vol_ratio = volatility_data.get("volatility_ratio", 0)
    return vol_ratio > VOLATILITY_MULTIPLIER


def analyze_instrument(df: pd.DataFrame, ticker: str) -> Dict[str, Any]:
    """
    Perform comprehensive technical analysis on an instrument.

    Args:
        df: DataFrame with OHLCV data
        ticker: Ticker symbol for logging

    Returns:
        Dictionary with all indicators and analysis
    """
    try:
        logger.info(f"Analyzing {ticker} with {len(df)} data points")

        # Calculate all indicators
        ma_data = calculate_moving_averages(df)
        rsi = calculate_rsi(df)
        volatility = calculate_volatility(df)
        trend = detect_trend(df)

        # Build comprehensive analysis
        analysis = {
            "ticker": ticker,
            "data_points": len(df),
            "moving_averages": ma_data,
            "rsi": rsi,
            "rsi_signal": get_rsi_signal(rsi),
            "volatility": volatility,
            "high_volatility": is_high_volatility(volatility),
            "trend": trend
        }

        # Format RSI for logging
        rsi_display = f"{rsi:.1f}" if rsi is not None else "N/A"
        logger.info(f"Analysis complete for {ticker}: {trend['trend']} trend, RSI {rsi_display}")
        return analysis

    except Exception as e:
        logger.error(f"Error analyzing {ticker}: {e}")
        return {
            "ticker": ticker,
            "error": str(e)
        }