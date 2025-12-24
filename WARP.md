# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

This is a **Market Monitoring Dashboard** - a real-time decision-support system built with Streamlit that monitors financial instruments (NIFTY 50 and USD/INR) and provides threshold-based alerts.

**Key Architecture Pattern:** Single-file application (`app.py`) organized into three logical layers:
- **Data Layer:** Fetches market data from Yahoo Finance using `yfinance`
- **Logic Layer:** Rule-based alert system with configurable thresholds
- **UI Layer:** Streamlit dashboard with auto-refresh and interactive charts

**Design Philosophy:** 
- Transparency over complexity (rule-based alerts, not ML black boxes)
- Human-in-the-loop (monitoring and alerts only, no automated trading)
- Educational focus (extensively commented code)

## Common Commands

### Running the Application
```powershell
# Start the dashboard (auto-opens browser at http://localhost:8501)
streamlit run app.py
```

### Dependency Management
```powershell
# Install all dependencies
pip install -r requirements.txt

# Install a specific package and update requirements.txt
pip install <package-name>
pip freeze > requirements.txt
```

### Testing the Application
**Note:** This project currently has no automated tests. When adding tests:
- Create a `tests/` directory
- Use `pytest` as the testing framework
- Mock `yfinance` API calls to avoid network dependencies
- Test the alert logic (`check_alert()`) with various threshold scenarios

## Code Architecture

### Single-File Structure (`app.py`)
The application is intentionally kept in one file for simplicity. Code is organized by comments marking logical sections:

1. **CONFIGURATION (lines 20-41):** 
   - `INSTRUMENTS`: Dictionary mapping display names to Yahoo Finance tickers
   - `THRESHOLDS`: Alert thresholds per instrument (percentage change)
   - `REFRESH_INTERVAL`: Auto-refresh timing in seconds

2. **DATA LAYER (lines 44-102):**
   - `fetch_market_data()`: Fetches 5-day history to handle weekends/holidays
   - Returns: `current_price`, `previous_close`, `change_percent`, `status`
   - Error handling returns `None` or error dict

3. **LOGIC LAYER (lines 105-149):**
   - `check_alert()`: Pure function that compares `change_percent` to `threshold`
   - Returns: `alert` (bool), `message` (string), `color` (for UI)
   - Transparent rule-based logic (no external dependencies)

4. **VISUALIZATION LAYER (lines 152-205):**
   - `create_price_chart()`: Generates 30-day Plotly line charts
   - Returns: Plotly Figure object or `None` on error

5. **UI LAYER (lines 208-345):**
   - `main()`: Orchestrates data fetching, alert checking, and rendering
   - Uses Streamlit's column layout for metrics
   - Auto-refresh via `time.sleep()` + `st.rerun()`

### Key Data Flow
```
ticker_symbol → fetch_market_data() → data dict
data["change_percent"] + threshold → check_alert() → alert_result
alert_result + data → Streamlit UI components
```

### Extension Points
When adding new features, modify these areas:

**Adding New Instruments:**
1. Update `INSTRUMENTS` dict with new ticker symbols
2. Add corresponding threshold to `THRESHOLDS` dict
3. No other code changes needed (loop handles all instruments)

**Changing Alert Logic:**
- Modify `check_alert()` function (currently threshold-based)
- Potential enhancements: multi-level thresholds, time-based rules, volatility detection

**Adding Data Persistence:**
- Insert database writes in `fetch_market_data()` after successful fetch
- Consider SQLite for simplicity (no server needed)

**Notification System:**
- Add notification calls in `main()` when `alert_result["alert"] == True`
- Keep UI alerts separate from external notifications (email/SMS)

## Configuration Constants

All configuration is centralized at the top of `app.py`:

- **Instrument tickers:** Use Yahoo Finance symbol format (e.g., `^NSEI` for indices, `INR=X` for forex)
- **Thresholds:** Percentage values (1.0 = 1%)
- **Refresh interval:** Seconds between updates (default 60)

Balance refresh rate against Yahoo Finance rate limits (unofficial API, no documented limits but avoid aggressive polling).

## Yahoo Finance Data Notes

The `yfinance` library is an **unofficial API wrapper**:
- Data may have 15-minute delays
- Historical data requests (`period="5d"`) are more reliable than real-time
- Weekend/holiday handling: Always fetch 5+ days to ensure at least 2 data points
- Error scenarios: Network issues, invalid tickers, Yahoo API changes

**When debugging data issues:**
1. Check if Yahoo Finance website shows data for the ticker
2. Test ticker directly: `yf.Ticker("^NSEI").history(period="5d")`
3. Verify date ranges aren't falling on market holidays

**Common Error: "Expecting value: line 1 column 1 (char 0)"**

This indicates Yahoo Finance API compatibility issues. Fix:
```powershell
pip install --upgrade yfinance
```

The app requires `yfinance>=1.0.0`. Older versions (0.2.x) are incompatible with current Yahoo Finance API.

## Streamlit-Specific Patterns

**Auto-Refresh Pattern:**
```python
time.sleep(REFRESH_INTERVAL)
st.rerun()  # Reruns entire script
```

**State Management:**
- This app is stateless (no `st.session_state`)
- Each refresh fetches fresh data
- If adding user settings, use `st.session_state` to persist across reruns

**Layout Patterns:**
- `st.columns()` for side-by-side metrics
- `st.metric()` for numeric displays with deltas
- `st.plotly_chart()` for interactive visualizations
- `st.error()` / `st.success()` for alert status

## Development Workflow

1. **Make code changes** in `app.py`
2. **Save the file** - Streamlit auto-detects changes
3. **Click "Rerun"** in browser (or refresh happens automatically)
4. **Test data fetching** by checking browser console and Streamlit terminal output
5. **Validate alerts** by temporarily lowering thresholds to trigger alerts

## Important Disclaimers to Preserve

This is a **decision-support tool**, not a trading system:
- Never add automated trade execution
- Always maintain human-in-the-loop design
- Include disclaimers when adding new features
- Data is for monitoring and learning only

When making commits related to financial functionality, include the standard co-author line:
```
Co-Authored-By: Warp <agent@warp.dev>
```
