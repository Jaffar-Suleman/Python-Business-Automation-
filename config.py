"""
Configuration file for Fyers Index Algo Trader
"""

# FYERS API Configuration
FYERS_API_BASE_URL = "https://api-t2.fyers.in/api/v3"
FYERS_AUTH_URL = "https://api-t2.fyers.in/api/v3/auth"

# Index Configurations
INDICES = {
    "NIFTY 50": {
        "symbol": "NIFTY50",
        "fyers_code": "NIFTY50-INDEX",
        "lot_size": 65,
        "expiry": "current",
        "preset_points": [100, 200, 300]
    },
    "BANK NIFTY": {
        "symbol": "BANKNIFTY",
        "fyers_code": "BANKNIFTY-INDEX",
        "lot_size": 25,
        "expiry": "current",
        "preset_points": [200, 300, 400]
    },
    "FIN NIFTY": {
        "symbol": "FINNIFTY",
        "fyers_code": "FINNIFTY-INDEX",
        "lot_size": 40,
        "expiry": "current",
        "preset_points": [100, 150, 200]
    }
}

# Option Chain Configuration
OPTION_CHAIN_SIZE = 20  # 10 calls + 10 puts
OTM_STRIKES_COUNT = 10

# NSE Standard Strike Intervals
STRIKE_INTERVALS = {
    "NIFTY50": 100,
    "BANKNIFTY": 100,
    "FINNIFTY": 100
}

# Candlestick Chart Timeframes
TIMEFRAMES = {
    "1m": "1",
    "3m": "3",
    "5m": "5",
    "15m": "15",
    "1h": "60",
    "1d": "1440"
}

# Trading Configuration
TRADING_HOURS = {
    "market_open": "09:15",
    "market_close": "15:30",
    "auto_square_off_time": "15:20"  # 10 mins before close
}

# Risk Management
RISK_MANAGEMENT = {
    "max_loss_per_day": 5000,  # INR
    "max_trades_per_index": 10,
    "max_position_size": 5,  # lots
    "default_stop_loss_points": 100,
    "default_target_points": 200
}

# API Rate Limiting
API_RATE_LIMIT = {
    "requests_per_second": 5,
    "timeout_seconds": 30
}

# Display Settings
DISPLAY = {
    "decimal_places": 2,
    "volume_format": "abbreviated",  # "full" or "abbreviated"
    "chart_height": 600,
    "chart_width": "100%"
}

# Paper Trading
PAPER_TRADING_ENABLED = True
PAPER_TRADING_INITIAL_BALANCE = 100000

# Logging
LOG_LEVEL = "INFO"
LOG_FILE = "trader.log"

# Alerts
ENABLE_ALERTS = True
ALERT_SOUND_ENABLED = False
