# 📈 Market Monitoring Dashboard

Real-time market monitoring dashboard for NIFTY 50 and USD/INR with technical analysis, intelligent alerts, and interactive visualizations.

## 🌟 Features

### Core Functionality
- **Real-time Data Fetching** - Fetches live market data from Yahoo Finance with retry logic and exponential backoff
- **SQLite Caching** - Automatic caching with fallback for API failures
- **Technical Analysis** - Moving averages, RSI, volatility calculations, and trend detection
- **Intelligent Alerts** - Multi-level alerts (Info/Warning/Critical) based on price changes, volatility, and technical indicators
- **Interactive Charts** - Plotly-powered candlestick charts with volume, RSI, and volatility panels

### Dashboard Features
- Auto-refresh capability with configurable intervals
- Expandable instrument sections with detailed analysis
- Color-coded alerts with severity indicators
- Multiple chart views (Comprehensive, Price & Volume, RSI, Volatility)
- Responsive design with professional styling

## 📁 Project Structure

```
market-monitoring-dashboard/
├── app.py                      # Main Streamlit application
├── config/
│   ├── __init__.py
│   └── settings.py            # Centralized configuration
├── utils/
│   ├── __init__.py
│   ├── data_fetch.py          # Data fetching with retry logic
│   ├── cache.py               # SQLite caching layer
│   └── logger.py              # Logging configuration
├── analytics/
│   ├── __init__.py
│   ├── indicators.py          # Technical indicators (MA, RSI, volatility)
│   └── alerts.py              # Alert evaluation logic
├── visualization/
│   ├── __init__.py
│   └── charts.py              # Plotly chart generation
├── data/
│   └── cache.db               # SQLite cache (auto-created)
├── logs/
│   └── app.log                # Application logs (auto-created)
├── tests/
│   ├── test_data_fetch.py
│   ├── test_indicators.py
│   └── test_alerts.py
├── requirements.txt
├── .env.example
├── README.md
└── WARP.md
```

## 🚀 Getting Started

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd market-monitoring-dashboard
```

2. **Create virtual environment** (recommended)
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Create necessary directories**
```bash
mkdir -p data logs
```

5. **Configure environment variables** (optional)
```bash
cp .env.example .env
# Edit .env if needed
```

### Running the Dashboard

```bash
streamlit run app.py
```

The dashboard will open in your browser at `http://localhost:8501`

## ⚙️ Configuration

All configuration is centralized in `config/settings.py`:

### Monitored Instruments
```python
INSTRUMENTS = {
    "NIFTY 50": "^NSEI",
    "USD/INR": "INR=X"
}
```

### Alert Thresholds
```python
THRESHOLDS = {
    "NIFTY 50": {
        "info": 1.0,      # 1% movement
        "warning": 2.0,   # 2% movement
        "critical": 3.0   # 3% movement
    },
    "USD/INR": {
        "info": 0.5,
        "warning": 1.0,
        "critical": 1.5
    }
}
```

### Technical Analysis Parameters
```python
MA_SHORT_PERIOD = 5       # Short-term moving average
MA_LONG_PERIOD = 20       # Long-term moving average
RSI_PERIOD = 14           # RSI calculation period
VOLATILITY_WINDOW = 10    # Volatility rolling window
```

### System Settings
```python
REFRESH_INTERVAL = 60          # Auto-refresh interval (seconds)
CHART_HISTORY_PERIOD = "60d"   # Historical data for charts
RETRY_ATTEMPTS = 3             # API retry attempts
```

## 📊 Technical Indicators

### Moving Averages (MA)
- **Short-term MA (5-day)** - Quick trend detection
- **Long-term MA (20-day)** - Overall trend direction
- **Trend Detection** - Bullish/Bearish/Neutral based on MA crossover

### Relative Strength Index (RSI)
- **Overbought** - RSI ≥ 70 (potential reversal down)
- **Oversold** - RSI ≤ 30 (potential reversal up)
- **Neutral** - RSI between 30-70

### Volatility
- **Rolling Volatility** - 10-day standard deviation of returns
- **Volatility Ratio** - Current vs. average volatility
- **High Volatility Alert** - Triggers when ratio > 2.0x

## 🔔 Alert System

### Alert Levels
1. **Info (ℹ️)** - Minor movements, informational
2. **Warning (⚠️)** - Significant movements requiring attention
3. **Critical (🚨)** - Extreme movements requiring immediate attention

### Alert Types
- **Price Change Alerts** - Based on percentage thresholds
- **Volatility Alerts** - Abnormally high volatility
- **RSI Alerts** - Overbought/oversold conditions
- **Trend Alerts** - Strong bullish/bearish trends

## 🗄️ Data Management

### Caching Strategy
- **Automatic Caching** - All successful API calls are cached
- **Cache Validity** - 24 hours (configurable)
- **Fallback Mechanism** - Uses cached data when API fails
- **SQLite Database** - Lightweight, serverless storage

### Data Sources
- **Yahoo Finance API** - Via `yfinance` library
- **Real-time Data** - Latest market prices and historical data
- **Retry Logic** - Exponential backoff (2s, 4s, 8s delays)

## 📈 Chart Types

1. **Comprehensive Chart** - All-in-one view with price, RSI, and volatility
2. **Price & Volume** - Candlestick chart with moving averages and volume
3. **RSI Chart** - Relative Strength Index with overbought/oversold zones
4. **Volatility Chart** - Rolling volatility over time

## 🧪 Testing

Run tests using pytest:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_indicators.py
```

## 📝 Logging

Logs are stored in `logs/app.log`:
- **File Logging** - DEBUG level (detailed logs)
- **Console Logging** - WARNING level (errors only)
- **Log Rotation** - Manual cleanup recommended

View logs:
```bash
tail -f logs/app.log
```

## 🐛 Troubleshooting

### Common Issues

**1. Data Fetch Failures**
- Check internet connection
- Verify Yahoo Finance is accessible
- Check logs in `logs/app.log`
- Dashboard will use cached data automatically

**2. Cache Database Locked**
- Close other instances of the dashboard
- Delete `data/cache.db` and restart

**3. Missing Dependencies**
- Run `pip install -r requirements.txt` again
- Ensure Python 3.9+ is installed

**4. Streamlit Errors**
- Clear cache: Click ☰ → Clear cache in dashboard
- Restart the application

## 🔮 Future Enhancements

Potential features for future versions:
- [ ] Email/SMS alert notifications
- [ ] More instruments (stocks, commodities, crypto)
- [ ] Custom alert rules builder
- [ ] Historical alert log
- [ ] Backtesting capabilities
- [ ] Export reports (PDF, Excel)
- [ ] Multi-timeframe analysis
- [ ] AI-powered predictions

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Contact

For questions or support, please open an issue on GitHub.

## 🙏 Acknowledgments

- **yfinance** - Yahoo Finance API wrapper
- **Streamlit** - Interactive web app framework
- **Plotly** - Interactive charting library
- **Pandas** - Data manipulation and analysis

---

**Built with ❤️ for market enthusiasts and traders**