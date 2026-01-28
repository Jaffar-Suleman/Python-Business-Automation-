"""
Order Management and Execution
"""

import pandas as pd
import streamlit as st
from datetime import datetime
import logging
from config import RISK_MANAGEMENT, PAPER_TRADING_ENABLED, TRADING_HOURS
from utils import add_error_log, is_market_open, log_trade
from modules.fyers_auth import FyersAPIClient

logger = logging.getLogger(__name__)


class OrderManager:
    """Manage order placement and execution"""
    
    def __init__(self, client: FyersAPIClient = None, use_paper_trading=True):
        self.client = client
        self.paper_trading = use_paper_trading
        self.orders = []
        self.positions = []
        self.paper_balance = RISK_MANAGEMENT.get("max_loss_per_day", 100000)
    
    def place_order(self, order_data):
        """
        Place a new order
        
        Args:
            order_data: Order details dict
                - symbol: FYERS symbol
                - side: BUY or SELL
                - qty: Quantity
                - type: MARKET or LIMIT
                - price: Limit price (if LIMIT order)
                - stop_loss: Stop loss price
                - target: Target price
        
        Returns:
            dict: Order response or None
        """
        try:
            # Validate order
            errors = self._validate_order(order_data)
            if errors:
                for error in errors:
                    add_error_log(error)
                return None
            
            # Check risk management limits
            if not self._check_risk_limits(order_data):
                error_msg = "Order rejected: Risk management limits exceeded"
                add_error_log(error_msg)
                return None
            
            # Check market hours
            if not is_market_open():
                error_msg = "Market is closed. Orders cannot be placed."
                add_error_log(error_msg)
                return None
            
            # Paper trading or live trading
            if self.paper_trading:
                return self._execute_paper_trade(order_data)
            else:
                return self._execute_live_order(order_data)
        
        except Exception as e:
            error_msg = f"Order placement error: {str(e)}"
            add_error_log(error_msg)
            return None
    
    def _validate_order(self, order_data):
        """Validate order parameters"""
        errors = []
        
        required_fields = ['symbol', 'side', 'qty', 'type']
        for field in required_fields:
            if field not in order_data or not order_data[field]:
                errors.append(f"Missing required field: {field}")
        
        if 'side' in order_data and order_data['side'] not in ['BUY', 'SELL']:
            errors.append("Side must be BUY or SELL")
        
        if 'type' in order_data and order_data['type'] not in ['MARKET', 'LIMIT']:
            errors.append("Type must be MARKET or LIMIT")
        
        if 'qty' in order_data and order_data['qty'] <= 0:
            errors.append("Quantity must be positive")
        
        if order_data.get('type') == 'LIMIT' and 'price' not in order_data:
            errors.append("Limit price required for LIMIT orders")
        
        return errors
    
    def _check_risk_limits(self, order_data):
        """Check if order respects risk management limits"""
        
        # Max position size check
        if order_data['qty'] > RISK_MANAGEMENT['max_position_size']:
            logger.warning(f"Order quantity exceeds max position size")
            return False
        
        # Max trades per index check
        symbol = order_data['symbol']
        index_trades = sum(1 for o in self.orders if symbol.startswith(o['symbol'].split('-')[0]))
        
        if index_trades >= RISK_MANAGEMENT['max_trades_per_index']:
            logger.warning(f"Max trades per index exceeded")
            return False
        
        return True
    
    def _execute_live_order(self, order_data):
        """Execute order via FYERS API"""
        try:
            if not self.client:
                add_error_log("FYERS client not initialized")
                return None
            
            # Prepare FYERS order format
            fyers_order = self._format_fyers_order(order_data)
            
            # Place order
            response = self.client.place_order(fyers_order)
            
            if response:
                order_data['order_id'] = response.get('order_id')
                order_data['timestamp'] = datetime.now()
                order_data['status'] = 'PENDING'
                
                self.orders.append(order_data)
                logger.info(f"Live order placed: {order_data}")
                
                return response
            else:
                return None
        
        except Exception as e:
            error_msg = f"Live order execution error: {str(e)}"
            add_error_log(error_msg)
            return None
    
    def _execute_paper_trade(self, order_data):
        """Execute paper trade (simulated)"""
        try:
            # Create paper trade record
            trade_record = {
                'order_id': f"PAPER-{len(self.orders)}",
                'symbol': order_data['symbol'],
                'side': order_data['side'],
                'qty': order_data['qty'],
                'type': order_data['type'],
                'price': order_data.get('price', 0),
                'timestamp': datetime.now(),
                'status': 'EXECUTED',
                'paper_trade': True
            }
            
            self.orders.append(trade_record)
            
            # Simulate balance update
            if order_data['side'] == 'BUY':
                cost = order_data['qty'] * order_data.get('price', 0)
                self.paper_balance -= cost
            else:
                proceeds = order_data['qty'] * order_data.get('price', 0)
                self.paper_balance += proceeds
            
            logger.info(f"Paper trade executed: {trade_record}")
            log_trade(trade_record)
            
            return trade_record
        
        except Exception as e:
            error_msg = f"Paper trade execution error: {str(e)}"
            add_error_log(error_msg)
            return None
    
    def _format_fyers_order(self, order_data):
        """Format order data for FYERS API"""
        return {
            "symbol": order_data['symbol'],
            "qty": int(order_data['qty']),
            "type": 1 if order_data['type'] == 'MARKET' else 2,  # 1=MARKET, 2=LIMIT
            "side": 1 if order_data['side'] == 'BUY' else -1,  # 1=BUY, -1=SELL
            "productType": "INTRADAY",
            "limitPrice": order_data.get('price', 0),
            "stopPrice": order_data.get('stop_loss', 0),
            "timeInForce": "DAY"
        }
    
    def get_positions(self):
        """Get current open positions"""
        try:
            if not self.client or self.paper_trading:
                return self._get_paper_positions()
            
            positions = self.client.get_positions()
            self.positions = positions or []
            return self.positions
        
        except Exception as e:
            error_msg = f"Error fetching positions: {str(e)}"
            add_error_log(error_msg)
            return []
    
    def _get_paper_positions(self):
        """Get paper trading positions"""
        positions = {}
        
        for order in self.orders:
            symbol = order['symbol']
            if symbol not in positions:
                positions[symbol] = {
                    'symbol': symbol,
                    'qty': 0,
                    'avg_price': 0,
                    'pnl': 0
                }
            
            if order['side'] == 'BUY':
                positions[symbol]['qty'] += order['qty']
            else:
                positions[symbol]['qty'] -= order['qty']
        
        return list(positions.values())
    
    def get_trades_history(self):
        """Get trade history"""
        return self.orders
    
    def calculate_daily_pnl(self):
        """Calculate daily P&L"""
        pnl = 0
        
        for order in self.orders:
            # Simple P&L calculation (would need actual entry/exit prices)
            if order.get('pnl'):
                pnl += order['pnl']
        
        return pnl
    
    def close_position(self, symbol):
        """Close position for a symbol"""
        try:
            positions = self.get_positions()
            position = next((p for p in positions if p['symbol'] == symbol), None)
            
            if not position or position['qty'] == 0:
                add_error_log(f"No open position for {symbol}")
                return None
            
            # Create closing order
            close_order = {
                'symbol': symbol,
                'side': 'SELL' if position['qty'] > 0 else 'BUY',
                'qty': abs(position['qty']),
                'type': 'MARKET'
            }
            
            return self.place_order(close_order)
        
        except Exception as e:
            error_msg = f"Error closing position: {str(e)}"
            add_error_log(error_msg)
            return None
    
    def set_stop_loss(self, order_id, stop_loss_price):
        """Update stop loss for an order"""
        try:
            order = next((o for o in self.orders if o.get('order_id') == order_id), None)
            
            if not order:
                add_error_log(f"Order {order_id} not found")
                return False
            
            order['stop_loss'] = stop_loss_price
            logger.info(f"Stop loss updated for {order_id}: {stop_loss_price}")
            return True
        
        except Exception as e:
            error_msg = f"Error setting stop loss: {str(e)}"
            add_error_log(error_msg)
            return False


class OrderDisplayManager:
    """Display order information in Streamlit"""
    
    @staticmethod
    def display_open_positions(positions):
        """Display open positions"""
        if not positions:
            st.info("No open positions")
            return
        
        pos_data = []
        for pos in positions:
            pos_data.append({
                'Symbol': pos['symbol'],
                'Quantity': int(pos['qty']),
                'Avg Price': f"{pos.get('avg_price', 0):.2f}",
                'Current Price': "N/A",
                'P&L': f"₹{pos.get('pnl', 0):.2f}",
                'P&L %': f"{pos.get('pnl_percent', 0):.2f}%"
            })
        
        df = pd.DataFrame(pos_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
    
    @staticmethod
    def display_trade_history(trades):
        """Display trade history"""
        if not trades:
            st.info("No trades executed")
            return
        
        trades_data = []
        for trade in trades:
            trades_data.append({
                'Order ID': trade.get('order_id', 'N/A'),
                'Symbol': trade['symbol'],
                'Side': trade['side'],
                'Qty': int(trade['qty']),
                'Price': f"{trade.get('price', 0):.2f}",
                'Time': trade.get('timestamp', 'N/A'),
                'Status': trade.get('status', 'N/A')
            })
        
        df = pd.DataFrame(trades_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
    
    @staticmethod
    def display_order_form():
        """Display order entry form"""
        col1, col2 = st.columns(2)
        
        with col1:
            order_type = st.radio("Order Type", ["MARKET", "LIMIT"])
            quantity = st.number_input("Quantity (lots)", min_value=1, step=1)
        
        with col2:
            if order_type == "LIMIT":
                price = st.number_input("Limit Price", min_value=0.0, step=0.05)
            else:
                price = None
        
        col1, col2 = st.columns(2)
        with col1:
            stop_loss = st.number_input("Stop Loss Points", min_value=0.0, step=1.0)
        
        with col2:
            target = st.number_input("Target Points", min_value=0.0, step=1.0)
        
        trailing_sl = st.checkbox("Enable Trailing Stop Loss")
        
        return {
            'order_type': order_type,
            'quantity': quantity,
            'price': price,
            'stop_loss': stop_loss,
            'target': target,
            'trailing_sl': trailing_sl
        }
