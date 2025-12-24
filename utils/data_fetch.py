"""
Robust data fetching with retry logic, caching, and validation.

Handles API failures gracefully with exponential backoff and fallback to cache.
"""

import time
from typing import Optional, Dict, Any
import yfinance as yf
import pandas as pd

from config.settings import (
    FETCH_HISTORY_PERIOD,
    CHART_HISTORY_PERIOD,
    RETRY_ATTEMPTS,
    RETRY_DELAYS
)
from .logger import setup_logger
from .cache import CacheManager

logger = setup_logger(__name__)
cache = CacheManager()


def validate_data(data: Dict[str, Any], ticker: str) -> bool:
    """
    Validate fetched market data for sanity checks.
    
    Args:
        data: Dictionary with market data
        ticker: Ticker symbol for logging
    
    Returns:
        True if data passes validation, False otherwise
    """
    try:
        # Check required fields exist
        required_fields = ["current_price", "previous_close", "change_percent"]
        for field in required_fields:
            if field not in data:
                logger.error(f"Missing field {field} in data for {ticker}")
                return False
        
        # Check values are numeric
        if not all(isinstance(data[f], (int, float)) for f in required_fields):
            logger.error(f"Non-numeric values in data for {ticker}")
            return False
        
        # Check for reasonable values (not zero or negative prices)
        if data["current_price"] <= 0 or data["previous_close"] <= 0:
            logger.error(f"Invalid price values for {ticker}: current={data['current_price']}, prev={data['previous_close']}")
            return False
        
        # Check change_percent is reasonable (-100% to +100% should cover extreme cases)
        if abs(data["change_percent"]) > 100:
            logger.warning(f"Extreme change_percent for {ticker}: {data['change_percent']}%")
            # Don't fail, but log warning
        
        return True
    
    except Exception as e:
        logger.error(f"Validation error for {ticker}: {e}")
        return False


def fetch_market_data_with_retry(ticker: str, instrument_name: str) -> Optional[Dict[str, Any]]:
    """
    Fetch market data with exponential backoff retry logic.
    
    Attempts to fetch data multiple times with increasing delays.
    Falls back to cached data if all attempts fail.
    
    Args:
        ticker: Yahoo Finance ticker symbol
        instrument_name: Human-readable instrument name
    
    Returns:
        Dictionary with market data or None if all attempts fail
    """
    for attempt in range(RETRY_ATTEMPTS):
        try:
            logger.info(f"Fetching data for {instrument_name} ({ticker}), attempt {attempt + 1}/{RETRY_ATTEMPTS}")
            
            # Fetch data from yfinance
            ticker_obj = yf.Ticker(ticker)
            hist = ticker_obj.history(period=FETCH_HISTORY_PERIOD)
            
            # Validate we got data
            if hist.empty or len(hist) < 2:
                raise ValueError(f"Insufficient data: got {len(hist)} rows, need at least 2")
            
            # Extract prices
            current_price = hist['Close'].iloc[-1]
            previous_close = hist['Close'].iloc[-2]
            change_percent = ((current_price - previous_close) / previous_close) * 100
            
            # Build data dictionary
            data = {
                "instrument": instrument_name,
                "ticker": ticker,
                "current_price": float(current_price),
                "previous_close": float(previous_close),
                "change_percent": float(change_percent),
                "status": "success",
                "cached": False
            }
            
            # Validate data
            if not validate_data(data, ticker):
                raise ValueError("Data validation failed")
            
            # Cache successful fetch
            cache.save_data(ticker, data)
            
            logger.info(f"Successfully fetched data for {instrument_name}: ${current_price:.2f} ({change_percent:+.2f}%)")
            return data
        
        except Exception as e:
            logger.warning(f"Attempt {attempt + 1} failed for {ticker}: {e}")
            
            # If not last attempt, wait before retry
            if attempt < RETRY_ATTEMPTS - 1:
                delay = RETRY_DELAYS[attempt]
                logger.info(f"Retrying in {delay} seconds...")
                time.sleep(delay)
    
    # All attempts failed, try to get cached data
    logger.error(f"All {RETRY_ATTEMPTS} attempts failed for {ticker}, trying cache...")
    cached_data = cache.get_last_known(ticker)
    
    if cached_data:
        cached_data["instrument"] = instrument_name
        cached_data["ticker"] = ticker
        cached_data["status"] = "cached"
        logger.info(f"Using cached data for {instrument_name} from {cached_data.get('cache_timestamp', 'unknown')}")
        return cached_data
    
    # No cache available
    logger.error(f"No cached data available for {ticker}")
    return {
        "instrument": instrument_name,
        "ticker": ticker,
        "status": "error",
        "error_message": f"Failed to fetch data after {RETRY_ATTEMPTS} attempts and no cache available"
    }


def fetch_historical_data_with_retry(ticker: str, period: str = CHART_HISTORY_PERIOD) -> Optional[pd.DataFrame]:
    """
    Fetch historical OHLCV data for charts with retry logic.
    
    Args:
        ticker: Yahoo Finance ticker symbol
        period: History period (e.g., "60d", "1y")
    
    Returns:
        DataFrame with OHLCV data or None if failed
    """
    for attempt in range(RETRY_ATTEMPTS):
        try:
            logger.info(f"Fetching historical data for {ticker}, attempt {attempt + 1}/{RETRY_ATTEMPTS}")
            
            ticker_obj = yf.Ticker(ticker)
            hist = ticker_obj.history(period=period)
            
            if hist.empty:
                raise ValueError(f"No historical data returned for {ticker}")
            
            # Cache historical data
            cache.save_historical_data(ticker, hist)
            
            logger.info(f"Successfully fetched {len(hist)} historical records for {ticker}")
            return hist
        
        except Exception as e:
            logger.warning(f"Attempt {attempt + 1} failed for historical data {ticker}: {e}")
            
            if attempt < RETRY_ATTEMPTS - 1:
                delay = RETRY_DELAYS[attempt]
                logger.info(f"Retrying in {delay} seconds...")
                time.sleep(delay)
    
    # Try cached historical data
    logger.error(f"All attempts failed for historical data {ticker}, trying cache...")
    cached_hist = cache.get_historical_data(ticker)
    
    if cached_hist is not None and not cached_hist.empty:
        logger.info(f"Using {len(cached_hist)} cached historical records for {ticker}")
        return cached_hist
    
    logger.error(f"No cached historical data available for {ticker}")
    return None


def get_market_data(ticker: str, instrument_name: str) -> Dict[str, Any]:
    """
    High-level function to get market data (wrapper around retry logic).
    
    Args:
        ticker: Yahoo Finance ticker symbol
        instrument_name: Human-readable instrument name
    
    Returns:
        Dictionary with market data (always returns something, check status field)
    """
    result = fetch_market_data_with_retry(ticker, instrument_name)
    
    if result is None:
        return {
            "instrument": instrument_name,
            "ticker": ticker,
            "status": "error",
            "error_message": "Unknown error occurred"
        }
    
    return result
