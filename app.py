"""
Market Monitoring Dashboard
A real-time decision-support system for tracking financial instruments.

This application demonstrates:
1. Data fetching from public APIs (Yahoo Finance)
2. Rule-based alert logic (threshold-based monitoring)
3. Clean UI presentation with Streamlit

Author: AI Agent
Purpose: Educational - Learning financial system development
"""

import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# ============================================================================
# CONFIGURATION
# ============================================================================

# Define the financial instruments we're monitoring
# These are Yahoo Finance ticker symbols
INSTRUMENTS = {
    "NIFTY 50": "^NSEI",      # or "^NSEI.NS" if "^NSEI" fails
    "USD/INR": "USDINR=X"        # US Dollar to Indian Rupee exchange rate
}

# Define alert thresholds (percentage change that triggers alerts)
# Why these values?
# - NIFTY: 1% is significant for a major index (normal daily range: 0.3-0.5%)
# - USD/INR: 0.5% is significant for currency pairs (they're more stable)
THRESHOLDS = {
    "NIFTY 50": 1.0,   # 1% threshold for stock index
    "USD/INR": 0.5     # 0.5% threshold for currency
}

# Dashboard refresh interval (in seconds)
REFRESH_INTERVAL = 60  # Auto-refresh every 60 seconds


# ============================================================================
# DATA LAYER - Fetching Market Data
# ============================================================================

def fetch_market_data(ticker_symbol, instrument_name):
    """
    Fetches the latest market data for a given ticker symbol.
    
    How it works:
    1. Downloads recent price history (last 5 days to ensure we have data)
    2. Extracts the most recent closing price (current price)
    3. Extracts the previous day's closing price
    4. Calculates the percentage change
    
    Args:
        ticker_symbol (str): Yahoo Finance ticker (e.g., "^NSEI")
        instrument_name (str): Human-readable name (e.g., "NIFTY 50")
    
    Returns:
        dict: Contains current_price, previous_close, change_percent, status
        Returns None if data fetch fails
    """
    try:
        # Download historical data for the past 5 days
        # Why 5 days? To handle weekends/holidays when markets are closed
        ticker = yf.Ticker(ticker_symbol)
        hist = ticker.history(period="5d")
        
        # Check if we got valid data
        if hist.empty or len(hist) < 2:
            return None
        
        # Extract the latest closing price (most recent market price)
        current_price = hist['Close'].iloc[-1]
        
        # Extract the previous closing price (yesterday's close)
        previous_close = hist['Close'].iloc[-2]
        
        # Calculate percentage change: ((current - previous) / previous) * 100
        # This tells us how much the price moved as a percentage
        change_percent = ((current_price - previous_close) / previous_close) * 100
        
        # Return structured data
        return {
            "instrument": instrument_name,
            "current_price": current_price,
            "previous_close": previous_close,
            "change_percent": change_percent,
            "status": "success"
        }
    
    except Exception as e:
        # If anything goes wrong (network issues, invalid ticker, etc.)
        # Return error status so we can handle it gracefully in the UI
        return {
            "instrument": instrument_name,
            "status": "error",
            "error_message": str(e)
        }


# ============================================================================
# LOGIC LAYER - Rule-Based Alert System
# ============================================================================

def check_alert(change_percent, threshold):
    """
    Rule-based decision logic to determine if an alert should be triggered.
    
    The Logic:
    - If price moved UP more than threshold → Alert (unusual gain)
    - If price moved DOWN more than threshold → Alert (unusual drop)
    - Otherwise → No alert (normal market movement)
    
    This is transparent and explainable - no black-box ML here.
    
    Args:
        change_percent (float): How much the price changed (e.g., 1.5 means +1.5%)
        threshold (float): The boundary for triggering alerts (e.g., 1.0)
    
    Returns:
        dict: Contains alert status, message, and color for UI display
    """
    # Get the absolute value (magnitude) of change, ignoring direction
    abs_change = abs(change_percent)
    
    # Rule-based decision
    if abs_change > threshold:
        # Alert triggered! Something unusual is happening
        if change_percent > 0:
            message = f"🔴 ALERT: Unusual GAIN of {change_percent:.2f}%"
        else:
            message = f"🔴 ALERT: Unusual DROP of {change_percent:.2f}%"
        
        return {
            "alert": True,
            "message": message,
            "color": "red"
        }
    else:
        # Normal movement, no alert needed
        return {
            "alert": False,
            "message": f"✅ Normal movement: {change_percent:.2f}%",
            "color": "green"
        }


# ============================================================================
# VISUALIZATION - Chart Generation
# ============================================================================

def create_price_chart(ticker_symbol, instrument_name):
    """
    Creates an interactive line chart showing recent price trends.
    
    Why charts?
    - Visual trends are easier to understand than raw numbers
    - Helps identify patterns (uptrend, downtrend, volatility)
    - Makes the dashboard feel like a professional trading terminal
    
    Args:
        ticker_symbol (str): Yahoo Finance ticker
        instrument_name (str): Display name for the chart title
    
    Returns:
        plotly.graph_objects.Figure: Interactive chart object
    """
    try:
        # Fetch last 30 days of data for trend visualization
        ticker = yf.Ticker(ticker_symbol)
        hist = ticker.history(period="30d")
        
        if hist.empty:
            return None
        
        # Create a line chart using Plotly (interactive and modern)
        fig = go.Figure()
        
        # Add the closing price line
        fig.add_trace(go.Scatter(
            x=hist.index,
            y=hist['Close'],
            mode='lines',
            name='Close Price',
            line=dict(color='#1f77b4', width=2)
        ))
        
        # Customize the chart appearance
        fig.update_layout(
            title=f"{instrument_name} - Last 30 Days",
            xaxis_title="Date",
            yaxis_title="Price",
            template="plotly_white",
            hovermode='x unified',
            height=300
        )
        
        return fig
    
    except Exception as e:
        return None


# ============================================================================
# UI LAYER - Streamlit Dashboard
# ============================================================================

def main():
    """
    Main function that orchestrates the entire dashboard.
    
    Flow:
    1. Set up the page configuration and title
    2. Fetch data for all instruments
    3. Check alert conditions
    4. Display metrics, charts, and alerts
    5. Auto-refresh at specified intervals
    """
    
    # Configure the Streamlit page
    st.set_page_config(
        page_title="Market Monitoring Dashboard",
        page_icon="📊",
        layout="wide"  # Use full screen width for better data presentation
    )
    
    # Dashboard header
    st.title("📊 Real-Time Market Monitoring Dashboard")
    st.markdown("**Decision Support System** - Monitoring NIFTY 50 & USD/INR")
    st.markdown("---")
    
    # Display last update time (helps users know data is fresh)
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.caption(f"🕐 Last Updated: {current_time} | Auto-refreshing every {REFRESH_INTERVAL} seconds")
    
    # ========================================================================
    # MAIN MONITORING LOOP - Fetch and Display Data for Each Instrument
    # ========================================================================
    
    for instrument_name, ticker_symbol in INSTRUMENTS.items():
        # Create a visual separator for each instrument
        st.markdown(f"### {instrument_name}")
        
        # Fetch the latest market data
        data = fetch_market_data(ticker_symbol, instrument_name)
        
        # Handle data fetch errors gracefully
        if data is None or data["status"] == "error":
            st.error(f"❌ Failed to fetch data for {instrument_name}")
            if data and "error_message" in data:
                st.caption(f"Error: {data['error_message']}")
            continue
        
        # Extract data for easier access
        current_price = data["current_price"]
        previous_close = data["previous_close"]
        change_percent = data["change_percent"]
        
        # Get the threshold for this instrument
        threshold = THRESHOLDS[instrument_name]
        
        # Run the alert logic
        alert_result = check_alert(change_percent, threshold)
        
        # ====================================================================
        # Display Metrics in Columns (side-by-side layout)
        # ====================================================================
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Current Price",
                value=f"{current_price:.2f}",
                delta=None
            )
        
        with col2:
            st.metric(
                label="Previous Close",
                value=f"{previous_close:.2f}",
                delta=None
            )
        
        with col3:
            # Show the change with delta indicator (up/down arrow)
            st.metric(
                label="Change (%)",
                value=f"{change_percent:.2f}%",
                delta=f"{change_percent:.2f}%"
            )
        
        with col4:
            st.metric(
                label="Alert Threshold",
                value=f"±{threshold}%",
                delta=None
            )
        
        # ====================================================================
        # Display Alert Status
        # ====================================================================
        if alert_result["alert"]:
            # Alert triggered - show warning box
            st.error(alert_result["message"])
        else:
            # Normal conditions - show success message
            st.success(alert_result["message"])
        
        # ====================================================================
        # Display Price Trend Chart
        # ====================================================================
        chart = create_price_chart(ticker_symbol, instrument_name)
        if chart:
            st.plotly_chart(chart, use_container_width=True)
        else:
            st.warning("⚠️ Chart data unavailable")
        
        # Visual separator between instruments
        st.markdown("---")
    
    # ========================================================================
    # FOOTER - Important Information
    # ========================================================================
    st.markdown("### ℹ️ Important Information")
    st.info("""
    **This is a decision-support system for monitoring purposes only.**
    
    - ✅ Monitors real-time market data
    - ✅ Alerts on unusual price movements
    - ❌ Does NOT execute trades
    - ❌ Not financial advice
    
    **Human-in-the-loop design:** You make all decisions.
    """)
    
    # Auto-refresh mechanism
    # This tells Streamlit to automatically rerun the script
    st.markdown(f"🔄 Dashboard will auto-refresh in {REFRESH_INTERVAL} seconds...")
    import time
    time.sleep(REFRESH_INTERVAL)
    st.rerun()


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    # Run the main dashboard function
    main()
