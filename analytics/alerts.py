"""
Alert evaluation logic for market monitoring.

Evaluates price changes, volatility, and technical signals against thresholds.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime

from config.settings import THRESHOLDS, VOLATILITY_MULTIPLIER
from utils.logger import setup_logger

logger = setup_logger(__name__)

# Alert severity levels
SEVERITY_INFO = "info"
SEVERITY_WARNING = "warning"
SEVERITY_CRITICAL = "critical"


class Alert:
    """Represents a single market alert."""

    def __init__(
            self,
            instrument: str,
            ticker: str,
            severity: str,
            message: str,
            alert_type: str,
            value: Optional[float] = None,
            threshold: Optional[float] = None
    ):
        """
        Initialize an alert.

        Args:
            instrument: Human-readable instrument name
            ticker: Ticker symbol
            severity: Alert severity (info/warning/critical)
            message: Alert message
            alert_type: Type of alert (price_change/volatility/rsi/trend)
            value: The value that triggered the alert
            threshold: The threshold that was exceeded
        """
        self.instrument = instrument
        self.ticker = ticker
        self.severity = severity
        self.message = message
        self.alert_type = alert_type
        self.value = value
        self.threshold = threshold
        self.timestamp = datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        """Convert alert to dictionary for easy serialization."""
        return {
            "instrument": self.instrument,
            "ticker": self.ticker,
            "severity": self.severity,
            "message": self.message,
            "alert_type": self.alert_type,
            "value": self.value,
            "threshold": self.threshold,
            "timestamp": self.timestamp.isoformat()
        }

    def __repr__(self) -> str:
        return f"Alert({self.severity.upper()}: {self.instrument} - {self.message})"


def evaluate_price_change_alert(
        instrument: str,
        ticker: str,
        change_percent: float
) -> Optional[Alert]:
    """
    Evaluate if price change exceeds thresholds.

    Args:
        instrument: Human-readable instrument name
        ticker: Ticker symbol
        change_percent: Percentage change

    Returns:
        Alert object if threshold exceeded, None otherwise
    """
    try:
        # Get thresholds for this instrument
        if instrument not in THRESHOLDS:
            logger.warning(f"No thresholds defined for {instrument}")
            return None

        thresholds = THRESHOLDS[instrument]
        abs_change = abs(change_percent)

        # Determine severity level
        severity = None
        threshold_value = None

        if abs_change >= thresholds["critical"]:
            severity = SEVERITY_CRITICAL
            threshold_value = thresholds["critical"]
        elif abs_change >= thresholds["warning"]:
            severity = SEVERITY_WARNING
            threshold_value = thresholds["warning"]
        elif abs_change >= thresholds["info"]:
            severity = SEVERITY_INFO
            threshold_value = thresholds["info"]

        # No alert if no threshold exceeded
        if severity is None:
            return None

        # Create alert message
        direction = "up" if change_percent > 0 else "down"
        message = f"{instrument} moved {direction} by {abs_change:.2f}% (threshold: {threshold_value}%)"

        alert = Alert(
            instrument=instrument,
            ticker=ticker,
            severity=severity,
            message=message,
            alert_type="price_change",
            value=abs_change,
            threshold=threshold_value
        )

        logger.info(f"Price change alert triggered: {alert}")
        return alert

    except Exception as e:
        logger.error(f"Error evaluating price change alert for {instrument}: {e}")
        return None


def evaluate_volatility_alert(
        instrument: str,
        ticker: str,
        volatility_data: Dict[str, float]
) -> Optional[Alert]:
    """
    Evaluate if volatility is abnormally high.

    Args:
        instrument: Human-readable instrument name
        ticker: Ticker symbol
        volatility_data: Dictionary from calculate_volatility()

    Returns:
        Alert object if volatility is high, None otherwise
    """
    try:
        if not volatility_data:
            return None

        vol_ratio = volatility_data.get("volatility_ratio", 0)
        current_vol = volatility_data.get("current_volatility", 0)
        avg_vol = volatility_data.get("average_volatility", 0)

        # Check if volatility exceeds multiplier threshold
        if vol_ratio > VOLATILITY_MULTIPLIER:
            message = (
                f"{instrument} volatility is {vol_ratio:.2f}x above average "
                f"(Current: {current_vol:.2f}%, Avg: {avg_vol:.2f}%)"
            )

            # Determine severity based on how much it exceeds threshold
            if vol_ratio > VOLATILITY_MULTIPLIER * 2:
                severity = SEVERITY_CRITICAL
            elif vol_ratio > VOLATILITY_MULTIPLIER * 1.5:
                severity = SEVERITY_WARNING
            else:
                severity = SEVERITY_INFO

            alert = Alert(
                instrument=instrument,
                ticker=ticker,
                severity=severity,
                message=message,
                alert_type="volatility",
                value=vol_ratio,
                threshold=VOLATILITY_MULTIPLIER
            )

            logger.info(f"Volatility alert triggered: {alert}")
            return alert

        return None

    except Exception as e:
        logger.error(f"Error evaluating volatility alert for {instrument}: {e}")
        return None


def evaluate_rsi_alert(
        instrument: str,
        ticker: str,
        rsi: Optional[float]
) -> Optional[Alert]:
    """
    Evaluate if RSI indicates overbought or oversold conditions.

    Args:
        instrument: Human-readable instrument name
        ticker: Ticker symbol
        rsi: RSI value (0-100)

    Returns:
        Alert object if RSI is extreme, None otherwise
    """
    try:
        if rsi is None:
            return None

        severity = None
        message = None

        if rsi >= 70:
            # Overbought condition
            if rsi >= 80:
                severity = SEVERITY_WARNING
                message = f"{instrument} is severely overbought (RSI: {rsi:.1f})"
            else:
                severity = SEVERITY_INFO
                message = f"{instrument} is overbought (RSI: {rsi:.1f})"

        elif rsi <= 30:
            # Oversold condition
            if rsi <= 20:
                severity = SEVERITY_WARNING
                message = f"{instrument} is severely oversold (RSI: {rsi:.1f})"
            else:
                severity = SEVERITY_INFO
                message = f"{instrument} is oversold (RSI: {rsi:.1f})"

        # No alert if RSI is in normal range
        if severity is None:
            return None

        alert = Alert(
            instrument=instrument,
            ticker=ticker,
            severity=severity,
            message=message,
            alert_type="rsi",
            value=rsi,
            threshold=70 if rsi >= 70 else 30
        )

        logger.info(f"RSI alert triggered: {alert}")
        return alert

    except Exception as e:
        logger.error(f"Error evaluating RSI alert for {instrument}: {e}")
        return None


def evaluate_trend_alert(
        instrument: str,
        ticker: str,
        trend_data: Dict[str, Any]
) -> Optional[Alert]:
    """
    Evaluate if there's a significant trend change.

    Args:
        instrument: Human-readable instrument name
        ticker: Ticker symbol
        trend_data: Dictionary from detect_trend()

    Returns:
        Alert object if significant trend detected, None otherwise
    """
    try:
        if not trend_data or trend_data.get("trend") == "unknown":
            return None

        trend = trend_data.get("trend")
        ma_diff = abs(trend_data.get("ma_diff_percent", 0))

        # Only alert on strong trends (>1% MA difference)
        if ma_diff < 1.0:
            return None

        # Determine severity based on trend strength
        if ma_diff >= 3.0:
            severity = SEVERITY_WARNING
        elif ma_diff >= 2.0:
            severity = SEVERITY_INFO
        else:
            return None  # Not strong enough

        message = f"{instrument} shows {trend} trend (MA divergence: {ma_diff:.2f}%)"

        alert = Alert(
            instrument=instrument,
            ticker=ticker,
            severity=severity,
            message=message,
            alert_type="trend",
            value=ma_diff,
            threshold=1.0
        )

        logger.info(f"Trend alert triggered: {alert}")
        return alert

    except Exception as e:
        logger.error(f"Error evaluating trend alert for {instrument}: {e}")
        return None


def evaluate_all_alerts(
        market_data: Dict[str, Any],
        analysis: Dict[str, Any]
) -> List[Alert]:
    """
    Evaluate all alert conditions for an instrument.

    Args:
        market_data: Dictionary from data_fetch.get_market_data()
        analysis: Dictionary from indicators.analyze_instrument()

    Returns:
        List of Alert objects
    """
    alerts = []

    instrument = market_data.get("instrument", "Unknown")
    ticker = market_data.get("ticker", "Unknown")

    logger.info(f"Evaluating alerts for {instrument}")

    # Skip if data fetch failed
    if market_data.get("status") == "error":
        logger.warning(f"Skipping alerts for {instrument} due to data fetch error")
        return alerts

    # 1. Price change alert
    change_percent = market_data.get("change_percent")
    if change_percent is not None:
        price_alert = evaluate_price_change_alert(instrument, ticker, change_percent)
        if price_alert:
            alerts.append(price_alert)

    # 2. Volatility alert
    volatility_data = analysis.get("volatility", {})
    if volatility_data:
        vol_alert = evaluate_volatility_alert(instrument, ticker, volatility_data)
        if vol_alert:
            alerts.append(vol_alert)

    # 3. RSI alert
    rsi = analysis.get("rsi")
    if rsi is not None:
        rsi_alert = evaluate_rsi_alert(instrument, ticker, rsi)
        if rsi_alert:
            alerts.append(rsi_alert)

    # 4. Trend alert
    trend_data = analysis.get("trend", {})
    if trend_data:
        trend_alert = evaluate_trend_alert(instrument, ticker, trend_data)
        if trend_alert:
            alerts.append(trend_alert)

    logger.info(f"Generated {len(alerts)} alerts for {instrument}")
    return alerts


def get_alert_summary(alerts: List[Alert]) -> Dict[str, int]:
    """
    Get summary statistics of alerts by severity.

    Args:
        alerts: List of Alert objects

    Returns:
        Dictionary with counts by severity level
    """
    summary = {
        SEVERITY_INFO: 0,
        SEVERITY_WARNING: 0,
        SEVERITY_CRITICAL: 0,
        "total": len(alerts)
    }

    for alert in alerts:
        if alert.severity in summary:
            summary[alert.severity] += 1

    return summary


def format_alert_message(alert: Alert) -> str:
    """
    Format alert for display in UI.

    Args:
        alert: Alert object

    Returns:
        Formatted string for display
    """
    emoji_map = {
        SEVERITY_INFO: "ℹ️",
        SEVERITY_WARNING: "⚠️",
        SEVERITY_CRITICAL: "🚨"
    }

    emoji = emoji_map.get(alert.severity, "•")
    return f"{emoji} **{alert.severity.upper()}**: {alert.message}"