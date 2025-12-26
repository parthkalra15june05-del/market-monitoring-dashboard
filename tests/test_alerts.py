"""
Unit tests for alert evaluation.
"""

import pytest
from analytics.alerts import (
    Alert,
    evaluate_price_change_alert,
    evaluate_volatility_alert,
    evaluate_rsi_alert,
    get_alert_summary,
    SEVERITY_INFO,
    SEVERITY_WARNING,
    SEVERITY_CRITICAL
)


class TestAlertClass:
    """Test Alert class."""

    def test_alert_creation(self):
        """Test creating an alert."""
        alert = Alert(
            instrument="NIFTY 50",
            ticker="^NSEI",
            severity=SEVERITY_WARNING,
            message="Test alert",
            alert_type="price_change",
            value=2.5,
            threshold=2.0
        )

        assert alert.instrument == "NIFTY 50"
        assert alert.severity == SEVERITY_WARNING
        assert alert.value == 2.5

    def test_alert_to_dict(self):
        """Test converting alert to dictionary."""
        alert = Alert(
            instrument="NIFTY 50",
            ticker="^NSEI",
            severity=SEVERITY_INFO,
            message="Test",
            alert_type="price_change"
        )

        alert_dict = alert.to_dict()
        assert 'instrument' in alert_dict
        assert 'severity' in alert_dict
        assert 'timestamp' in alert_dict


class TestPriceChangeAlerts:
    """Test price change alert evaluation."""

    def test_no_alert_below_threshold(self):
        """Test no alert when below threshold."""
        alert = evaluate_price_change_alert("NIFTY 50", "^NSEI", 0.5)
        assert alert is None

    def test_info_alert(self):
        """Test info level alert."""
        alert = evaluate_price_change_alert("NIFTY 50", "^NSEI", 1.5)
        assert alert is not None
        assert alert.severity == SEVERITY_INFO

    def test_warning_alert(self):
        """Test warning level alert."""
        alert = evaluate_price_change_alert("NIFTY 50", "^NSEI", 2.5)
        assert alert is not None
        assert alert.severity == SEVERITY_WARNING

    def test_critical_alert(self):
        """Test critical level alert."""
        alert = evaluate_price_change_alert("NIFTY 50", "^NSEI", 3.5)
        assert alert is not None
        assert alert.severity == SEVERITY_CRITICAL

    def test_negative_change(self):
        """Test alert with negative change."""
        alert = evaluate_price_change_alert("NIFTY 50", "^NSEI", -2.5)
        assert alert is not None
        assert alert.severity == SEVERITY_WARNING


class TestRSIAlerts:
    """Test RSI alert evaluation."""

    def test_no_alert_neutral_rsi(self):
        """Test no alert for neutral RSI."""
        alert = evaluate_rsi_alert("NIFTY 50", "^NSEI", 50.0)
        assert alert is None

    def test_overbought_alert(self):
        """Test overbought alert."""
        alert = evaluate_rsi_alert("NIFTY 50", "^NSEI", 75.0)
        assert alert is not None
        assert "overbought" in alert.message.lower()

    def test_oversold_alert(self):
        """Test oversold alert."""
        alert = evaluate_rsi_alert("NIFTY 50", "^NSEI", 25.0)
        assert alert is not None
        assert "oversold" in alert.message.lower()

    def test_severe_overbought(self):
        """Test severe overbought condition."""
        alert = evaluate_rsi_alert("NIFTY 50", "^NSEI", 85.0)
        assert alert is not None
        assert alert.severity == SEVERITY_WARNING


class TestAlertSummary:
    """Test alert summary functions."""

    def test_empty_alert_summary(self):
        """Test summary with no alerts."""
        summary = get_alert_summary([])
        assert summary['total'] == 0
        assert summary[SEVERITY_INFO] == 0

    def test_alert_summary(self):
        """Test summary with multiple alerts."""
        alerts = [
            Alert("Test1", "T1", SEVERITY_INFO, "msg", "type"),
            Alert("Test2", "T2", SEVERITY_WARNING, "msg", "type"),
            Alert("Test3", "T3", SEVERITY_CRITICAL, "msg", "type"),
            Alert("Test4", "T4", SEVERITY_INFO, "msg", "type"),
        ]

        summary = get_alert_summary(alerts)
        assert summary['total'] == 4
        assert summary[SEVERITY_INFO] == 2
        assert summary[SEVERITY_WARNING] == 1
        assert summary[SEVERITY_CRITICAL] == 1