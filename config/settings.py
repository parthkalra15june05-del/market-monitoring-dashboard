"""
Centralized configuration for market monitoring dashboard.

All instrument definitions, thresholds, and system settings are defined here.
"""

# ============================================================================
# INSTRUMENTS CONFIGURATION
# ============================================================================

# Financial instruments to monitor (Yahoo Finance ticker symbols)
INSTRUMENTS = {
    "NIFTY 50": "^NSEI",      # India's benchmark stock index
    "USD/INR": "INR=X"        # US Dollar to Indian Rupee exchange rate
}

# ============================================================================
# ALERT THRESHOLDS
# ============================================================================

# Percentage change thresholds for triggering alerts
# These represent significant single-day movements
THRESHOLDS = {
    "NIFTY 50": {
        "info": 1.0,      # 1% - Normal alert threshold
        "warning": 2.0,   # 2% - High volatility
        "critical": 3.0   # 3% - Extreme movement
    },
    "USD/INR": {
        "info": 0.5,      # 0.5% - Normal alert threshold
        "warning": 1.0,   # 1.0% - High volatility
        "critical": 1.5   # 1.5% - Extreme movement
    }
}

# ============================================================================
# SYSTEM CONFIGURATION
# ============================================================================

# Dashboard auto-refresh interval (seconds)
REFRESH_INTERVAL = 60

# Data fetching configuration
FETCH_HISTORY_PERIOD = "5d"    # Days of history to fetch for current data
CHART_HISTORY_PERIOD = "60d"   # Days of history for chart display
RETRY_ATTEMPTS = 3              # Number of retry attempts for API calls
RETRY_DELAYS = [2, 4, 8]        # Exponential backoff delays (seconds)

# Technical analysis parameters
MA_SHORT_PERIOD = 5             # Short-term moving average (days)
MA_LONG_PERIOD = 20             # Long-term moving average (days)
VOLATILITY_WINDOW = 10          # Rolling window for volatility calculation
RSI_PERIOD = 14                 # RSI calculation period

# Volatility alert multiplier (alert if volatility > avg * multiplier)
VOLATILITY_MULTIPLIER = 2.0

# Cache configuration
CACHE_DB_PATH = "data/cache.db"
CACHE_MAX_AGE_HOURS = 24

# Logging configuration
LOG_FILE_PATH = "logs/app.log"
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
