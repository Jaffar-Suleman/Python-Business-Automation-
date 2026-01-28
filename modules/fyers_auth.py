"""
FYERS API Authentication and Session Management
"""

import requests
import streamlit as st
from datetime import datetime
import logging
from config import FYERS_API_BASE_URL, FYERS_AUTH_URL, API_RATE_LIMIT
from utils import add_error_log

logger = logging.getLogger(__name__)


class FyersAuth:
    """Handle FYERS API authentication"""
    
    def __init__(self):
        self.access_token = None
        self.user_id = None
        self.session_token = None
        self.token_expiry = None
    
    def set_credentials(self, api_id, api_secret, auth_code=None):
        """
        Set FYERS credentials
        
        Args:
            api_id: FYERS API ID
            api_secret: FYERS API Secret
            auth_code: Authorization code (if available)
        """
        self.api_id = api_id
        self.api_secret = api_secret
        self.auth_code = auth_code
    
    def get_auth_url(self):
        """
        Generate authorization URL
        
        Returns:
            Authorization URL for user login
        """
        # This would typically use OAuth 2.0 flow
        redirect_uri = "http://localhost:8501"  # Streamlit default
        auth_url = (
            f"{FYERS_AUTH_URL}?client_id={self.api_id}"
            f"&redirect_uri={redirect_uri}"
            f"&response_type=code&scope=full_access"
        )
        return auth_url
    
    def get_access_token(self, auth_code):
        """
        Exchange authorization code for access token
        
        Args:
            auth_code: Authorization code from callback
        
        Returns:
            bool: True if successful
        """
        try:
            payload = {
                "code": auth_code,
                "client_id": self.api_id,
                "secret_key": self.api_secret,
                "grant_type": "authorization_code",
                "scope": "full_access",
                "state": "sample_state"
            }
            
            response = requests.post(
                f"{FYERS_AUTH_URL}/token",
                json=payload,
                timeout=API_RATE_LIMIT["timeout_seconds"]
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access_token")
                self.user_id = data.get("user_id")
                self.session_token = data.get("session_token")
                logger.info(f"Access token obtained for user: {self.user_id}")
                return True
            else:
                error_msg = f"Failed to get access token: {response.text}"
                add_error_log(error_msg)
                return False
        
        except Exception as e:
            error_msg = f"Authentication error: {str(e)}"
            add_error_log(error_msg)
            return False
    
    def validate_token(self):
        """
        Validate if access token is still valid
        
        Returns:
            bool: True if token is valid
        """
        if not self.access_token:
            return False
        
        # Check expiry if available
        if self.token_expiry:
            return datetime.now() < self.token_expiry
        
        return True
    
    def refresh_token(self):
        """
        Refresh access token
        
        Returns:
            bool: True if refresh successful
        """
        try:
            payload = {
                "grant_type": "refresh_token",
                "refresh_token": self.refresh_token_value,
                "client_id": self.api_id,
                "secret_key": self.api_secret
            }
            
            response = requests.post(
                f"{FYERS_AUTH_URL}/token",
                json=payload,
                timeout=API_RATE_LIMIT["timeout_seconds"]
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access_token")
                logger.info("Access token refreshed successfully")
                return True
            else:
                error_msg = f"Token refresh failed: {response.text}"
                add_error_log(error_msg)
                return False
        
        except Exception as e:
            error_msg = f"Token refresh error: {str(e)}"
            add_error_log(error_msg)
            return False
    
    def get_headers(self):
        """Get authorization headers for API requests"""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
    
    def logout(self):
        """Logout and clear session"""
        try:
            headers = self.get_headers()
            response = requests.post(
                f"{FYERS_API_BASE_URL}/logout",
                headers=headers,
                timeout=API_RATE_LIMIT["timeout_seconds"]
            )
            
            self.access_token = None
            self.user_id = None
            logger.info("Logout successful")
            return True
        
        except Exception as e:
            logger.warning(f"Logout error: {str(e)}")
            return False


class FyersAPIClient:
    """FYERS API Client for making authenticated requests"""
    
    def __init__(self, auth: FyersAuth):
        self.auth = auth
    
    def get_quote(self, symbol):
        """
        Get live quote for a symbol
        
        Args:
            symbol: FYERS symbol code
        
        Returns:
            dict: Quote data or None
        """
        try:
            if not self.auth.validate_token():
                logger.warning("Token invalid, attempting refresh")
                self.auth.refresh_token()
            
            headers = self.auth.get_headers()
            payload = {"symbols": [symbol]}
            
            response = requests.get(
                f"{FYERS_API_BASE_URL}/quotes",
                json=payload,
                headers=headers,
                timeout=API_RATE_LIMIT["timeout_seconds"]
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("d", {}).get(symbol, {})
            else:
                add_error_log(f"Failed to get quote for {symbol}: {response.text}")
                return None
        
        except Exception as e:
            add_error_log(f"Quote fetch error for {symbol}: {str(e)}")
            return None
    
    def get_option_chain(self, index_code, expiry_date, strike_list=None):
        """
        Get option chain data
        
        Args:
            index_code: Index code (e.g., 'NIFTY50-INDEX')
            expiry_date: Expiry date in format 'DD-MMM-YY'
            strike_list: List of strikes to fetch
        
        Returns:
            dict: Option chain data or None
        """
        try:
            if not self.auth.validate_token():
                self.auth.refresh_token()
            
            headers = self.auth.get_headers()
            
            params = {
                "symbol": index_code,
                "expiry_date": expiry_date
            }
            
            if strike_list:
                params["strikes"] = strike_list
            
            response = requests.get(
                f"{FYERS_API_BASE_URL}/option-chain",
                params=params,
                headers=headers,
                timeout=API_RATE_LIMIT["timeout_seconds"]
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                add_error_log(f"Failed to get option chain: {response.text}")
                return None
        
        except Exception as e:
            add_error_log(f"Option chain fetch error: {str(e)}")
            return None
    
    def get_historical_candles(self, symbol, timeframe, from_date, to_date):
        """
        Get historical candlestick data
        
        Args:
            symbol: FYERS symbol code
            timeframe: Timeframe code (1, 3, 5, 15, 60, 1440)
            from_date: Start date in 'YYYY-MM-DD' format
            to_date: End date in 'YYYY-MM-DD' format
        
        Returns:
            list: Candlestick data or None
        """
        try:
            if not self.auth.validate_token():
                self.auth.refresh_token()
            
            headers = self.auth.get_headers()
            
            payload = {
                "symbol": symbol,
                "resolution": timeframe,
                "date_format": "0",
                "range_from": from_date,
                "range_to": to_date,
                "cont_flag": "1"
            }
            
            response = requests.get(
                f"{FYERS_API_BASE_URL}/history",
                json=payload,
                headers=headers,
                timeout=API_RATE_LIMIT["timeout_seconds"]
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("candles", [])
            else:
                add_error_log(f"Failed to get candles for {symbol}: {response.text}")
                return None
        
        except Exception as e:
            add_error_log(f"Candle fetch error for {symbol}: {str(e)}")
            return None
    
    def place_order(self, order_data):
        """
        Place a new order
        
        Args:
            order_data: Order details dict
        
        Returns:
            dict: Order response or None
        """
        try:
            if not self.auth.validate_token():
                self.auth.refresh_token()
            
            headers = self.auth.get_headers()
            
            response = requests.post(
                f"{FYERS_API_BASE_URL}/orders/place",
                json=order_data,
                headers=headers,
                timeout=API_RATE_LIMIT["timeout_seconds"]
            )
            
            if response.status_code in [200, 201]:
                logger.info(f"Order placed successfully: {order_data}")
                return response.json()
            else:
                error_msg = f"Order placement failed: {response.text}"
                add_error_log(error_msg)
                return None
        
        except Exception as e:
            error_msg = f"Order placement error: {str(e)}"
            add_error_log(error_msg)
            return None
    
    def get_positions(self):
        """
        Get current open positions
        
        Returns:
            list: List of positions or None
        """
        try:
            if not self.auth.validate_token():
                self.auth.refresh_token()
            
            headers = self.auth.get_headers()
            
            response = requests.get(
                f"{FYERS_API_BASE_URL}/positions",
                headers=headers,
                timeout=API_RATE_LIMIT["timeout_seconds"]
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("netPositions", [])
            else:
                add_error_log(f"Failed to get positions: {response.text}")
                return None
        
        except Exception as e:
            add_error_log(f"Positions fetch error: {str(e)}")
            return None
    
    def get_orders(self):
        """
        Get order list
        
        Returns:
            list: List of orders or None
        """
        try:
            if not self.auth.validate_token():
                self.auth.refresh_token()
            
            headers = self.auth.get_headers()
            
            response = requests.get(
                f"{FYERS_API_BASE_URL}/orders",
                headers=headers,
                timeout=API_RATE_LIMIT["timeout_seconds"]
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("orderBook", [])
            else:
                add_error_log(f"Failed to get orders: {response.text}")
                return None
        
        except Exception as e:
            add_error_log(f"Orders fetch error: {str(e)}")
            return None


# Global instance
fyers_auth = None
fyers_client = None


def initialize_fyers():
    """Initialize FYERS authentication"""
    global fyers_auth, fyers_client
    fyers_auth = FyersAuth()
    return fyers_auth


def get_fyers_client():
    """Get FYERS API client instance"""
    global fyers_client, fyers_auth
    if fyers_auth and fyers_client:
        return fyers_client
    return None
