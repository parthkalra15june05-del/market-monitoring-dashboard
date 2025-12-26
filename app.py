"""
Market Monitoring Dashboard - Streamlit Application

Real-time monitoring of NIFTY 50 and USD/INR with technical analysis and alerts.
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import time

from config.settings import (
    INSTRUMENTS,
    REFRESH_INTERVAL,
    CHART_HISTORY_PERIOD
)
from utils.logger import setup_logger
from utils.data_fetch import get_market_data, fetch_historical_data_with_retry
from analytics.indicators import analyze_instrument
from analytics.alerts import evaluate_all_alerts, get_alert_summary, format_alert_message
from visualization.charts import (
    create_price_chart,
    create_rsi_chart,
    create_volatility_chart,
    create_comprehensive_chart
)

# Setup logger
logger = setup_logger(__name__)

# Page configuration
st.set_page_config(
    page_title="Market Monitoring Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .alert-critical {
        background-color: #ffebee;
        padding: 10px;
        border-left: 5px solid #f44336;
        margin: 5px 0;
    }
    .alert-warning {
        background-color: #fff3e0;
        padding: 10px;
        border-left: 5px solid #ff9800;
        margin: 5px 0;
    }
    .alert-info {
        background-color: #e3f2fd;
        padding: 10px;
        border-left: 5px solid #2196f3;
        margin: 5px 0;
    }
    .stMetric {
        background-color: #f8f9fa;
        padding: 15px;
        border-radius: 8px;
    }
    </style>
""", unsafe_allow_html=True)


def display_header():
    """Display dashboard header with title and last update time."""
    col1, col2 = st.columns([3, 1])

    with col1:
        st.title("📈 Market Monitoring Dashboard")
        st.markdown("Real-time monitoring with technical analysis and intelligent alerts")

    with col2:
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.metric("Last Update", current_time)


def display_market_overview(market_data_list, all_alerts):
    """Display high-level market overview with key metrics."""
    st.header("📊 Market Overview")

    # Create columns for each instrument
    cols = st.columns(len(market_data_list))

    for idx, market_data in enumerate(market_data_list):
        with cols[idx]:
            instrument = market_data.get("instrument", "Unknown")
            status = market_data.get("status", "unknown")

            if status == "success" or status == "cached":
                current_price = market_data.get("current_price", 0)
                change_percent = market_data.get("change_percent", 0)

                # Display metric with delta
                st.metric(
                    label=instrument,
                    value=f"₹{current_price:,.2f}" if "INR" in instrument else f"{current_price:,.2f}",
                    delta=f"{change_percent:+.2f}%"
                )

                # Show cached indicator
                if status == "cached":
                    st.caption("⚠️ Using cached data")
            else:
                st.error(f"{instrument}: Data unavailable")

    # Display alert summary
    if all_alerts:
        st.divider()
        alert_summary = get_alert_summary(all_alerts)

        cols = st.columns(4)
        with cols[0]:
            st.metric("Total Alerts", alert_summary["total"])
        with cols[1]:
            st.metric("Critical", alert_summary["critical"],
                     delta=None if alert_summary["critical"] == 0 else "🚨")
        with cols[2]:
            st.metric("Warning", alert_summary["warning"],
                     delta=None if alert_summary["warning"] == 0 else "⚠️")
        with cols[3]:
            st.metric("Info", alert_summary["info"])


def display_alerts(alerts):
    """Display all active alerts grouped by severity."""
    if not alerts:
        st.success("✅ No alerts at this time - all instruments within normal ranges")
        return

    st.header("🔔 Active Alerts")

    # Group alerts by severity
    critical_alerts = [a for a in alerts if a.severity == "critical"]
    warning_alerts = [a for a in alerts if a.severity == "warning"]
    info_alerts = [a for a in alerts if a.severity == "info"]

    # Display critical alerts
    if critical_alerts:
        st.subheader("🚨 Critical Alerts")
        for alert in critical_alerts:
            st.markdown(f'<div class="alert-critical">{format_alert_message(alert)}</div>',
                       unsafe_allow_html=True)

    # Display warning alerts
    if warning_alerts:
        st.subheader("⚠️ Warning Alerts")
        for alert in warning_alerts:
            st.markdown(f'<div class="alert-warning">{format_alert_message(alert)}</div>',
                       unsafe_allow_html=True)

    # Display info alerts
    if info_alerts:
        st.subheader("ℹ️ Info Alerts")
        for alert in info_alerts:
            st.markdown(f'<div class="alert-info">{format_alert_message(alert)}</div>',
                       unsafe_allow_html=True)


def display_technical_analysis(instrument, analysis):
    """Display detailed technical analysis for an instrument."""
    st.subheader(f"🔍 Technical Analysis: {instrument}")

    # Create tabs for different analysis views
    tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Moving Averages", "RSI", "Volatility"])

    with tab1:
        # Trend analysis
        trend_data = analysis.get("trend", {})
        trend = trend_data.get("trend", "unknown")

        col1, col2 = st.columns(2)

        with col1:
            trend_emoji = {"bullish": "📈", "bearish": "📉", "neutral": "➡️"}.get(trend, "❓")
            st.metric("Trend", f"{trend_emoji} {trend.capitalize()}")
            st.caption(trend_data.get("signal", "No signal available"))

        with col2:
            rsi = analysis.get("rsi")
            if rsi:
                rsi_status = "Overbought" if rsi >= 70 else "Oversold" if rsi <= 30 else "Neutral"
                st.metric("RSI Status", rsi_status, delta=f"{rsi:.1f}")
            else:
                st.metric("RSI Status", "N/A")

    with tab2:
        # Moving Averages
        ma_data = analysis.get("moving_averages", {})

        if ma_data:
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    f"MA{ma_data.get('ma_short_period', 5)}",
                    f"{ma_data.get('ma_short', 0):,.2f}"
                )

            with col2:
                st.metric(
                    f"MA{ma_data.get('ma_long_period', 20)}",
                    f"{ma_data.get('ma_long', 0):,.2f}"
                )

            with col3:
                current = ma_data.get('current_price', 0)
                ma_short = ma_data.get('ma_short', 0)
                position = "Above" if current > ma_short else "Below"
                st.metric("Price Position", position)
        else:
            st.info("Moving average data not available")

    with tab3:
        # RSI Analysis
        rsi = analysis.get("rsi")
        rsi_signal = analysis.get("rsi_signal", "No signal")

        if rsi:
            col1, col2 = st.columns(2)

            with col1:
                st.metric("RSI Value", f"{rsi:.2f}")

            with col2:
                # Color-code RSI status
                if rsi >= 70:
                    st.error(rsi_signal)
                elif rsi <= 30:
                    st.success(rsi_signal)
                else:
                    st.info(rsi_signal)

            # RSI gauge
            st.progress(rsi / 100)
        else:
            st.info("RSI data not available")

    with tab4:
        # Volatility Analysis
        vol_data = analysis.get("volatility", {})

        if vol_data:
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Current Volatility",
                    f"{vol_data.get('current_volatility', 0):.2f}%"
                )

            with col2:
                st.metric(
                    "Average Volatility",
                    f"{vol_data.get('average_volatility', 0):.2f}%"
                )

            with col3:
                vol_ratio = vol_data.get('volatility_ratio', 0)
                st.metric(
                    "Volatility Ratio",
                    f"{vol_ratio:.2f}x",
                    delta="High" if analysis.get('high_volatility') else "Normal"
                )

            if analysis.get('high_volatility'):
                st.warning("⚠️ Volatility is significantly above average!")
        else:
            st.info("Volatility data not available")


def display_charts(instrument, ticker, hist_df, analysis):
    """Display interactive charts for an instrument."""
    st.subheader(f"📊 Charts: {instrument}")

    if hist_df is None or hist_df.empty:
        st.error("Historical data not available for charting")
        return

    # Chart type selector
    chart_type = st.radio(
        "Select Chart Type",
        ["Comprehensive", "Price & Volume", "RSI", "Volatility"],
        horizontal=True,
        key=f"chart_type_{ticker}"
    )

    # Display selected chart
    if chart_type == "Comprehensive":
        fig = create_comprehensive_chart(hist_df, instrument, ticker, analysis)
    elif chart_type == "Price & Volume":
        fig = create_price_chart(hist_df, instrument, ticker, analysis)
    elif chart_type == "RSI":
        fig = create_rsi_chart(hist_df, instrument, ticker, analysis.get('rsi'))
    elif chart_type == "Volatility":
        fig = create_volatility_chart(hist_df, instrument, ticker)

    if fig:
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("Failed to generate chart")


def display_instrument_details(instrument, ticker, market_data, analysis, hist_df):
    """Display detailed view for a single instrument."""
    with st.expander(f"📌 {instrument} - Detailed Analysis", expanded=True):
        # Technical Analysis
        display_technical_analysis(instrument, analysis)

        st.divider()

        # Charts
        display_charts(instrument, ticker, hist_df, analysis)


def main():
    """Main application logic."""
    logger.info("Starting Market Monitoring Dashboard")

    # Display header
    display_header()

    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Settings")

        # Auto-refresh toggle
        auto_refresh = st.checkbox("Auto-refresh", value=False)

        if auto_refresh:
            refresh_interval = st.slider(
                "Refresh Interval (seconds)",
                min_value=30,
                max_value=300,
                value=REFRESH_INTERVAL,
                step=30
            )
            st.info(f"Dashboard will refresh every {refresh_interval} seconds")

        st.divider()

        # Manual refresh button
        if st.button("🔄 Refresh Now", use_container_width=True):
            st.rerun()

        st.divider()

        # Monitored instruments
        st.subheader("📊 Monitored Instruments")
        for name, ticker in INSTRUMENTS.items():
            st.text(f"• {name} ({ticker})")

        st.divider()

        # System info
        st.caption(f"Chart History: {CHART_HISTORY_PERIOD}")
        st.caption(f"Version: 1.0.0")

    # Main content area
    try:
        # Fetch data for all instruments
        market_data_list = []
        analysis_list = []
        hist_data_list = []
        all_alerts = []

        progress_bar = st.progress(0)
        status_text = st.empty()

        total_instruments = len(INSTRUMENTS)

        for idx, (instrument, ticker) in enumerate(INSTRUMENTS.items()):
            # Update progress
            progress = (idx + 1) / total_instruments
            progress_bar.progress(progress)
            status_text.text(f"Fetching data for {instrument}...")

            # Fetch market data
            market_data = get_market_data(ticker, instrument)
            market_data_list.append(market_data)

            # Fetch historical data
            hist_df = fetch_historical_data_with_retry(ticker, CHART_HISTORY_PERIOD)
            hist_data_list.append(hist_df)

            # Perform analysis
            if hist_df is not None and not hist_df.empty:
                analysis = analyze_instrument(hist_df, ticker)
                analysis_list.append(analysis)

                # Evaluate alerts
                alerts = evaluate_all_alerts(market_data, analysis)
                all_alerts.extend(alerts)
            else:
                analysis_list.append({})
                logger.warning(f"Skipping analysis for {instrument} - no historical data")

        # Clear progress indicators
        progress_bar.empty()
        status_text.empty()

        # Display market overview
        display_market_overview(market_data_list, all_alerts)

        st.divider()

        # Display alerts
        display_alerts(all_alerts)

        st.divider()

        # Display detailed analysis for each instrument
        st.header("📈 Detailed Analysis")

        for idx, (instrument, ticker) in enumerate(INSTRUMENTS.items()):
            display_instrument_details(
                instrument,
                ticker,
                market_data_list[idx],
                analysis_list[idx],
                hist_data_list[idx]
            )

        # Auto-refresh logic
        if auto_refresh:
            time.sleep(refresh_interval)
            st.rerun()

    except Exception as e:
        logger.error(f"Error in main application: {e}")
        st.error(f"An error occurred: {str(e)}")
        st.info("Please try refreshing the dashboard")


if __name__ == "__main__":
    main()