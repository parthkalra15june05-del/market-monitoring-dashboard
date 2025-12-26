"""
Unit tests for technical indicators.
"""

import pytest
import pandas as pd
import numpy as np
from analytics.indicators import (
    calculate_moving_averages,
    calculate_rsi,
    calculate_volatility,
    detect_trend
)


class TestMovingAverages:
    """Test moving average calculations."""

    def test_calculate_ma_success(self):
        """Test MA calculation with sufficient data."""
        # Create sample data
        dates = pd.date_range('2024-01-01', periods=30)
        df = pd.DataFrame({
            'Close': np.random.uniform(100, 110, 30)
        }, index=dates)

        result = calculate_moving_averages(df)

        assert 'ma_short' in result
        assert 'ma_long' in result
        assert 'current_price' in result
        assert result['ma_short'] > 0
        assert result['ma_long'] > 0

    def test_calculate_ma_insufficient_data(self):
        """Test MA calculation with insufficient data."""
        dates = pd.date_range('2024-01-01', periods=10)
        df = pd.DataFrame({
            'Close': np.random.uniform(100, 110, 10)
        }, index=dates)

        result = calculate_moving_averages(df)
        assert result == {}

    def test_calculate_ma_empty_dataframe(self):
        """Test MA calculation with empty DataFrame."""
        df = pd.DataFrame()
        result = calculate_moving_averages(df)
        assert result == {}


class TestRSI:
    """Test RSI calculations."""

    def test_calculate_rsi_success(self):
        """Test RSI calculation with sufficient data."""
        dates = pd.date_range('2024-01-01', periods=30)
        # Create trending data
        prices = np.linspace(100, 110, 30)
        df = pd.DataFrame({'Close': prices}, index=dates)

        rsi = calculate_rsi(df)

        assert rsi is not None
        assert 0 <= rsi <= 100

    def test_calculate_rsi_insufficient_data(self):
        """Test RSI with insufficient data."""
        dates = pd.date_range('2024-01-01', periods=10)
        df = pd.DataFrame({
            'Close': np.random.uniform(100, 110, 10)
        }, index=dates)

        rsi = calculate_rsi(df)
        assert rsi is None

    def test_calculate_rsi_overbought(self):
        """Test RSI with strong uptrend (should be high)."""
        dates = pd.date_range('2024-01-01', periods=30)
        prices = np.linspace(100, 150, 30)  # Strong uptrend
        df = pd.DataFrame({'Close': prices}, index=dates)

        rsi = calculate_rsi(df)
        assert rsi > 50  # Should be in upper range


class TestVolatility:
    """Test volatility calculations."""

    def test_calculate_volatility_success(self):
        """Test volatility calculation."""
        dates = pd.date_range('2024-01-01', periods=30)
        df = pd.DataFrame({
            'Close': np.random.uniform(100, 110, 30)
        }, index=dates)

        result = calculate_volatility(df)

        assert 'current_volatility' in result
        assert 'average_volatility' in result
        assert 'volatility_ratio' in result
        assert result['current_volatility'] >= 0

    def test_calculate_volatility_insufficient_data(self):
        """Test volatility with insufficient data."""
        dates = pd.date_range('2024-01-01', periods=5)
        df = pd.DataFrame({
            'Close': np.random.uniform(100, 110, 5)
        }, index=dates)

        result = calculate_volatility(df)
        assert result == {}


class TestTrendDetection:
    """Test trend detection."""

    def test_detect_bullish_trend(self):
        """Test detection of bullish trend."""
        dates = pd.date_range('2024-01-01', periods=30)
        prices = np.linspace(100, 120, 30)  # Uptrend
        df = pd.DataFrame({'Close': prices}, index=dates)

        result = detect_trend(df)
        assert result['trend'] == 'bullish'

    def test_detect_bearish_trend(self):
        """Test detection of bearish trend."""
        dates = pd.date_range('2024-01-01', periods=30)
        prices = np.linspace(120, 100, 30)  # Downtrend
        df = pd.DataFrame({'Close': prices}, index=dates)

        result = detect_trend(df)
        assert result['trend'] == 'bearish'