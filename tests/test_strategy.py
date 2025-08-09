import sys
sys.path.append('src')

from strategy.rejection_breakout import RejectionBreakoutStrategy
from utils.data_fetcher import AlpacaDataFetcher
from utils.backtester import Backtester

# Alpaca credentials
ALPACA_API_KEY = "PKBMOSS1AD0BLVPYXA87"
ALPACA_SECRET_KEY = "YrAQnjU96c5o0Dtg942Y9pgAre3JTugSaJWo4BUx"
ALPACA_BASE_URL = "https://paper-api.alpaca.markets"

def main():
    # Initialize components
    strategy = RejectionBreakoutStrategy()
    data_fetcher = AlpacaDataFetcher(ALPACA_API_KEY, ALPACA_SECRET_KEY, ALPACA_BASE_URL)
    backtester = Backtester(strategy, data_fetcher)
    
    # Test on AAPL
    symbol = "AAPL"
    print(f"Testing strategy on {symbol}...")
    
    # Run backtest on 1, 3, 5 minute timeframes
    results = backtester.run_backtest(symbol, ['1Min', '3Min', '5Min'])
    
    # Print results
    backtester.print_results(results)
    
    # Find best timeframe
    if results:
        best_timeframe = max(results.keys(), key=lambda x: results[x]['total_trades'])
        print(f"\n🏆 Best performing timeframe: {best_timeframe}")
        print(f"   Total trades: {results[best_timeframe]['total_trades']}")

if __name__ == "__main__":
    main()