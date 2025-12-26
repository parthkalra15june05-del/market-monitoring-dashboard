"""
Chart generation for market data visualization.

Creates interactive Plotly charts with price, volume, and technical indicators.
"""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Dict, Any, Optional

from config.settings import MA_SHORT_PERIOD, MA_LONG_PERIOD, RSI_PERIOD
from utils.logger import setup_logger

logger = setup_logger(__name__)


def create_price_chart(
        df: pd.DataFrame,
        instrument: str,
        ticker: str,
        analysis: Optional[Dict[str, Any]] = None
) -> Optional[go.Figure]:
    """
    Create interactive candlestick chart with volume and moving averages.

    Args:
        df: DataFrame with OHLCV data
        instrument: Human-readable instrument name
        ticker: Ticker symbol
        analysis: Optional analysis data from indicators.analyze_instrument()

    Returns:
        Plotly Figure object or None if creation fails
    """
    try:
        if df is None or df.empty:
            logger.warning(f"Empty DataFrame provided for {instrument} chart")
            return None

        logger.info(f"Creating price chart for {instrument} with {len(df)} data points")

        # Create subplots: price chart and volume chart
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.03,
            subplot_titles=(f'{instrument} Price', 'Volume'),
            row_heights=[0.7, 0.3]
        )

        # Add candlestick chart
        fig.add_trace(
            go.Candlestick(
                x=df.index,
                open=df['Open'],
                high=df['High'],
                low=df['Low'],
                close=df['Close'],
                name='Price',
                increasing_line_color='#26a69a',
                decreasing_line_color='#ef5350'
            ),
            row=1, col=1
        )

        # Add moving averages if analysis data is available
        if analysis and analysis.get("moving_averages"):
            ma_data = analysis["moving_averages"]

            # Calculate MAs for the entire DataFrame
            df['MA_Short'] = df['Close'].rolling(window=MA_SHORT_PERIOD).mean()
            df['MA_Long'] = df['Close'].rolling(window=MA_LONG_PERIOD).mean()

            # Add short-term MA
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df['MA_Short'],
                    mode='lines',
                    name=f'MA{MA_SHORT_PERIOD}',
                    line=dict(color='orange', width=1.5)
                ),
                row=1, col=1
            )

            # Add long-term MA
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df['MA_Long'],
                    mode='lines',
                    name=f'MA{MA_LONG_PERIOD}',
                    line=dict(color='blue', width=1.5)
                ),
                row=1, col=1
            )

        # Add volume bars
        colors = ['red' if df['Close'].iloc[i] < df['Open'].iloc[i] else 'green'
                  for i in range(len(df))]

        fig.add_trace(
            go.Bar(
                x=df.index,
                y=df['Volume'],
                name='Volume',
                marker_color=colors,
                showlegend=False
            ),
            row=2, col=1
        )

        # Update layout
        fig.update_layout(
            title=f'{instrument} ({ticker}) - Market Analysis',
            xaxis_title='Date',
            yaxis_title='Price',
            yaxis2_title='Volume',
            template='plotly_white',
            height=600,
            hovermode='x unified',
            xaxis_rangeslider_visible=False,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )

        # Format axes
        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')
        fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')

        logger.info(f"Successfully created price chart for {instrument}")
        return fig

    except Exception as e:
        logger.error(f"Error creating price chart for {instrument}: {e}")
        return None


def create_rsi_chart(
        df: pd.DataFrame,
        instrument: str,
        ticker: str,
        rsi_value: Optional[float] = None
) -> Optional[go.Figure]:
    """
    Create RSI indicator chart.

    Args:
        df: DataFrame with OHLCV data
        instrument: Human-readable instrument name
        ticker: Ticker symbol
        rsi_value: Current RSI value for annotation

    Returns:
        Plotly Figure object or None if creation fails
    """
    try:
        if df is None or df.empty:
            logger.warning(f"Empty DataFrame provided for {instrument} RSI chart")
            return None

        if len(df) < RSI_PERIOD + 1:
            logger.warning(f"Insufficient data for RSI chart: {len(df)} rows")
            return None

        logger.info(f"Creating RSI chart for {instrument}")

        # Calculate RSI for entire DataFrame
        delta = df['Close'].diff()
        gains = delta.where(delta > 0, 0)
        losses = -delta.where(delta < 0, 0)
        avg_gains = gains.rolling(window=RSI_PERIOD).mean()
        avg_losses = losses.rolling(window=RSI_PERIOD).mean()
        rs = avg_gains / avg_losses
        rsi = 100 - (100 / (1 + rs))

        # Create figure
        fig = go.Figure()

        # Add RSI line
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=rsi,
                mode='lines',
                name='RSI',
                line=dict(color='purple', width=2)
            )
        )

        # Add overbought line (70)
        fig.add_hline(
            y=70,
            line_dash="dash",
            line_color="red",
            annotation_text="Overbought (70)",
            annotation_position="right"
        )

        # Add oversold line (30)
        fig.add_hline(
            y=30,
            line_dash="dash",
            line_color="green",
            annotation_text="Oversold (30)",
            annotation_position="right"
        )

        # Add neutral line (50)
        fig.add_hline(
            y=50,
            line_dash="dot",
            line_color="gray",
            annotation_text="Neutral (50)",
            annotation_position="right"
        )

        # Update layout
        fig.update_layout(
            title=f'{instrument} - Relative Strength Index (RSI {RSI_PERIOD})',
            xaxis_title='Date',
            yaxis_title='RSI',
            template='plotly_white',
            height=300,
            hovermode='x unified',
            yaxis=dict(range=[0, 100])
        )

        # Format axes
        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')
        fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')

        logger.info(f"Successfully created RSI chart for {instrument}")
        return fig

    except Exception as e:
        logger.error(f"Error creating RSI chart for {instrument}: {e}")
        return None


def create_volatility_chart(
        df: pd.DataFrame,
        instrument: str,
        ticker: str,
        window: int = 10
) -> Optional[go.Figure]:
    """
    Create rolling volatility chart.

    Args:
        df: DataFrame with OHLCV data
        instrument: Human-readable instrument name
        ticker: Ticker symbol
        window: Rolling window for volatility calculation

    Returns:
        Plotly Figure object or None if creation fails
    """
    try:
        if df is None or df.empty:
            logger.warning(f"Empty DataFrame provided for {instrument} volatility chart")
            return None

        if len(df) < window + 1:
            logger.warning(f"Insufficient data for volatility chart: {len(df)} rows")
            return None

        logger.info(f"Creating volatility chart for {instrument}")

        # Calculate rolling volatility
        returns = df['Close'].pct_change()
        rolling_vol = returns.rolling(window=window).std() * 100  # Convert to percentage
        avg_vol = rolling_vol.mean()

        # Create figure
        fig = go.Figure()

        # Add volatility line
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=rolling_vol,
                mode='lines',
                name=f'{window}-day Volatility',
                line=dict(color='darkorange', width=2),
                fill='tozeroy',
                fillcolor='rgba(255, 140, 0, 0.2)'
            )
        )

        # Add average volatility line
        fig.add_hline(
            y=avg_vol,
            line_dash="dash",
            line_color="blue",
            annotation_text=f"Average ({avg_vol:.2f}%)",
            annotation_position="right"
        )

        # Update layout
        fig.update_layout(
            title=f'{instrument} - Rolling Volatility ({window}-day)',
            xaxis_title='Date',
            yaxis_title='Volatility (%)',
            template='plotly_white',
            height=300,
            hovermode='x unified'
        )

        # Format axes
        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')
        fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')

        logger.info(f"Successfully created volatility chart for {instrument}")
        return fig

    except Exception as e:
        logger.error(f"Error creating volatility chart for {instrument}: {e}")
        return None


def create_comprehensive_chart(
        df: pd.DataFrame,
        instrument: str,
        ticker: str,
        analysis: Dict[str, Any]
) -> Optional[go.Figure]:
    """
    Create comprehensive 3-panel chart with price, RSI, and volatility.

    Args:
        df: DataFrame with OHLCV data
        instrument: Human-readable instrument name
        ticker: Ticker symbol
        analysis: Analysis data from indicators.analyze_instrument()

    Returns:
        Plotly Figure object or None if creation fails
    """
    try:
        if df is None or df.empty:
            logger.warning(f"Empty DataFrame provided for {instrument} comprehensive chart")
            return None

        logger.info(f"Creating comprehensive chart for {instrument}")

        # Create subplots: price, RSI, volatility
        fig = make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.05,
            subplot_titles=(
                f'{instrument} Price & Moving Averages',
                'RSI (14)',
                'Volatility (10-day)'
            ),
            row_heights=[0.5, 0.25, 0.25]
        )

        # ===== PANEL 1: PRICE & MOVING AVERAGES =====
        fig.add_trace(
            go.Candlestick(
                x=df.index,
                open=df['Open'],
                high=df['High'],
                low=df['Low'],
                close=df['Close'],
                name='Price',
                increasing_line_color='#26a69a',
                decreasing_line_color='#ef5350'
            ),
            row=1, col=1
        )

        # Add moving averages
        if analysis.get("moving_averages"):
            df['MA_Short'] = df['Close'].rolling(window=MA_SHORT_PERIOD).mean()
            df['MA_Long'] = df['Close'].rolling(window=MA_LONG_PERIOD).mean()

            fig.add_trace(
                go.Scatter(
                    x=df.index, y=df['MA_Short'],
                    mode='lines', name=f'MA{MA_SHORT_PERIOD}',
                    line=dict(color='orange', width=1.5)
                ),
                row=1, col=1
            )

            fig.add_trace(
                go.Scatter(
                    x=df.index, y=df['MA_Long'],
                    mode='lines', name=f'MA{MA_LONG_PERIOD}',
                    line=dict(color='blue', width=1.5)
                ),
                row=1, col=1
            )

        # ===== PANEL 2: RSI =====
        if len(df) >= RSI_PERIOD + 1:
            delta = df['Close'].diff()
            gains = delta.where(delta > 0, 0)
            losses = -delta.where(delta < 0, 0)
            avg_gains = gains.rolling(window=RSI_PERIOD).mean()
            avg_losses = losses.rolling(window=RSI_PERIOD).mean()
            rs = avg_gains / avg_losses
            rsi = 100 - (100 / (1 + rs))

            fig.add_trace(
                go.Scatter(
                    x=df.index, y=rsi,
                    mode='lines', name='RSI',
                    line=dict(color='purple', width=2)
                ),
                row=2, col=1
            )

            # RSI reference lines
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
            fig.add_hline(y=50, line_dash="dot", line_color="gray", row=2, col=1)

        # ===== PANEL 3: VOLATILITY =====
        if len(df) >= 11:
            returns = df['Close'].pct_change()
            rolling_vol = returns.rolling(window=10).std() * 100

            fig.add_trace(
                go.Scatter(
                    x=df.index, y=rolling_vol,
                    mode='lines', name='Volatility',
                    line=dict(color='darkorange', width=2),
                    fill='tozeroy', fillcolor='rgba(255, 140, 0, 0.2)'
                ),
                row=3, col=1
            )

        # Update layout
        fig.update_layout(
            title=f'{instrument} ({ticker}) - Comprehensive Analysis',
            template='plotly_white',
            height=900,
            hovermode='x unified',
            xaxis_rangeslider_visible=False,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )

        # Format axes
        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')
        fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')

        # Set RSI y-axis range
        fig.update_yaxes(range=[0, 100], row=2, col=1)

        logger.info(f"Successfully created comprehensive chart for {instrument}")
        return fig

    except Exception as e:
        logger.error(f"Error creating comprehensive chart for {instrument}: {e}")
        return None