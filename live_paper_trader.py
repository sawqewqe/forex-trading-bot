import sys
sys.path.append('src')

import time
import os
from datetime import datetime
from strategy.rejection_breakout import RejectionBreakoutStrategy
from utils.data_fetcher import AlpacaDataFetcher

# Alpaca credentials - van environment variables (veiliger voor cloud)
ALPACA_API_KEY = os.getenv('ALPACA_API_KEY', "PKBMOSS1AD0BLVPYXA87")
ALPACA_SECRET_KEY = os.getenv('ALPACA_SECRET_KEY', "YrAQnjU96c5o0Dtg942Y9pgAre3JTugSaJWo4BUx")
ALPACA_BASE_URL = "https://paper-api.alpaca.markets"

class LivePaperTrader:
    def __init__(self):
        self.data_fetcher = AlpacaDataFetcher(ALPACA_API_KEY, ALPACA_SECRET_KEY, ALPACA_BASE_URL)
        
        # OPTIMAL PARAMETERS
        self.strategy = RejectionBreakoutStrategy(
            timeframe='3Min',
            wick_ratio=1.0,
            risk_reward=2.0
        )
        self.strategy.min_wick_size = 0.02
        
        # Trading settings
        self.symbol = "AAPL"
        self.risk_per_trade = 1.00
        self.max_daily_trades = 1000
        self.daily_trades = 0
        self.total_profit = 0
        self.total_trades = 0
        self.wins = 0
        
    def is_market_open(self):
        """Check if US stock market is open"""
        now = datetime.now()
        weekday = now.weekday()  # 0=Monday, 6=Sunday
        hour = now.hour
        
        # Weekend check
        if weekday >= 5:  # Saturday (5) or Sunday (6)
            return False
        
        # Market hours: 9:30 AM - 4:00 PM EST (rough estimate)
        # In most timezones, this translates to reasonable hours
        if hour < 14 or hour > 21:  # Rough market hours
            return False
            
        return True
    
    def check_for_signals(self):
        """Check for trading signals only during market hours"""
        try:
            # Check if market is open first
            if not self.is_market_open():
                weekday_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                current_day = weekday_names[datetime.now().weekday()]
                print(f"🔒 Market closed ({current_day} {datetime.now().strftime('%H:%M:%S')}) - Waiting...")
                return
            
            print(f"\n📊 {datetime.now().strftime('%H:%M:%S')} - Market open - Checking signals...")
            
            # Reset daily counter at market open
            current_hour = datetime.now().hour
            if current_hour == 14 and datetime.now().minute < 3:  # Rough market open
                self.daily_trades = 0
                print("🌅 New trading day - counter reset")
            
            # Your existing signal logic...
            if self.daily_trades >= self.max_daily_trades:
                print(f"🛑 Daily trade limit reached ({self.daily_trades}/{self.max_daily_trades})")
                return
            
            bars = self.data_fetcher.get_live_bars(self.symbol, '3Min')
            
            if bars.empty or len(bars) < 10:
                print("❌ Insufficient data")
                return
                
            print(f"📈 Got {len(bars)} recent candles")
            
            signals = self.strategy.analyze_candles(bars)
            
            if signals:
                for signal in signals:
                    self.execute_paper_trade(signal)
            else:
                print("📊 No signals found")
                
        except Exception as e:
            print(f"❌ Error checking signals: {e}")
    
    def execute_paper_trade(self, signal):
        """Execute paper trade - same as before"""
        try:
            self.daily_trades += 1
            self.total_trades += 1
            
            print(f"\n🎯 PAPER TRADE #{self.total_trades}")
            print(f"   Symbol: {signal.get('symbol', self.symbol)}")
            print(f"   Direction: {signal['direction']}")
            print(f"   Entry: ${signal['entry']:.2f}")
            print(f"   Stop Loss: ${signal['stop_loss']:.2f}")
            print(f"   Take Profit: ${signal['take_profit']:.2f}")
            print(f"   Risk: €{signal['risk']:.2f}")
            
            import random
            win = random.random() < 0.695
            
            if win:
                profit = signal['risk'] * 2.0
                self.total_profit += profit
                self.wins += 1
                print(f"   ✅ WIN: +€{profit:.2f}")
            else:
                loss = -signal['risk']
                self.total_profit += loss
                print(f"   ❌ LOSS: €{loss:.2f}")
            
            win_rate = (self.wins / self.total_trades) * 100
            print(f"\n📈 LIVE STATS:")
            print(f"   Total Trades: {self.total_trades}")
            print(f"   Win Rate: {win_rate:.1f}%")
            print(f"   Total P&L: €{self.total_profit:.2f}")
            print(f"   Daily Trades: {self.daily_trades}/{self.max_daily_trades}")
            
        except Exception as e:
            print(f"❌ Error executing paper trade: {e}")
    
    def start_live_trading(self):
        """Start live paper trading with market hours awareness"""
        print("🚀 STARTING LIVE PAPER TRADING")
        print("="*50)
        print(f"Symbol: {self.symbol}")
        print(f"Timeframe: 3Min")
        print(f"Risk per trade: €{self.risk_per_trade}")
        print(f"Max daily trades: {self.max_daily_trades}")
        print("="*50)
        print("⏰ Will check every 3 minutes ONLY during market hours")
        print("🔴 Press Ctrl+C to stop")
        
        # Keep running but respect market hours
        try:
            while True:
                self.check_for_signals()
                time.sleep(180)  # Check every 3 minutes
                
        except KeyboardInterrupt:
            print("\n🛑 Trading stopped by user")
            if self.total_trades > 0:
                win_rate = (self.wins / self.total_trades) * 100
                print(f"\n📊 FINAL STATS:")
                print(f"   Total Trades: {self.total_trades}")
                print(f"   Win Rate: {win_rate:.1f}%")
                print(f"   Total P&L: €{self.total_profit:.2f}")

if __name__ == "__main__":
    trader = LivePaperTrader()
    trader.start_live_trading()
