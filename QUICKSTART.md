# Quick Start Guide - Fyers Index Algo Trader

## 5-Minute Setup

### Step 1: Install Dependencies

```bash
cd "c:\Users\MsTechCare\OneDrive\Desktop\Suleman\my Algo"
pip install -r requirements.txt
```

### Step 2: Run the App

```bash
streamlit run app.py
```

Your browser will open to `http://localhost:8501`

### Step 3: Start Trading (Paper Mode)

1. **Click an Index Button**
   - Select NIFTY 50, BANK NIFTY, or FIN NIFTY
   - Choose UP or DOWN direction

2. **Review Option Chain**
   - See 10 CALL options above ATM (blue dot)
   - See 10 PUT options below ATM
   - All prices and volumes are live

3. **Click a Strike**
   - Select any strike price from the middle column
   - Candlestick chart loads automatically

4. **Analyze Chart**
   - View price action on selected timeframe
   - Toggle volume bars and EMA
   - Support/resistance levels shown

5. **Place Order**
   - Click 🟢 BUY or 🔴 SELL
   - Enter quantity, stop loss, target
   - Click Place Order

6. **Monitor Dashboard**
   - View open positions
   - Check trade history
   - Monitor daily P&L

## Configuration

### FYERS API Setup

Before live trading, configure your FYERS credentials:

1. Open `modules/fyers_auth.py`
2. Add your API credentials:

```python
# Around line 300
fyers_auth = FyersAuth()
fyers_auth.set_credentials(
    api_id="YOUR_API_ID",
    api_secret="YOUR_API_SECRET"
)
```

### Risk Management

Edit `config.py` to set your limits:

```python
RISK_MANAGEMENT = {
    "max_loss_per_day": 5000,      # Stop trading if you lose ₹5000
    "max_trades_per_index": 10,    # Max 10 trades per index daily
    "max_position_size": 5,        # Max 5 lots per trade
}
```

## Paper Trading vs Live Trading

**Paper Trading** (Default):
- Simulated orders
- No real money spent
- Perfect for learning
- Instant execution

To switch to **Live Trading**:

1. Open app.py
2. Find Settings section
3. Toggle "Paper Trading" OFF
4. Verify FYERS credentials are configured

## Key Features Explained

### Index Buttons

```
[NIFTY +100] [NIFTY -100]
[BANKNIFTY +200] [BANKNIFTY -200]
[FINNIFTY +100] [FINNIFTY -100]
```

- **+100**: Trading call options (bullish setup)
- **-100**: Trading put options (bearish setup)
- Number = preset profit target in points

### Option Chain Table

```
CALL | Strike | PUT
━━━━━━━━━━━━━━━━━━━
LTP  |  25000 | LTP     ← Click strike to view chart
Chg  |  🔵    | Chg     ← 🔵 = ATM (at-the-money)
Vol  |        | Vol
OI   |        | OI
```

- **CALL**: Buy CALL if market goes up
- **PUT**: Buy PUT if market goes down
- **Vol**: Trading volume
- **OI**: Open Interest (liquidity)

### Candlestick Chart

- **Green candle**: Close > Open (bullish)
- **Red candle**: Close < Open (bearish)
- **Volume bars**: Trading activity
- **EMA**: Moving average (trend indicator)

### Order Form

```
Order Type: [MARKET] or [LIMIT]
Quantity: 1 lot
Price: ₹500 (for LIMIT orders)
Stop Loss: 50 points (auto-protection)
Target: 200 points (profit goal)
Trailing SL: ON/OFF (auto trailing stop)
```

## Dashboard Explained

### Positions Tab
- Current open trades
- Entry price vs current price
- Real-time P&L (profit/loss)
- P&L percentage

### Trade History Tab
- All executed trades
- Order ID and timestamp
- Entry and exit prices
- Trade status

### P&L Tab
- Daily profit/loss total
- Win rate (winning trades %)
- Maximum loss in a trade

### Error Logs Tab
- System messages
- Failed orders
- API errors
- Connection issues

## Common Tasks

### Task 1: Trade NIFTY Calls

1. Click **[NIFTY +100]**
2. Scroll to strikes with high volume (OI > 1L)
3. Click strike (e.g., 25000)
4. Check chart - if bullish, click 🟢 BUY
5. Set SL: 50 points, Target: 200 points
6. Place Order

### Task 2: Trade BANK NIFTY Puts

1. Click **[BANKNIFTY -200]**
2. Find strike with good volume
3. Click to view chart
4. If chart looks bearish, click 🔴 SELL
5. Set SL: 100 points, Target: 300 points
6. Place Order

### Task 3: Check Market Status

- Green dot = Market is OPEN
- Red dot = Market is CLOSED
- Market hours: 9:15 AM - 3:30 PM IST
- Auto square-off at 3:20 PM

### Task 4: Enable Algo Trading

1. Expand "Settings" at bottom
2. Check "Enable Algo Trading"
3. Select strategy: Breakout / Momentum / Time-based
4. Set auto square-off time
5. Algo will trade automatically

## Keyboard Shortcuts

```
Ctrl+C      Stop the app
R           Refresh option chain
F5          Refresh page
F12         Open developer tools
```

## Tips & Tricks

### ✅ Do's

- ✅ Always use stop loss
- ✅ Start with paper trading
- ✅ Trade during market hours
- ✅ Monitor P&L regularly
- ✅ Use risk management limits

### ❌ Don'ts

- ❌ Don't trade without stop loss
- ❌ Don't risk more than 2% per trade
- ❌ Don't trade near market close
- ❌ Don't hold overnight
- ❌ Don't ignore risk warnings

## Troubleshooting

### Issue: "Market is closed"
**Solution**: Markets open 9:15 AM IST weekdays only

### Issue: App crashes on chart
**Solution**: 
- Clear browser cache
- Try different timeframe
- Restart Streamlit: `Ctrl+C` then `streamlit run app.py`

### Issue: Orders not executing
**Solution**:
- Check market hours
- Verify paper trading mode
- Check error logs (Dashboard)

### Issue: Chart shows no data
**Solution**:
- Select valid strike price
- Check if historical data available
- Try different timeframe

## Next Steps

1. **Read Full Documentation**: See [README.md](README.md)
2. **Test Paper Trading**: Practice orders risk-free
3. **Learn Chart Patterns**: Understand support/resistance
4. **Set Risk Limits**: Configure max loss per day
5. **Go Live**: Activate live trading when ready

## Support

- Check **Error Logs** in Dashboard
- Review **FYERS API documentation**
- Run **test trades in paper mode**
- Monitor **trader.log** file

## Important Reminders

⚠️ **TRADING INVOLVES RISK**

- This is NOT financial advice
- Past performance ≠ Future results
- Only trade with money you can lose
- Always use stop losses
- Start small, scale slowly

---

**Happy Trading!** 🚀

For detailed features, see [README.md](README.md)
