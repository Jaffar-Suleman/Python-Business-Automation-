# Fyers Index Algo Trader - Python Edition

A comprehensive Python-based algorithmic trading web application for Indian index options (NIFTY 50, BANK NIFTY, FIN NIFTY) using Streamlit and FYERS API.

## Features

### 📊 Core Features

1. **Index Selection Buttons** - Quick access to NIFTY 50, BANK NIFTY, and FIN NIFTY with UP/DOWN presets
2. **Live Option Chain** - Real-time option chain with 10 calls and 10 puts around ATM strike
3. **Candlestick Charts** - Interactive Plotly charts with multiple timeframes (1m, 3m, 5m, 15m, 1h, 1d)
4. **Order Management** - Buy/Sell execution with Market and Limit orders
5. **Paper Trading** - Simulate trades without real money
6. **Dashboard** - Track positions, trades, P&L, and error logs
7. **Risk Management** - Daily loss limits, max trades per index, position sizing
8. **Algo Trading (Optional)** - Automated strategies (Breakout, Momentum, Time-based)

### 🎨 Technical Features

- **Real-time Data** - Live index prices and option quotes from FYERS
- **Session State** - Persistent application state with caching
- **Error Handling** - Comprehensive error logging and user feedback
- **Responsive UI** - Works on desktop and tablet screens
- **Dark Theme** - Optimized for extended trading sessions

## Tech Stack

- **Python 3.10+**
- **Streamlit** - Web framework
- **Plotly** - Interactive charts
- **Pandas & NumPy** - Data processing
- **FYERS API v3** - Broker integration
- **Requests** - HTTP client
- **PyTZ** - Timezone handling

## Installation

### 1. Clone or Setup Project

```bash
cd "c:\Users\MsTechCare\OneDrive\Desktop\Suleman\my Algo"
```

### 2. Create Virtual Environment (Optional)

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

### 1. FYERS API Credentials

Edit `config.py` to add your FYERS credentials:

```python
# In modules/fyers_auth.py
auth = FyersAuth()
auth.set_credentials(
    api_id="YOUR_API_ID",
    api_secret="YOUR_API_SECRET",
    auth_code="YOUR_AUTH_CODE"
)
```

### 2. Risk Management Settings

Modify `config.py` to set your trading parameters:

```python
RISK_MANAGEMENT = {
    "max_loss_per_day": 5000,      # Maximum daily loss in INR
    "max_trades_per_index": 10,     # Max trades per index
    "max_position_size": 5,         # Max lots per position
    "default_stop_loss_points": 100,
    "default_target_points": 200
}
```

### 3. Paper Trading vs Live Trading

By default, the app runs in **Paper Trading Mode** (simulated trades).

To enable live trading:

```python
# In settings section of app
st.session_state.paper_trading = False  # Enable live trading
```

## Running the Application

### Start Streamlit App

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

### Command Line Options

```bash
# Run with specific port
streamlit run app.py --server.port 8502

# Run in headless mode
streamlit run app.py --server.headless true

# Run with custom config
streamlit run app.py --config .streamlit/config.toml
```

## Project Structure

```
my Algo/
├── app.py                      # Main Streamlit application
├── config.py                   # Configuration and constants
├── utils.py                    # Utility functions and helpers
├── requirements.txt            # Python dependencies
├── README.md                   # This file
│
├── modules/
│   ├── __init__.py            # Package initialization
│   ├── fyers_auth.py          # FYERS API authentication
│   ├── option_chain.py        # Option chain management
│   ├── charts.py              # Candlestick chart functions
│   └── orders.py              # Order management
│
└── .streamlit/
    └── config.toml            # Streamlit configuration
```

## How to Use

### 1. Launch Application

```bash
streamlit run app.py
```

### 2. Select Index

Click one of the index buttons at the top:
- **[NIFTY +100] / [NIFTY -100]**
- **[BANKNIFTY +200] / [BANKNIFTY -200]**
- **[FINNIFTY +100] / [FINNIFTY -100]**

### 3. View Option Chain

Once index is selected, the option chain loads automatically showing:
- **Left side**: CALL options
- **Middle**: Strike prices (🔵 = ATM)
- **Right side**: PUT options

Click any strike to view the candlestick chart.

### 4. Analyze Candlestick Chart

Select timeframe from dropdown:
- 1m, 3m, 5m, 15m, 1h, 1d

Chart features:
- Candlestick visualization
- Volume bars
- Optional EMA indicators
- Support/Resistance levels

### 5. Place Order

Click **🟢 BUY** or **🔴 SELL** below the chart.

Fill order details:
- Order Type (MARKET / LIMIT)
- Quantity (in lots)
- Price (for limit orders)
- Stop Loss (in points)
- Target (in points)
- Trailing Stop Loss (optional)

Click **Place Order** to execute.

### 6. Monitor Dashboard

Track your trading in the Dashboard section:
- **Positions**: Current open positions and P&L
- **Trade History**: All executed trades
- **P&L**: Day's profit and loss
- **Error Logs**: System messages and errors

## API Integration

### FYERS API Endpoints Used

```
GET  /api/v3/quotes              - Live quotes
GET  /api/v3/option-chain        - Option chain data
GET  /api/v3/history             - Historical candles
POST /api/v3/orders/place        - Place order
GET  /api/v3/positions           - Get positions
GET  /api/v3/orders              - Get order list
```

### Authentication Flow

1. Request authorization code
2. Exchange code for access token
3. Use token for all subsequent API requests
4. Refresh token when expired

## Risk Management

The app implements several risk management features:

### Daily Loss Limit
- Auto-disables trading when daily loss exceeds limit
- Prevents further losses beyond threshold

### Position Sizing
- Maximum lot per position
- Maximum concurrent positions per index
- Maximum total trades per day

### Stop Loss & Target
- Mandatory stop loss for all orders
- Auto square-off at 3:20 PM IST
- Trailing stop loss option

## Algo Trading (Optional)

Enable Algo mode in Settings to use automated strategies:

### Breakout Strategy
- Breaks above resistance levels
- Auto entry and exit
- Preset profit targets

### Momentum Strategy
- Trades on momentum indicators
- EMA and volume-based signals
- Trend following

### Time-based Strategy
- Trades at specific times
- Pre-market and closing bell trades
- News event trading

## Session State Management

The app maintains state across Streamlit reruns:

```python
st.session_state.selected_index      # Currently selected index
st.session_state.selected_strike     # Selected strike price
st.session_state.selected_direction  # UP or DOWN
st.session_state.option_chain        # Cached option chain data
st.session_state.open_positions      # Current positions
st.session_state.trade_history       # All executed trades
st.session_state.error_logs          # Error messages
```

## Data Caching

- **Option Chain**: Cached for 60 seconds
- **Candlestick Data**: Cached for 30 seconds
- **API Responses**: Smart caching to reduce API calls

## Logging

All activities are logged to `trader.log`:

```
2024-01-25 14:30:45 - INFO - Live order placed: {'symbol': 'NIFTY25000CE', ...}
2024-01-25 14:31:12 - ERROR - Failed to get option chain: Connection timeout
```

## Troubleshooting

### Common Issues

#### "Market is closed" error
- Markets are open 9:15 AM - 3:30 PM IST on weekdays

#### FYERS API authentication fails
- Verify API ID and Secret in config.py
- Check internet connection
- Regenerate authorization code

#### Charts not loading
- Ensure historical data available
- Check data range (max 1 year lookback)
- Verify symbol format

#### Orders not executing
- Check paper trading mode status
- Verify market hours
- Check risk management limits

## Limitations & Notes

⚠️ **Important Disclaimer**

- **Educational Purpose Only**: This app is for learning and personal use
- **Not for Commercial Use**: Do not use for public trading services
- **Risk Acknowledgment**: Trading derivatives involves high risk
- **No Guaranteed Returns**: Past performance ≠ Future results
- **Limited Support**: WebSocket limitations with Streamlit
- **API Rate Limiting**: FYERS API has rate limits

## Performance Tips

1. **Close Multiple Streamlit Tabs**: Reduces API calls
2. **Use Paper Trading**: Faster execution without broker communication
3. **Cache Historical Data**: Reuse previous candle data
4. **Minimize Refreshes**: Update only when necessary
5. **Monitor API Usage**: Track FYERS API rate limits

## Future Enhancements

- [ ] WebSocket integration for real-time updates
- [ ] Advanced charting (TradingView integration)
- [ ] Machine learning predictions
- [ ] Strategy backtesting engine
- [ ] Multi-account management
- [ ] Mobile-friendly responsive design
- [ ] Notification system (Email, SMS, Telegram)
- [ ] Advanced Greeks calculator
- [ ] Option spread strategies
- [ ] Portfolio analytics

## Support & Contribution

For issues, questions, or contributions:

1. Check error logs (Dashboard → Error Logs)
2. Review FYERS API documentation
3. Test in paper trading mode first
4. Enable logging for debugging

## License

Personal use only - Non-commercial license

## Disclaimer

**IMPORTANT**: Trading in derivatives and options involves substantial risk. This application is provided for educational purposes only. The developer assumes no liability for trading losses. Trade only with capital you can afford to lose. Always use proper risk management and stop losses.

---

**Last Updated**: January 2024
**Version**: 1.0.0
**Status**: Production Ready (with paper trading)
