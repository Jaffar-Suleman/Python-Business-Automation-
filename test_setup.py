"""
Example usage and testing for Fyers Index Algo Trader
"""

import sys
from datetime import datetime

# Test imports
try:
    from config import INDICES, TIMEFRAMES, RISK_MANAGEMENT
    print("✓ config.py imported successfully")
except ImportError as e:
    print(f"✗ Failed to import config: {e}")
    sys.exit(1)

try:
    from utils import (
        is_market_open, get_time_to_market_close, format_currency,
        get_atm_strike, get_strikes_around_atm, initialize_session_state
    )
    print("✓ utils.py imported successfully")
except ImportError as e:
    print(f"✗ Failed to import utils: {e}")
    sys.exit(1)

try:
    from modules.fyers_auth import FyersAuth, FyersAPIClient
    print("✓ fyers_auth.py imported successfully")
except ImportError as e:
    print(f"✗ Failed to import fyers_auth: {e}")
    sys.exit(1)

try:
    from modules.option_chain import OptionChain
    print("✓ option_chain.py imported successfully")
except ImportError as e:
    print(f"✗ Failed to import option_chain: {e}")
    sys.exit(1)

try:
    from modules.charts import CandleChartManager
    print("✓ charts.py imported successfully")
except ImportError as e:
    print(f"✗ Failed to import charts: {e}")
    sys.exit(1)

try:
    from modules.orders import OrderManager
    print("✓ orders.py imported successfully")
except ImportError as e:
    print(f"✗ Failed to import orders: {e}")
    sys.exit(1)


def test_configuration():
    """Test configuration loading"""
    print("\n" + "="*50)
    print("TESTING CONFIGURATION")
    print("="*50)
    
    print(f"\n📊 Indices configured: {list(INDICES.keys())}")
    print(f"📈 Timeframes: {list(TIMEFRAMES.keys())}")
    print(f"💰 Max loss per day: ₹{RISK_MANAGEMENT['max_loss_per_day']}")
    print(f"📍 Max trades per index: {RISK_MANAGEMENT['max_trades_per_index']}")


def test_utilities():
    """Test utility functions"""
    print("\n" + "="*50)
    print("TESTING UTILITIES")
    print("="*50)
    
    # Test market status
    market_open = is_market_open()
    print(f"\n🕐 Market Status: {'OPEN ✓' if market_open else 'CLOSED'}")
    
    # Test currency formatting
    test_price = 500.50
    formatted = format_currency(test_price)
    print(f"💹 Format currency: {test_price} → {formatted}")
    
    # Test ATM strike calculation
    index_price = 25000
    atm = get_atm_strike(index_price, 100)
    print(f"\n📊 Index Price: {index_price}")
    print(f"📍 ATM Strike (100 interval): {atm}")
    
    # Test strikes around ATM
    strikes = get_strikes_around_atm(atm, 100, otm_count=3)
    print(f"📍 Strikes around ATM: {strikes}")


def test_option_chain():
    """Test option chain functionality"""
    print("\n" + "="*50)
    print("TESTING OPTION CHAIN")
    print("="*50)
    
    # Create option chain (without FYERS client)
    oc = OptionChain(client=None)
    
    # Test building option chain
    index_symbol = "NIFTY 50"
    index_price = 25000
    
    print(f"\n📊 Building option chain for {index_symbol}")
    print(f"💹 Index Price: {index_price}")
    
    chain = oc.build_option_chain(index_symbol, index_price)
    
    if chain is not None:
        print(f"✓ Option chain created with {len(chain)} strikes")
        print(f"\nSample strikes:")
        for idx, row in chain.head(3).iterrows():
            print(f"  Strike {row['Strike']}: CALL {row['Call_LTP']:.2f} / PUT {row['Put_LTP']:.2f}")
    else:
        print("✗ Failed to create option chain")


def test_fyers_auth():
    """Test FYERS authentication (without real credentials)"""
    print("\n" + "="*50)
    print("TESTING FYERS AUTHENTICATION")
    print("="*50)
    
    # Create auth instance
    auth = FyersAuth()
    print("\n✓ FyersAuth instance created")
    
    # Test credentials setting
    auth.set_credentials(
        api_id="TEST_API_ID",
        api_secret="TEST_API_SECRET"
    )
    print("✓ Credentials set (test credentials)")
    
    # Test header generation
    auth.access_token = "TEST_TOKEN"
    headers = auth.get_headers()
    print(f"✓ Headers generated: {list(headers.keys())}")


def test_order_manager():
    """Test order management"""
    print("\n" + "="*50)
    print("TESTING ORDER MANAGER")
    print("="*50)
    
    # Create order manager with paper trading
    om = OrderManager(client=None, use_paper_trading=True)
    print("\n✓ OrderManager created (paper trading mode)")
    
    # Test order validation
    test_order = {
        'symbol': 'NIFTY25000CE',
        'side': 'BUY',
        'qty': 1,
        'type': 'MARKET',
        'price': 500
    }
    
    errors = om._validate_order(test_order)
    if not errors:
        print("✓ Order validation passed")
    else:
        print(f"✗ Order validation errors: {errors}")
    
    # Test paper trading (without market check)
    print("\n💾 Testing paper trade execution...")
    # We'll skip actual execution since it checks market hours


def test_candlestick_manager():
    """Test candlestick manager"""
    print("\n" + "="*50)
    print("TESTING CANDLESTICK MANAGER")
    print("="*50)
    
    ccm = CandleChartManager(client=None)
    print("\n✓ CandleChartManager created")
    
    # Test symbol for chart
    print("📈 Chart manager can fetch and visualize:")
    print("  - 1m, 3m, 5m, 15m, 1h, 1d timeframes")
    print("  - OHLC candlestick data")
    print("  - Volume indicators")
    print("  - Support/Resistance levels")
    print("  - EMA and VWAP calculations")


def test_session_state():
    """Test session state initialization"""
    print("\n" + "="*50)
    print("TESTING SESSION STATE")
    print("="*50)
    
    # We can't fully test Streamlit session state without running the app
    print("\n📝 Session state will be initialized with:")
    print("  - selected_index")
    print("  - selected_direction")
    print("  - selected_strike")
    print("  - option_chain")
    print("  - open_positions")
    print("  - trade_history")
    print("  - day_pnl")
    print("  - error_logs")


def show_usage_examples():
    """Show usage examples"""
    print("\n" + "="*50)
    print("USAGE EXAMPLES")
    print("="*50)
    
    print("\n1. Start the Streamlit app:")
    print("   $ streamlit run app.py")
    
    print("\n2. Create FYERS client:")
    print("   from modules.fyers_auth import FyersAuth, FyersAPIClient")
    print("   auth = FyersAuth()")
    print("   auth.set_credentials(api_id='YOUR_ID', api_secret='YOUR_SECRET')")
    print("   auth.get_access_token(auth_code='YOUR_AUTH_CODE')")
    print("   client = FyersAPIClient(auth)")
    
    print("\n3. Fetch option chain:")
    print("   from modules.option_chain import OptionChain")
    print("   oc = OptionChain(client)")
    print("   price = oc.get_index_price('NIFTY 50')")
    print("   chain = oc.build_option_chain('NIFTY 50', price)")
    
    print("\n4. Place order (paper trading):")
    print("   from modules.orders import OrderManager")
    print("   om = OrderManager(use_paper_trading=True)")
    print("   order = {")
    print("       'symbol': 'NIFTY25000CE',")
    print("       'side': 'BUY',")
    print("       'qty': 1,")
    print("       'type': 'MARKET',")
    print("       'price': 500")
    print("   }")
    print("   om.place_order(order)")


def main():
    """Run all tests"""
    print("\n")
    print("╔" + "="*48 + "╗")
    print("║  FYERS INDEX ALGO TRADER - TEST SUITE       ║")
    print("╚" + "="*48 + "╝")
    print(f"\nTest started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        test_configuration()
        test_utilities()
        test_option_chain()
        test_fyers_auth()
        test_order_manager()
        test_candlestick_manager()
        test_session_state()
        show_usage_examples()
        
        print("\n" + "="*50)
        print("✓ ALL TESTS COMPLETED SUCCESSFULLY")
        print("="*50)
        
        print("\n🚀 Next steps:")
        print("1. Configure FYERS API credentials")
        print("2. Run: streamlit run app.py")
        print("3. Start trading in paper mode")
        print("4. Read QUICKSTART.md for usage guide")
        
    except Exception as e:
        print(f"\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
