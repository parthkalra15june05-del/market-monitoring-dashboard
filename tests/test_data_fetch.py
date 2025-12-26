"""
Unit tests for data fetching module.
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch
from utils.data_fetch import validate_data, get_market_data


class TestDataValidation:
    """Test data validation functions."""

    def test_validate_data_success(self):
        """Test validation with valid data."""
        data = {
            "current_price": 100.0,
            "previous_close": 95.0,
            "change_percent": 5.26
        }
        assert validate_data(data, "TEST") is True

    def test_validate_data_missing_field(self):
        """Test validation with missing field."""
        data = {
            "current_price": 100.0,
            "previous_close": 95.0
        }
        assert validate_data(data, "TEST") is False

    def test_validate_data_negative_price(self):
        """Test validation with negative price."""
        data = {
            "current_price": -100.0,
            "previous_close": 95.0,
            "change_percent": 5.26
        }
        assert validate_data(data, "TEST") is False

    def test_validate_data_extreme_change(self):
        """Test validation with extreme percentage change (should still pass)."""
        data = {
            "current_price": 100.0,
            "previous_close": 50.0,
            "change_percent": 100.0
        }
        # Should pass but log warning
        assert validate_data(data, "TEST") is True


class TestGetMarketData:
    """Test market data fetching."""

    @patch('utils.data_fetch.fetch_market_data_with_retry')
    def test_get_market_data_success(self, mock_fetch):
        """Test successful data fetch."""
        mock_fetch.return_value = {
            "instrument": "Test",
            "ticker": "TEST",
            "status": "success",
            "current_price": 100.0
        }

        result = get_market_data("TEST", "Test")
        assert result["status"] == "success"
        assert result["current_price"] == 100.0

    @patch('utils.data_fetch.fetch_market_data_with_retry')
    def test_get_market_data_none_return(self, mock_fetch):
        """Test when fetch returns None."""
        mock_fetch.return_value = None

        result = get_market_data("TEST", "Test")
        assert result["status"] == "error"
        assert "error_message" in result