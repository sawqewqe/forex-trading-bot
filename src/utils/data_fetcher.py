import alpaca_trade_api as tradeapi
import pandas as pd
from datetime import datetime, timedelta

class AlpacaDataFetcher:
    def __init__(self, api_key, secret_key, base_url):
        self.api = tradeapi.REST(api_key, secret_key, base_url, api_version='v2')
    
    def get_bars(self, symbol, timeframe, limit=100):
        """
        Fetch historical bars from Alpaca - VEEL MEER DATA
        """
        try:
            # Probeer 2-3 maanden data
            end = datetime.now() - timedelta(days=5)  # 5 days ago
            start = end - timedelta(days=60)  # 60 DAGEN GELEDEN (2 maanden!)
            
            # Fix date format for Alpaca API
            start_str = start.strftime('%Y-%m-%d')
            end_str = end.strftime('%Y-%m-%d')
            
            print(f"Fetching data from {start_str} to {end_str} ({(end-start).days} days)")
            
            bars = self.api.get_bars(
                symbol,
                timeframe,
                start=start_str,
                end=end_str,
                limit=10000  # VERHOOGD naar 10,000 bars!
            ).df
            
            print(f"Retrieved {len(bars)} bars ({len(bars)} * {timeframe} = ~{len(bars) * (1 if '1Min' in timeframe else 3 if '3Min' in timeframe else 5) / 1440:.1f} days)")
            return bars
        except Exception as e:
            print(f"Error fetching data: {e}")
            return pd.DataFrame()
    
    def get_live_bars(self, symbol, timeframe):
        """
        Get latest bars for live trading
        """
        return self.get_bars(symbol, timeframe, limit=50)