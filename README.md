# Market Monitoring Dashboard 📊

A real-time market monitoring system that tracks key financial instruments and alerts you to abnormal price movements. This is a **decision-support tool** for learning and monitoring, not an automated trading system.

## 🎯 What Does This System Do?

Imagine having a vigilant assistant watching the markets 24/7. This dashboard:
- Continuously fetches live prices for NIFTY 50 (India's stock market index) and USD/INR (currency exchange rate)
- Calculates how much prices have changed since yesterday
- Triggers color-coded alerts when movements exceed safe thresholds
- Displays everything in a clean, easy-to-read dashboard

**Key Point:** This system only **monitors and alerts** - it never executes trades. You stay in full control.

## 🏗️ System Architecture

The system is built with three logical layers:

### 1. Data Layer (Data Fetching)
- **What:** Fetches real-time market data from Yahoo Finance
- **How:** Uses `yfinance` library to get latest prices and historical data
- **Why:** We need reliable, free market data without needing API keys

### 2. Logic Layer (Rule-Based Agent)
- **What:** Analyzes price changes and decides if alerts are needed
- **How:** Simple threshold-based rules (no machine learning complexity)
- **Rules:**
  - NIFTY 50: Alert if price moves more than ±1% from previous close
  - USD/INR: Alert if price moves more than ±0.5% from previous close
- **Why:** These thresholds indicate unusual market activity worth your attention

### 3. UI Layer (Dashboard)
- **What:** Visual interface showing all data and alerts
- **How:** Built with Streamlit for instant web-based display
- **Features:**
  - Live price updates
  - Color-coded alerts (🔴 Red for warnings)
  - Line charts showing recent price trends
  - Auto-refresh every 60 seconds

## 📦 Project Structure

```
market-monitoring-dashboard/
├── app.py              # Main application (all code in one file)
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## 🚀 How to Run the Project

### Step 1: Install Dependencies
Open your terminal in the project directory and run:

```bash
pip install -r requirements.txt
```

This installs:
- `streamlit` - Web dashboard framework
- `yfinance` - Market data fetching
- `pandas` - Data manipulation
- `plotly` - Interactive charts

### Step 2: Run the Dashboard
```bash
streamlit run app.py
```

### Step 3: View the Dashboard
Your browser will automatically open to `http://localhost:8501`

If it doesn't open automatically, just visit that URL in your browser.

### Step 4: Monitor the Markets
The dashboard will:
- Show current prices and changes
- Display alerts if thresholds are breached
- Update automatically every 60 seconds
- Show price trend charts

## 🧩 How Each Component Works

### Data Fetching (`fetch_market_data()`)
```python
# Fetches latest data from Yahoo Finance
# Returns: current price, previous close, percentage change
```
- Uses yfinance to download recent data
- Extracts the most recent price and yesterday's closing price
- Calculates the percentage change

### Alert Logic (`check_alert()`)
```python
# Simple rule-based decision making
# If change > threshold: return alert
```
- Compares percentage change against threshold
- Returns alert status with color coding
- Completely transparent and explainable

### Dashboard (`main()`)
```python
# Streamlit UI that brings everything together
# Auto-refreshes and displays all information
```
- Fetches data for both instruments
- Checks alerts
- Renders metrics, charts, and alerts
- Uses Streamlit's auto-refresh feature

## 🎓 Key Concepts Explained

### Why NIFTY 50?
India's benchmark stock market index tracking the top 50 companies. When NIFTY moves significantly, it indicates major market sentiment shifts.

### Why USD/INR?
The exchange rate between US Dollar and Indian Rupee. Important for international trade, investments, and economic indicators.

### Why These Thresholds?
- **1% for NIFTY:** Stock indices typically move 0.3-0.5% daily. 1%+ indicates heightened volatility.
- **0.5% for USD/INR:** Currency pairs are more stable. 0.5%+ is unusual for a single day.

### Why No Machine Learning?
For beginners, rule-based systems are:
- Easier to understand and debug
- Fully transparent and explainable
- Sufficient for threshold-based monitoring
- No need for training data or model complexity

## 🔮 Future Extensions

This system can be enhanced with:

1. **More Instruments**
   - Track stocks (RELIANCE.NS, TCS.NS)
   - Commodities (gold, oil)
   - Crypto (BTC-USD, ETH-USD)

2. **Advanced Alerts**
   - Email/SMS notifications
   - Multiple threshold levels (warning vs critical)
   - Historical alert logs

3. **Better Analytics**
   - Volatility calculations
   - Moving averages
   - Support/resistance levels
   - Correlation analysis

4. **Data Storage**
   - SQLite database for historical tracking
   - CSV export functionality
   - Performance tracking over time

5. **Machine Learning** (Advanced)
   - Anomaly detection using isolation forests
   - Predictive models (with proper disclaimers!)
   - Sentiment analysis from news

6. **Multi-User Features**
   - User preferences for instruments and thresholds
   - Custom watchlists
   - Shared alert configurations

## ⚠️ Important Disclaimers

- **Not Financial Advice:** This is an educational monitoring tool only
- **No Trading:** This system does not execute trades
- **Data Delays:** Yahoo Finance data may have 15-minute delays
- **Use at Your Own Risk:** Always verify information before making financial decisions

## 🛠️ Troubleshooting

**Problem:** `yfinance` fails to fetch data
- **Solution:** Check internet connection; Yahoo Finance may be temporarily down

**Problem:** Charts not showing
- **Solution:** Ensure `plotly` is installed correctly

**Problem:** Dashboard not refreshing
- **Solution:** Click the "Rerun" button in the Streamlit interface

## 📚 Learning Resources

- **Streamlit Docs:** https://docs.streamlit.io
- **yfinance Guide:** https://pypi.org/project/yfinance/
- **Pandas Tutorials:** https://pandas.pydata.org/docs/

## 📄 License

This is an educational project. Feel free to modify and extend it for learning purposes.

---

**Built with ❤️ for learning financial system development**
