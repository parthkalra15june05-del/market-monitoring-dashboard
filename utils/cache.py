"""
SQLite-based caching system for market data.

Provides fallback data when API calls fail and reduces API load.
"""

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any
import pandas as pd

from config.settings import CACHE_DB_PATH, CACHE_MAX_AGE_HOURS
from .logger import setup_logger

logger = setup_logger(__name__)


class CacheManager:
    """Manages SQLite cache for market data."""
    
    def __init__(self, db_path: str = CACHE_DB_PATH):
        """
        Initialize cache manager and create database if needed.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._ensure_db_exists()
    
    def _ensure_db_exists(self):
        """Create database and tables if they don't exist."""
        # Create data directory if needed
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create market_data table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS market_data (
                ticker TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                current_price REAL NOT NULL,
                previous_close REAL NOT NULL,
                change_percent REAL NOT NULL,
                PRIMARY KEY (ticker, timestamp)
            )
        """)
        
        # Create historical_data table for chart data
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS historical_data (
                ticker TEXT NOT NULL,
                date TEXT NOT NULL,
                open REAL,
                high REAL,
                low REAL,
                close REAL,
                volume INTEGER,
                PRIMARY KEY (ticker, date)
            )
        """)
        
        conn.commit()
        conn.close()
        logger.info(f"Cache database initialized at {self.db_path}")
    
    def save_data(self, ticker: str, data: Dict[str, Any]):
        """
        Save market data to cache.
        
        Args:
            ticker: Instrument ticker symbol
            data: Dictionary with current_price, previous_close, change_percent
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            timestamp = datetime.now().isoformat()
            
            cursor.execute("""
                INSERT OR REPLACE INTO market_data 
                (ticker, timestamp, current_price, previous_close, change_percent)
                VALUES (?, ?, ?, ?, ?)
            """, (
                ticker,
                timestamp,
                data["current_price"],
                data["previous_close"],
                data["change_percent"]
            ))
            
            conn.commit()
            conn.close()
            logger.debug(f"Cached data for {ticker}")
        except Exception as e:
            logger.error(f"Failed to cache data for {ticker}: {e}")
    
    def get_last_known(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve most recent cached data for a ticker.
        
        Args:
            ticker: Instrument ticker symbol
        
        Returns:
            Dictionary with cached data or None if not found/too old
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT timestamp, current_price, previous_close, change_percent
                FROM market_data
                WHERE ticker = ?
                ORDER BY timestamp DESC
                LIMIT 1
            """, (ticker,))
            
            row = cursor.fetchone()
            conn.close()
            
            if not row:
                logger.debug(f"No cached data for {ticker}")
                return None
            
            # Check if data is too old
            timestamp = datetime.fromisoformat(row[0])
            age = datetime.now() - timestamp

            if age > timedelta(hours=CACHE_MAX_AGE_HOURS):
                logger.warning(f"Cached data for {ticker} is {age.total_seconds() / 3600:.1f}h old (max: {CACHE_MAX_AGE_HOURS}h)")
                return None
            
            logger.info(f"Retrieved cached data for {ticker} from {timestamp}")
            return {
                "current_price": row[1],
                "previous_close": row[2],
                "change_percent": row[3],
                "cached": True,
                "cache_timestamp": timestamp.isoformat()
            }
        
        except Exception as e:
            logger.error(f"Failed to retrieve cached data for {ticker}: {e}")
            return None
    
    def save_historical_data(self, ticker: str, df: pd.DataFrame):
        """
        Save historical OHLCV data for charts.
        
        Args:
            ticker: Instrument ticker symbol
            df: DataFrame with OHLCV data (index should be dates)
        """
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Prepare data for insertion
            df_reset = df.reset_index()
            df_reset['ticker'] = ticker
            df_reset['date'] = df_reset['Date'].dt.strftime('%Y-%m-%d')
            
            # Select relevant columns
            df_to_save = df_reset[['ticker', 'date', 'Open', 'High', 'Low', 'Close', 'Volume']]
            df_to_save.columns = ['ticker', 'date', 'open', 'high', 'low', 'close', 'volume']
            
            # Save to database
            df_to_save.to_sql('historical_data', conn, if_exists='replace', index=False)
            
            conn.close()
            logger.debug(f"Cached {len(df)} historical records for {ticker}")
        except Exception as e:
            logger.error(f"Failed to cache historical data for {ticker}: {e}")
    
    def get_historical_data(self, ticker: str) -> Optional[pd.DataFrame]:
        """
        Retrieve cached historical data for charts.
        
        Args:
            ticker: Instrument ticker symbol
        
        Returns:
            DataFrame with historical OHLCV data or None
        """
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = """
                SELECT date, open, high, low, close, volume
                FROM historical_data
                WHERE ticker = ?
                ORDER BY date ASC
            """
            
            df = pd.read_sql_query(query, conn, parse_dates=['date'])
            conn.close()
            
            if df.empty:
                return None
            
            df.set_index('date', inplace=True)
            logger.debug(f"Retrieved {len(df)} cached historical records for {ticker}")
            return df
        
        except Exception as e:
            logger.error(f"Failed to retrieve cached historical data for {ticker}: {e}")
            return None
