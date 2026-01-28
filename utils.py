"""
Utility functions for Fyers Index Algo Trader
"""

import logging
import streamlit as st
from datetime import datetime, time
import pytz
from config import LOG_LEVEL, LOG_FILE, TRADING_HOURS

# Configure Logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def is_market_open():
    """Check if market is currently open (IST timezone)"""
    ist = pytz.timezone('Asia/Kolkata')
    current_time = datetime.now(ist).time()
    
    market_open = datetime.strptime(TRADING_HOURS["market_open"], "%H:%M").time()
    market_close = datetime.strptime(TRADING_HOURS["market_close"], "%H:%M").time()
    
    # Check if it's a weekday (Monday=0, Sunday=6)
    is_weekday = datetime.now(ist).weekday() < 5
    
    return is_weekday and market_open <= current_time <= market_close


def get_time_to_market_close():
    """Get time remaining until market close"""
    ist = pytz.timezone('Asia/Kolkata')
    current_time = datetime.now(ist)
    
    market_close = datetime.strptime(TRADING_HOURS["market_close"], "%H:%M").time()
    market_close_dt = datetime.combine(current_time.date(), market_close)
    
    time_left = market_close_dt - current_time
    return time_left


def format_currency(value):
    """Format value as Indian currency"""
    return f"₹ {value:,.2f}"


def format_change_percent(value):
    """Format change percentage with color indicator"""
    return f"{value:+.2f}%"


def format_volume(volume):
    """Format volume in abbreviated form"""
    if volume >= 1000000:
        return f"{volume/1000000:.1f}M"
    elif volume >= 1000:
        return f"{volume/1000:.1f}K"
    else:
        return str(int(volume))


def get_atm_strike(index_price, strike_interval):
    """Calculate ATM strike based on index price"""
    return round(index_price / strike_interval) * strike_interval


def get_strikes_around_atm(atm_strike, strike_interval, otm_count=10):
    """
    Generate strikes around ATM strike
    
    Args:
        atm_strike: At-the-money strike price
        strike_interval: Standard interval between strikes
        otm_count: Number of OTM strikes on each side
    
    Returns:
        List of strike prices
    """
    strikes = []
    for i in range(otm_count, 0, -1):
        strikes.append(atm_strike - (i * strike_interval))
    
    strikes.append(atm_strike)  # Add ATM
    
    for i in range(1, otm_count + 1):
        strikes.append(atm_strike + (i * strike_interval))
    
    return strikes


def calculate_breakeven(entry_price, premium_paid, trade_type="CALL"):
    """Calculate breakeven price for options"""
    if trade_type.upper() == "CALL":
        return entry_price + premium_paid
    else:  # PUT
        return entry_price - premium_paid


def log_trade(trade_data):
    """Log trade details for record keeping"""
    logger.info(f"Trade executed: {trade_data}")


def validate_order_inputs(quantity, stop_loss, target):
    """Validate order input parameters"""
    errors = []
    
    if quantity <= 0:
        errors.append("Quantity must be positive")
    
    if stop_loss <= 0:
        errors.append("Stop Loss must be positive")
    
    if target <= 0:
        errors.append("Target must be positive")
    
    if stop_loss >= target:
        errors.append("Stop Loss must be less than Target")
    
    return errors


def initialize_session_state():
    """Initialize session state variables"""
    if "selected_index" not in st.session_state:
        st.session_state.selected_index = "NIFTY 50"
    
    if "selected_direction" not in st.session_state:
        st.session_state.selected_direction = "UP"
    
    if "selected_strike" not in st.session_state:
        st.session_state.selected_strike = None
    
    if "option_chain" not in st.session_state:
        st.session_state.option_chain = None
    
    if "selected_timeframe" not in st.session_state:
        st.session_state.selected_timeframe = "5m"
    
    if "open_positions" not in st.session_state:
        st.session_state.open_positions = []
    
    if "trade_history" not in st.session_state:
        st.session_state.trade_history = []
    
    if "day_pnl" not in st.session_state:
        st.session_state.day_pnl = 0
    
    if "paper_trading" not in st.session_state:
        st.session_state.paper_trading = True
    
    if "algo_enabled" not in st.session_state:
        st.session_state.algo_enabled = False
    
    if "error_logs" not in st.session_state:
        st.session_state.error_logs = []


def add_error_log(error_message):
    """Add error to error logs"""
    if "error_logs" not in st.session_state:
        st.session_state.error_logs = []
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.session_state.error_logs.append({
        "timestamp": timestamp,
        "message": error_message
    })
    logger.error(error_message)


def get_expiry_date(index_name):
    """Get current expiry date for given index"""
    # This would typically fetch from FYERS API
    # For now, returning placeholder
    return "2024-01-25"  # Weekly expiry


def round_to_strike_interval(price, strike_interval):
    """Round price to nearest strike interval"""
    return round(price / strike_interval) * strike_interval
