"""
Option Chain Management
"""

import pandas as pd
import streamlit as st
from datetime import datetime, timedelta
import logging
from config import (
    INDICES, OPTION_CHAIN_SIZE, OTM_STRIKES_COUNT, 
    STRIKE_INTERVALS, TRADING_HOURS
)
from utils import get_strikes_around_atm, add_error_log
from modules.fyers_auth import FyersAPIClient

logger = logging.getLogger(__name__)


class OptionChain:
    """Handle option chain data and operations"""
    
    def __init__(self, client: FyersAPIClient = None):
        self.client = client
        self.current_chain = None
        self.atm_strike = None
        self.strikes_list = []
    
    def get_index_price(self, index_symbol):
        """
        Fetch live index price from FYERS
        
        Args:
            index_symbol: Index name from config
        
        Returns:
            float: Current index price or None
        """
        try:
            if not self.client:
                logger.warning("Client not initialized")
                return None
            
            fyers_code = INDICES[index_symbol]["fyers_code"]
            quote = self.client.get_quote(fyers_code)
            
            if quote and "ltp" in quote:
                return float(quote["ltp"])
            
            logger.warning(f"Could not fetch price for {index_symbol}")
            return None
        
        except Exception as e:
            error_msg = f"Error fetching index price for {index_symbol}: {str(e)}"
            add_error_log(error_msg)
            return None
    
    def build_option_chain(self, index_symbol, index_price, expiry_date=None):
        """
        Build option chain with calls and puts
        
        Args:
            index_symbol: Index name (NIFTY 50, BANK NIFTY, FIN NIFTY)
            index_price: Current index price
            expiry_date: Expiry date (default: current weekly)
        
        Returns:
            pd.DataFrame: Option chain data or None
        """
        try:
            if not expiry_date:
                expiry_date = self._get_next_expiry()
            
            strike_interval = STRIKE_INTERVALS[INDICES[index_symbol]["symbol"]]
            atm_strike = round(index_price / strike_interval) * strike_interval
            
            self.atm_strike = atm_strike
            
            # Get strikes around ATM
            strikes = get_strikes_around_atm(
                atm_strike, 
                strike_interval, 
                OTM_STRIKES_COUNT
            )
            
            self.strikes_list = strikes
            
            # Build option chain dataframe
            chain_data = []
            
            index_code = INDICES[index_symbol]["fyers_code"]
            
            for strike in strikes:
                call_symbol = self._build_symbol(
                    index_symbol, strike, "CE", expiry_date
                )
                put_symbol = self._build_symbol(
                    index_symbol, strike, "PE", expiry_date
                )
                
                # Fetch call and put quotes
                call_quote = self.client.get_quote(call_symbol) if self.client else {}
                put_quote = self.client.get_quote(put_symbol) if self.client else {}
                
                chain_data.append({
                    'Strike': strike,
                    'Call_Symbol': call_symbol,
                    'Call_LTP': call_quote.get('ltp', 0),
                    'Call_Change': call_quote.get('chg', 0),
                    'Call_Change%': call_quote.get('chg_percent', 0),
                    'Call_Volume': call_quote.get('volume', 0),
                    'Call_OI': call_quote.get('oi', 0),
                    'Put_Symbol': put_symbol,
                    'Put_LTP': put_quote.get('ltp', 0),
                    'Put_Change': put_quote.get('chg', 0),
                    'Put_Change%': put_quote.get('chg_percent', 0),
                    'Put_Volume': put_quote.get('volume', 0),
                    'Put_OI': put_quote.get('oi', 0),
                })
            
            df = pd.DataFrame(chain_data)
            self.current_chain = df
            logger.info(f"Option chain built for {index_symbol} with {len(df)} strikes")
            return df
        
        except Exception as e:
            error_msg = f"Error building option chain: {str(e)}"
            add_error_log(error_msg)
            return None
    
    def _build_symbol(self, index_symbol, strike, option_type, expiry_date):
        """
        Build FYERS symbol code for option
        
        Args:
            index_symbol: Index name
            strike: Strike price
            option_type: 'CE' or 'PE'
            expiry_date: Expiry date
        
        Returns:
            str: FYERS symbol code
        """
        base_symbol = INDICES[index_symbol]["symbol"]
        
        # Format: NIFTY50-INDEX-25JAN24-24900-CE
        # This is an example format - actual format depends on FYERS convention
        formatted_strike = str(int(strike))
        expiry_formatted = expiry_date.upper()  # e.g., "25JAN24"
        
        symbol = f"{base_symbol}-{expiry_formatted}-{formatted_strike}-{option_type}"
        return symbol
    
    def _get_next_expiry(self):
        """
        Get next weekly expiry date
        
        Returns:
            str: Expiry date in format 'DDMONYY'
        """
        today = datetime.now()
        
        # Weekly expiry is Thursday
        days_until_thursday = (3 - today.weekday()) % 7
        if days_until_thursday == 0 and today.hour >= 15:
            # If today is Thursday after 3:30 PM, next expiry is next Thursday
            days_until_thursday = 7
        
        next_expiry = today + timedelta(days=days_until_thursday)
        
        # Format: 25JAN24
        return next_expiry.strftime("%d%b%y").upper()
    
    def get_atm_strike(self):
        """Get ATM strike price"""
        return self.atm_strike
    
    def get_chain_dataframe(self):
        """Get option chain as pandas DataFrame"""
        return self.current_chain
    
    def filter_chain_by_oi(self, min_oi=0):
        """
        Filter option chain by minimum open interest
        
        Args:
            min_oi: Minimum OI threshold
        
        Returns:
            pd.DataFrame: Filtered chain
        """
        if self.current_chain is None:
            return None
        
        df = self.current_chain.copy()
        
        # Filter both calls and puts by OI
        df = df[
            ((df['Call_OI'] >= min_oi) | (df['Call_OI'] == 0)) &
            ((df['Put_OI'] >= min_oi) | (df['Put_OI'] == 0))
        ]
        
        return df
    
    def get_option_greeks(self, symbol):
        """
        Get Greeks for an option (if available from API)
        
        Args:
            symbol: Option symbol
        
        Returns:
            dict: Greeks data
        """
        # This would require Greeks calculation or API support
        # Placeholder for future implementation
        return {
            'delta': 0,
            'gamma': 0,
            'theta': 0,
            'vega': 0,
            'iv': 0
        }
    
    def format_chain_for_display(self):
        """
        Format option chain for clean display
        
        Returns:
            pd.DataFrame: Formatted chain
        """
        if self.current_chain is None:
            return None
        
        df = self.current_chain.copy()
        
        # Format numeric columns
        for col in df.columns:
            if 'LTP' in col or 'Change' in col:
                df[col] = df[col].apply(lambda x: f"{x:.2f}")
            elif 'Volume' in col or 'OI' in col:
                df[col] = df[col].apply(
                    lambda x: f"{x/1000:.0f}K" if x >= 1000 else str(int(x))
                )
        
        return df
    
    @st.cache_data(ttl=60)
    def get_cached_chain(self, index_symbol, index_price):
        """
        Get cached option chain (refreshes every 60 seconds)
        
        Args:
            index_symbol: Index name
            index_price: Current index price
        
        Returns:
            pd.DataFrame: Option chain
        """
        return self.build_option_chain(index_symbol, index_price)


class OptionChainDisplay:
    """Display option chain in Streamlit"""
    
    @staticmethod
    def display_chain_table(chain_df, atm_strike, callback=None):
        """
        Display option chain as interactive table
        
        Args:
            chain_df: Option chain dataframe
            atm_strike: ATM strike price for highlighting
            callback: Callback function on row click
        """
        if chain_df is None or chain_df.empty:
            st.warning("No option chain data available")
            return None
        
        # Create columns for display
        cols = st.columns([1, 1.5, 1, 1, 1, 1, 1.5, 1, 1, 1, 1])
        
        with cols[0]:
            st.write("**CALL**")
        with cols[1]:
            st.write("**LTP**")
        with cols[2]:
            st.write("**Change**")
        with cols[3]:
            st.write("**Vol**")
        with cols[4]:
            st.write("**OI**")
        with cols[5]:
            st.write("**STRIKE**")
        with cols[6]:
            st.write("**LTP**")
        with cols[7]:
            st.write("**Change**")
        with cols[8]:
            st.write("**Vol**")
        with cols[9]:
            st.write("**OI**")
        with cols[10]:
            st.write("**PUT**")
        
        st.divider()
        
        selected_strike = None
        
        # Display each row
        for idx, row in chain_df.iterrows():
            strike = row['Strike']
            
            # Highlight ATM strike
            is_atm = strike == atm_strike
            
            cols = st.columns([1, 1.5, 1, 1, 1, 1, 1.5, 1, 1, 1, 1])
            
            with cols[0]:
                st.write(f"{row['Call_Symbol'][:10]}...")
            with cols[1]:
                color = "🟢" if row['Call_Change'] >= 0 else "🔴"
                st.write(f"{color} {row['Call_LTP']:.2f}")
            with cols[2]:
                st.write(f"{row['Call_Change']:.2f}")
            with cols[3]:
                st.write(f"{row['Call_Volume']/1000:.0f}K")
            with cols[4]:
                st.write(f"{row['Call_OI']/100000:.1f}L")
            
            with cols[5]:
                strike_color = "🔵" if is_atm else "⚪"
                if st.button(f"{strike_color} {int(strike)}", key=f"strike_{idx}"):
                    selected_strike = strike
            
            with cols[6]:
                color = "🟢" if row['Put_Change'] >= 0 else "🔴"
                st.write(f"{color} {row['Put_LTP']:.2f}")
            with cols[7]:
                st.write(f"{row['Put_Change']:.2f}")
            with cols[8]:
                st.write(f"{row['Put_Volume']/1000:.0f}K")
            with cols[9]:
                st.write(f"{row['Put_OI']/100000:.1f}L")
            with cols[10]:
                st.write(f"{row['Put_Symbol'][:10]}...")
        
        return selected_strike
    
    @staticmethod
    def display_chain_dataframe(chain_df):
        """Display option chain using st.dataframe"""
        if chain_df is None or chain_df.empty:
            st.warning("No option chain data available")
            return
        
        # Select relevant columns for display
        display_cols = [
            'Call_Symbol', 'Call_LTP', 'Call_Change%', 'Call_Volume', 'Call_OI',
            'Strike',
            'Put_LTP', 'Put_Change%', 'Put_Volume', 'Put_OI', 'Put_Symbol'
        ]
        
        display_df = chain_df[display_cols].copy()
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            height=600
        )
