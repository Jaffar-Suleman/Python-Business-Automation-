"""
Fyers Index Algo Trader - Main Streamlit App
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import logging
from config import INDICES, TIMEFRAMES, PAPER_TRADING_ENABLED
from utils import initialize_session_state, is_market_open, get_time_to_market_close
from modules.fyers_auth import FyersAuth, FyersAPIClient, initialize_fyers, get_fyers_client
from modules.option_chain import OptionChain, OptionChainDisplay
from modules.charts import CandleChartManager
from modules.orders import OrderManager, OrderDisplayManager

# Configure page
st.set_page_config(
    page_title="Fyers Index Algo Trader",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize session state
initialize_session_state()


def display_disclaimer():
    """Display trading disclaimer"""
    st.warning(
        "⚠️ **DISCLAIMER**: Trading in derivatives involves significant risk. "
        "This app is for educational and personal use only. Not for commercial purposes. "
        "Past performance is not indicative of future results. Trade only with money you can afford to lose."
    )


def display_market_status():
    """Display market status and time"""
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        market_open = is_market_open()
        status = "🟢 OPEN" if market_open else "🔴 CLOSED"
        st.metric("Market Status", status)
    
    with col2:
        if market_open:
            time_left = get_time_to_market_close()
            hours = time_left.seconds // 3600
            minutes = (time_left.seconds % 3600) // 60
            st.metric("Time to Close", f"{hours}h {minutes}m")
        else:
            st.metric("Market Status", "Next: 09:15 AM IST")
    
    with col3:
        current_time = datetime.now().strftime("%H:%M:%S")
        st.metric("Current Time", current_time)


def get_index_current_price(fyers_code):
    """
    Fetch current price for an index
    
    Args:
        fyers_code: FYERS index code
    
    Returns:
        dict: Price data or None
    """
    try:
        # Try to get from Fyers API if available
        fyers_client = get_fyers_client()
        if fyers_client:
            quote_data = fyers_client.get_quote(fyers_code)
            if quote_data and 'ltp' in quote_data:
                return {
                    'price': quote_data.get('ltp', 0),
                    'change': quote_data.get('ch', 0),
                    'change_percent': quote_data.get('chp', 0)
                }
    except Exception as e:
        logger.warning(f"Error fetching price for {fyers_code}: {str(e)}")
    
    # Return None if unable to fetch from API
    return None


def display_index_buttons():
    """Display index buttons at the top"""
    st.markdown("### 📊 INDEX SELECTION")
    
    # Create three columns for three indices
    col1, col2, col3 = st.columns(3)
    
    indices_data = [
        ("NIFTY 50", "NIFTY50-INDEX"),
        ("BANK NIFTY", "BANKNIFTY-INDEX"),
        ("FIN NIFTY", "FINNIFTY-INDEX")
    ]
    
    selected_data = {}
    
    for col, (index_name, fyers_code) in zip([col1, col2, col3], indices_data):
        with col:
            st.markdown(f"**{index_name}**")
            
            # Fetch and display current index price
            price_data = get_index_current_price(fyers_code)
            
            if price_data:
                price = price_data['price']
                change = price_data['change']
                change_pct = price_data['change_percent']
                
                # Color based on change
                color = "🟢" if change >= 0 else "🔴"
                st.metric(
                    "Current Price",
                    f"₹{price:.2f}",
                    delta=f"{change:.2f} ({change_pct:.2f}%)",
                )
            else:
                st.metric("Current Price", "N/A", delta="0.00 (0.00%)")
            
            # Create button row
            sub_col1, sub_col2, sub_col3 = st.columns([1, 1.5, 1])
            
            with sub_col1:
                if st.button(f"⬆️ +100", key=f"{index_name}_up"):
                    st.session_state.selected_index = index_name
                    st.session_state.selected_direction = "UP"
                    st.session_state.preset_points = 100
                    st.rerun()
            
            with sub_col2:
                st.empty()  # Spacer
            
            with sub_col3:
                if st.button(f"⬇️ -100", key=f"{index_name}_down"):
                    st.session_state.selected_index = index_name
                    st.session_state.selected_direction = "DOWN"
                    st.session_state.preset_points = 100
                    st.rerun()
            
            st.markdown("---")
    
    # Display selected index
    if st.session_state.selected_index:
        st.success(
            f"Selected: **{st.session_state.selected_index}** - "
            f"Direction: **{st.session_state.selected_direction}**"
        )


def display_option_chain_section():
    """Display option chain section"""
    st.markdown("### 📋 OPTION CHAIN")
    
    if not st.session_state.selected_index:
        st.info("Select an index using buttons above")
        return
    
    # Placeholder for live index price
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        index_price = st.number_input(
            "Index Price",
            value=25000.0,
            step=10.0,
            key="index_price"
        )
    
    with col2:
        expiry_date = st.text_input(
            "Expiry Date",
            value="25JAN24",
            key="expiry_date"
        )
    
    with col3:
        if st.button("Refresh Option Chain", key="refresh_chain"):
            st.session_state.refresh_chain = True
    
    # Display option chain
    if index_price:
        # Create sample option chain data
        option_chain = create_sample_option_chain(index_price)
        
        # Display using interactive table
        st.markdown("#### CALLS | STRIKE | PUTS")
        
        selected_strike = display_chain_table(option_chain)
        
        if selected_strike:
            st.session_state.selected_strike = selected_strike
            st.session_state.selected_symbol = f"SAMPLE-SYMBOL-{selected_strike}"
            st.success(f"Selected Strike: **{selected_strike}**")


def create_sample_option_chain(index_price):
    """Create sample option chain data"""
    strikes = []
    atm = round(index_price / 100) * 100
    
    for i in range(-10, 11):
        strike = atm + (i * 100)
        strikes.append({
            'Strike': strike,
            'Call_Symbol': f'NIFTY{strike}CE',
            'Call_LTP': max(0, index_price - strike) + 50,
            'Call_Change': 10,
            'Call_Change%': 2.5,
            'Call_Volume': 1000000,
            'Call_OI': 5000000,
            'Put_Symbol': f'NIFTY{strike}PE',
            'Put_LTP': max(0, strike - index_price) + 50,
            'Put_Change': -10,
            'Put_Change%': -2.5,
            'Put_Volume': 1200000,
            'Put_OI': 5500000,
        })
    
    return pd.DataFrame(strikes)


def display_chain_table(chain_df):
    """Display option chain table"""
    if chain_df is None or chain_df.empty:
        st.warning("No option chain data available")
        return None
    
    # Create columns
    cols = st.columns([1, 1.5, 0.8, 0.8, 0.8, 1, 1.5, 0.8, 0.8, 0.8, 1])
    
    # Header
    headers = ["CALL", "LTP", "Chg", "Vol", "OI", "STRIKE", "LTP", "Chg", "Vol", "OI", "PUT"]
    for col, header in zip(cols, headers):
        with col:
            st.write(f"**{header}**")
    
    st.divider()
    
    selected_strike = None
    atm_strike = round(chain_df['Strike'].mean())
    
    # Display rows
    for idx, row in chain_df.iterrows():
        cols = st.columns([1, 1.5, 0.8, 0.8, 0.8, 1, 1.5, 0.8, 0.8, 0.8, 1])
        
        with cols[0]:
            st.caption(row['Call_Symbol'][:8])
        with cols[1]:
            color = "🟢" if row['Call_Change'] >= 0 else "🔴"
            st.write(f"{color} {row['Call_LTP']:.2f}")
        with cols[2]:
            st.caption(f"{row['Call_Change']:.1f}")
        with cols[3]:
            st.caption(f"{row['Call_Volume']/1000:.0f}K")
        with cols[4]:
            st.caption(f"{row['Call_OI']/100000:.1f}L")
        
        with cols[5]:
            is_atm = row['Strike'] == atm_strike
            badge = "🔵" if is_atm else "⚪"
            if st.button(
                f"{badge} {int(row['Strike'])}",
                key=f"strike_{idx}",
                use_container_width=True
            ):
                selected_strike = row['Strike']
        
        with cols[6]:
            color = "🟢" if row['Put_Change'] >= 0 else "🔴"
            st.write(f"{color} {row['Put_LTP']:.2f}")
        with cols[7]:
            st.caption(f"{row['Put_Change']:.1f}")
        with cols[8]:
            st.caption(f"{row['Put_Volume']/1000:.0f}K")
        with cols[9]:
            st.caption(f"{row['Put_OI']/100000:.1f}L")
        with cols[10]:
            st.caption(row['Put_Symbol'][:8])
    
    return selected_strike


def display_chart_section():
    """Display candlestick chart section"""
    st.markdown("### 📈 CANDLESTICK CHART")
    
    if not st.session_state.selected_strike:
        st.info("Select a strike from option chain above")
        return
    
    # Timeframe selector
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        timeframe = st.selectbox(
            "Timeframe",
            options=list(TIMEFRAMES.keys()),
            key="timeframe"
        )
    
    with col2:
        show_volume = st.checkbox("Show Volume", value=True)
    
    with col3:
        show_ema = st.checkbox("Show EMA", value=False)
    
    # Create sample chart data
    import numpy as np
    dates = pd.date_range(end=datetime.now(), periods=50, freq='5T')
    
    base_price = 500
    candles = {
        'timestamp': dates,
        'open': base_price + np.cumsum(np.random.randn(50) * 5),
        'high': base_price + np.cumsum(np.random.randn(50) * 5) + 10,
        'low': base_price + np.cumsum(np.random.randn(50) * 5) - 10,
        'close': base_price + np.cumsum(np.random.randn(50) * 5),
        'volume': np.random.randint(100000, 500000, 50)
    }
    
    df_candles = pd.DataFrame(candles)
    
    # Create chart
    import plotly.graph_objects as go
    
    fig = go.Figure()
    
    fig.add_trace(go.Candlestick(
        x=df_candles['timestamp'],
        open=df_candles['open'],
        high=df_candles['high'],
        low=df_candles['low'],
        close=df_candles['close'],
        name='Price'
    ))
    
    if show_volume:
        colors = ['red' if df_candles['close'].iloc[i] < df_candles['open'].iloc[i] else 'green'
                 for i in range(len(df_candles))]
        fig.add_trace(go.Bar(
            x=df_candles['timestamp'],
            y=df_candles['volume'],
            name='Volume',
            yaxis='y2',
            marker_color=colors,
            opacity=0.3
        ))
    
    fig.update_layout(
        title=f"Chart - Strike: {st.session_state.selected_strike} | TF: {timeframe}",
        yaxis_title="Price (INR)",
        xaxis_title="Time",
        xaxis_rangeslider_visible=False,
        height=600,
        template="plotly_dark",
        hovermode='x unified',
        yaxis2=dict(title="Volume", overlaying="y", side="right") if show_volume else None
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Chart statistics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Current Price", f"₹{df_candles['close'].iloc[-1]:.2f}")
    with col2:
        change = df_candles['close'].iloc[-1] - df_candles['open'].iloc[0]
        st.metric("Change", f"₹{change:.2f}", delta=f"{change/df_candles['open'].iloc[0]*100:.2f}%")
    with col3:
        st.metric("High", f"₹{df_candles['high'].max():.2f}")
    with col4:
        st.metric("Low", f"₹{df_candles['low'].min():.2f}")


def display_order_section():
    """Display buy/sell order section"""
    st.markdown("### 🛒 ORDER ENTRY")
    
    if not st.session_state.selected_strike:
        st.info("Select a strike to place orders")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🟢 BUY", key="buy_btn", use_container_width=True):
            st.session_state.order_side = "BUY"
            st.session_state.show_order_form = True
    
    with col2:
        if st.button("🔴 SELL", key="sell_btn", use_container_width=True):
            st.session_state.order_side = "SELL"
            st.session_state.show_order_form = True
    
    # Order form
    if st.session_state.get("show_order_form", False):
        st.markdown(f"#### {st.session_state.order_side} ORDER")
        
        col1, col2 = st.columns(2)
        
        with col1:
            order_type = st.radio("Order Type", ["MARKET", "LIMIT"])
            quantity = st.number_input("Quantity (lots)", min_value=1, step=1)
        
        with col2:
            if order_type == "LIMIT":
                price = st.number_input("Limit Price", min_value=0.0, step=0.05)
            else:
                price = st.number_input("Current Price", min_value=0.0, step=0.05)
        
        col1, col2 = st.columns(2)
        with col1:
            stop_loss = st.number_input("Stop Loss Points", min_value=0.0, step=1.0)
        
        with col2:
            target = st.number_input("Target Points", min_value=0.0, step=1.0)
        
        trailing_sl = st.checkbox("Enable Trailing Stop Loss")
        
        paper_trade = st.session_state.get("paper_trading", True)
        if paper_trade:
            st.info("📝 Paper Trading Mode Active")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Place Order", key="place_order"):
                st.success(
                    f"✅ {st.session_state.order_side} Order placed!\n"
                    f"Strike: {st.session_state.selected_strike}, Qty: {quantity}, Price: ₹{price}"
                )
        
        with col2:
            if st.button("Cancel", key="cancel_order"):
                st.session_state.show_order_form = False
                st.rerun()


def display_dashboard_section():
    """Display dashboard with positions and trades"""
    st.markdown("### 📊 DASHBOARD")
    
    tab1, tab2, tab3, tab4 = st.tabs(["Positions", "Trade History", "P&L", "Error Logs"])
    
    with tab1:
        st.markdown("#### Open Positions")
        sample_positions = pd.DataFrame({
            'Symbol': ['NIFTY25000CE', 'BANKNIFTY45000PE'],
            'Qty': [1, 1],
            'Entry Price': [150, 200],
            'Current Price': [160, 190],
            'P&L': ['+₹1,000', '-₹1,000'],
            'P&L %': ['+6.67%', '-5.00%']
        })
        st.dataframe(sample_positions, use_container_width=True, hide_index=True)
    
    with tab2:
        st.markdown("#### Trade History")
        sample_trades = pd.DataFrame({
            'Order ID': ['ORD-001', 'ORD-002'],
            'Symbol': ['NIFTY25000CE', 'BANKNIFTY45000PE'],
            'Side': ['BUY', 'SELL'],
            'Qty': [1, 1],
            'Price': [150, 200],
            'Time': ['09:45 AM', '10:15 AM'],
            'Status': ['EXECUTED', 'EXECUTED']
        })
        st.dataframe(sample_trades, use_container_width=True, hide_index=True)
    
    with tab3:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Day P&L", "₹0", "+0%")
        with col2:
            st.metric("Win Rate", "0%", "0/0 trades")
        with col3:
            st.metric("Max Loss", "₹-5,000", "-5%")
    
    with tab4:
        st.markdown("#### Error Logs")
        if st.session_state.get("error_logs"):
            error_df = pd.DataFrame(st.session_state.error_logs)
            st.dataframe(error_df, use_container_width=True, hide_index=True)
        else:
            st.info("No errors logged")


def display_settings_section():
    """Display settings and configuration"""
    st.markdown("### ⚙️ SETTINGS")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.session_state.paper_trading = st.checkbox(
            "Paper Trading",
            value=st.session_state.get("paper_trading", True)
        )
    
    with col2:
        enable_algo = st.checkbox(
            "Enable Algo Trading",
            value=st.session_state.get("algo_enabled", False)
        )
    
    with col3:
        max_loss_per_day = st.number_input(
            "Max Loss/Day (₹)",
            value=5000,
            step=500
        )
    
    # Algo settings
    if enable_algo:
        st.markdown("#### Algo Configuration")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            algo_type = st.selectbox("Algo Type", ["Breakout", "Momentum", "Time-based"])
        
        with col2:
            auto_exit_time = st.time_input("Auto Square-off Time", value=None)
        
        with col3:
            max_trades = st.number_input("Max Trades/Day", value=10, step=1)


def main():
    """Main application"""
    # Header
    st.markdown("# 📈 Fyers Index Algo Trader")
    st.markdown("### Python Edition | Real-time Options Trading")
    
    display_disclaimer()
    
    st.divider()
    
    # Market status
    display_market_status()
    
    st.divider()
    
    # Index buttons
    display_index_buttons()
    
    st.divider()
    
    # Option chain
    display_option_chain_section()
    
    st.divider()
    
    # Chart
    display_chart_section()
    
    st.divider()
    
    # Order entry
    display_order_section()
    
    st.divider()
    
    # Dashboard
    display_dashboard_section()
    
    st.divider()
    
    # Settings
    with st.expander("⚙️ Settings & Configuration"):
        display_settings_section()
    
    st.divider()
    
    # Footer
    st.markdown(
        "---\n"
        "**Fyers Index Algo Trader** | "
        "Built with Streamlit & Plotly | "
        "For Personal Use Only"
    )


if __name__ == "__main__":
    main()
