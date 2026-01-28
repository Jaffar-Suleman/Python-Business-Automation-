"""
Candlestick charts using Plotly
"""

import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import logging
from config import TIMEFRAMES
from utils import add_error_log
from modules.fyers_auth import FyersAPIClient

logger = logging.getLogger(__name__)


class CandleChartManager:
    """Manage candlestick chart data and visualization"""
    
    def __init__(self, client: FyersAPIClient = None):
        self.client = client
        self.current_data = None
        self.current_symbol = None
        self.current_timeframe = "5"  # Default 5 minutes
    
    def fetch_candles(self, symbol, timeframe="5", days_back=5):
        """
        Fetch candlestick data from FYERS
        
        Args:
            symbol: FYERS symbol code
            timeframe: Timeframe in minutes (1, 3, 5, 15, 60, 1440)
            days_back: Number of days of historical data
        
        Returns:
            pd.DataFrame: Candle data or None
        """
        try:
            if not self.client:
                logger.warning("Client not initialized")
                return None
            
            # Calculate date range
            to_date = datetime.now().strftime("%Y-%m-%d")
            from_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
            
            # Fetch from FYERS API
            candles = self.client.get_historical_candles(
                symbol, timeframe, from_date, to_date
            )
            
            if not candles:
                logger.warning(f"No candles received for {symbol}")
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(candles)
            
            # Rename columns if needed (depends on FYERS API response format)
            # Assuming FYERS returns: [timestamp, open, high, low, close, volume]
            if len(df.columns) == 6:
                df.columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
            
            # Convert timestamp to datetime
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
            
            # Convert price columns to float
            for col in ['open', 'high', 'low', 'close']:
                df[col] = df[col].astype(float)
            
            df['volume'] = df['volume'].astype(int)
            
            # Sort by timestamp
            df = df.sort_values('timestamp').reset_index(drop=True)
            
            self.current_data = df
            self.current_symbol = symbol
            self.current_timeframe = timeframe
            
            logger.info(f"Fetched {len(df)} candles for {symbol}")
            return df
        
        except Exception as e:
            error_msg = f"Error fetching candles for {symbol}: {str(e)}"
            add_error_log(error_msg)
            return None
    
    def create_candlestick_chart(self, df=None, show_volume=True, show_ema=False):
        """
        Create interactive candlestick chart
        
        Args:
            df: Candle dataframe (uses current_data if None)
            show_volume: Include volume bars
            show_ema: Include EMA lines
        
        Returns:
            plotly.graph_objects.Figure: Chart figure
        """
        try:
            if df is None:
                df = self.current_data
            
            if df is None or df.empty:
                logger.warning("No data available for chart")
                return None
            
            # Create figure with secondary y-axis for volume
            fig = go.Figure()
            
            # Add candlesticks
            fig.add_trace(go.Candlestick(
                x=df['timestamp'],
                open=df['open'],
                high=df['high'],
                low=df['low'],
                close=df['close'],
                name='Price',
                yaxis='y1'
            ))
            
            # Add volume bars
            if show_volume:
                colors = ['red' if df['close'].iloc[i] < df['open'].iloc[i] else 'green'
                         for i in range(len(df))]
                
                fig.add_trace(go.Bar(
                    x=df['timestamp'],
                    y=df['volume'],
                    name='Volume',
                    yaxis='y2',
                    marker_color=colors,
                    opacity=0.3
                ))
            
            # Add EMA if requested
            if show_ema:
                ema_12 = df['close'].ewm(span=12).mean()
                ema_26 = df['close'].ewm(span=26).mean()
                
                fig.add_trace(go.Scatter(
                    x=df['timestamp'],
                    y=ema_12,
                    name='EMA 12',
                    line=dict(color='orange', width=1),
                    yaxis='y1'
                ))
                
                fig.add_trace(go.Scatter(
                    x=df['timestamp'],
                    y=ema_26,
                    name='EMA 26',
                    line=dict(color='purple', width=1),
                    yaxis='y1'
                ))
            
            # Update layout
            fig.update_layout(
                title=f"Candlestick Chart - {self.current_symbol}",
                yaxis_title="Price (INR)",
                xaxis_title="Time",
                xaxis_rangeslider_visible=False,
                height=600,
                template="plotly_dark",
                hovermode='x unified'
            )
            
            # Add secondary y-axis for volume
            if show_volume:
                fig.update_layout(
                    yaxis2=dict(
                        title="Volume",
                        overlaying="y",
                        side="right"
                    )
                )
            
            return fig
        
        except Exception as e:
            error_msg = f"Error creating chart: {str(e)}"
            add_error_log(error_msg)
            return None
    
    def get_chart_summary(self, df=None):
        """
        Get chart summary statistics
        
        Args:
            df: Candle dataframe (uses current_data if None)
        
        Returns:
            dict: Summary statistics
        """
        if df is None:
            df = self.current_data
        
        if df is None or df.empty:
            return {}
        
        current_price = df['close'].iloc[-1]
        open_price = df['open'].iloc[0]
        high = df['high'].max()
        low = df['low'].min()
        avg_volume = df['volume'].mean()
        
        change = current_price - open_price
        change_percent = (change / open_price * 100) if open_price != 0 else 0
        
        return {
            'current_price': current_price,
            'open_price': open_price,
            'high': high,
            'low': low,
            'change': change,
            'change_percent': change_percent,
            'avg_volume': avg_volume,
            'total_volume': df['volume'].sum()
        }
    
    def calculate_support_resistance(self, df=None, lookback=20):
        """
        Calculate support and resistance levels
        
        Args:
            df: Candle dataframe (uses current_data if None)
            lookback: Number of candles to analyze
        
        Returns:
            dict: Support and resistance levels
        """
        if df is None:
            df = self.current_data
        
        if df is None or len(df) < lookback:
            return {'support': None, 'resistance': None}
        
        recent = df.tail(lookback)
        
        support = recent['low'].min()
        resistance = recent['high'].max()
        
        return {
            'support': support,
            'resistance': resistance,
            'pivot': (support + resistance) / 2
        }
    
    def calculate_vwap(self, df=None):
        """
        Calculate Volume Weighted Average Price
        
        Args:
            df: Candle dataframe (uses current_data if None)
        
        Returns:
            pd.Series: VWAP values
        """
        if df is None:
            df = self.current_data
        
        if df is None:
            return None
        
        df_copy = df.copy()
        
        # Typical Price = (High + Low + Close) / 3
        df_copy['typical_price'] = (
            (df_copy['high'] + df_copy['low'] + df_copy['close']) / 3
        )
        
        # Cumulative TP * Volume
        df_copy['tp_volume'] = df_copy['typical_price'] * df_copy['volume']
        
        # VWAP = Cumulative (TP * Volume) / Cumulative Volume
        df_copy['vwap'] = (
            df_copy['tp_volume'].cumsum() / df_copy['volume'].cumsum()
        )
        
        return df_copy['vwap']
    
    def add_vwap_to_chart(self, fig, df=None):
        """
        Add VWAP to existing chart
        
        Args:
            fig: Plotly figure
            df: Candle dataframe (uses current_data if None)
        
        Returns:
            plotly.graph_objects.Figure: Updated figure
        """
        if df is None:
            df = self.current_data
        
        if df is None:
            return fig
        
        vwap = self.calculate_vwap(df)
        
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=vwap,
            name='VWAP',
            line=dict(color='blue', width=2),
            yaxis='y1'
        ))
        
        return fig
    
    def detect_patterns(self, df=None):
        """
        Detect basic candlestick patterns
        
        Args:
            df: Candle dataframe (uses current_data if None)
        
        Returns:
            list: List of detected patterns
        """
        if df is None:
            df = self.current_data
        
        if df is None or len(df) < 2:
            return []
        
        patterns = []
        last_two = df.tail(2)
        
        # Hammer pattern (long lower wick, small body)
        if len(last_two) == 2:
            body = abs(last_two['close'].iloc[-1] - last_two['open'].iloc[-1])
            lower_wick = last_two['open'].iloc[-1] - last_two['low'].iloc[-1]
            
            if lower_wick > body * 2:
                patterns.append("Hammer")
            
            # Doji pattern (open close very similar)
            if body < (last_two['high'].iloc[-1] - last_two['low'].iloc[-1]) * 0.1:
                patterns.append("Doji")
        
        return patterns
