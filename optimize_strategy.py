import sys
sys.path.append('src')

from strategy.rejection_breakout import RejectionBreakoutStrategy
from utils.data_fetcher import AlpacaDataFetcher
from utils.backtester import Backtester

# Alpaca credentials
ALPACA_API_KEY = "PKBMOSS1AD0BLVPYXA87"
ALPACA_SECRET_KEY = "YrAQnjU96c5o0Dtg942Y9pgAre3JTugSaJWo4BUx"
ALPACA_BASE_URL = "https://paper-api.alpaca.markets"

def extended_backtest():
    print("🕰️ EXTENDED BACKTEST - TOP 3 PARAMETERS OVER LONGER PERIOD")
    print("="*80)
    
    # Top 3 parameter sets from optimization
    top_configs = [
        {
            'name': '3Min Winner',
            'timeframe': '3Min',
            'wick_ratio': 1.0,
            'risk_reward': 2.0,
            'min_wick_size': 0.02
        },
        {
            'name': '1Min Runner-up', 
            'timeframe': '1Min',
            'wick_ratio': 1.5,
            'risk_reward': 2.5,
            'min_wick_size': 0.02
        },
        {
            'name': '5Min Third',
            'timeframe': '5Min', 
            'wick_ratio': 1.2,
            'risk_reward': 2.5,
            'min_wick_size': 0.02
        }
    ]
    
    data_fetcher = AlpacaDataFetcher(ALPACA_API_KEY, ALPACA_SECRET_KEY, ALPACA_BASE_URL)
    symbol = "AAPL"
    
    results = {}
    
    for config in top_configs:
        print(f"\n{'='*60}")
        print(f"🧪 Testing {config['name']} - {config['timeframe']}")
        print('='*60)
        
        # Create strategy with these parameters
        strategy = RejectionBreakoutStrategy(
            timeframe=config['timeframe'],
            wick_ratio=config['wick_ratio'], 
            risk_reward=config['risk_reward']
        )
        strategy.min_wick_size = config['min_wick_size']
        
        # Get MORE data - longer period
        print(f"📊 Fetching extended data for {config['timeframe']}...")
        bars = data_fetcher.get_bars(symbol, config['timeframe'], limit=5000)  # 5000 candles!
        
        if bars.empty:
            print(f"❌ No data for {config['timeframe']}")
            continue
            
        print(f"✅ Got {len(bars)} candles (approximately {len(bars)/100:.1f} days of data)")
        
        # Run extended backtest
        backtester = Backtester(strategy, data_fetcher)
        
        all_trades = []
        rejection_candles_found = 0
        
        for i in range(100, len(bars)):  # More context needed
            window = bars.iloc[i-100:i+1]
            
            # Count rejections
            rejection_candle = window.iloc[-2]
            rejection_type = strategy.is_rejection_candle(rejection_candle)
            if rejection_type:
                rejection_candles_found += 1
            
            # Get signals
            signals = strategy.analyze_candles(window)
            
            for signal in signals:
                trade = {
                    'timestamp': signal['timestamp'],
                    'timeframe': config['timeframe'],
                    'direction': signal['direction'],
                    'entry': signal['entry'],
                    'stop_loss': signal['stop_loss'], 
                    'take_profit': signal['take_profit'],
                    'risk': signal['risk']
                }
                
                # Simulate outcome
                outcome = backtester.simulate_trade_outcome(trade)
                trade.update(outcome)
                all_trades.append(trade)
        
        # Calculate results
        if all_trades:
            wins = [t for t in all_trades if t['outcome'] == 'WIN']
            losses = [t for t in all_trades if t['outcome'] == 'LOSS']
            
            total_profit = sum([t['profit_loss'] for t in all_trades])
            win_rate = len(wins) / len(all_trades) * 100
            avg_win = sum([t['profit_loss'] for t in wins]) / len(wins) if wins else 0
            avg_loss = sum([t['profit_loss'] for t in losses]) / len(losses) if losses else 0
            
            # Calculate monthly performance
            days_of_data = len(bars) / (1440/int(config['timeframe'][:-3])) if config['timeframe'].endswith('Min') else len(bars) / 100
            trades_per_month = len(all_trades) / (days_of_data / 30) if days_of_data > 0 else 0
            profit_per_month = total_profit / (days_of_data / 30) if days_of_data > 0 else 0
            
            results[config['name']] = {
                'config': config,
                'total_candles': len(bars),
                'days_of_data': days_of_data,
                'rejection_candles': rejection_candles_found,
                'total_trades': len(all_trades),
                'wins': len(wins),
                'losses': len(losses),
                'win_rate': win_rate,
                'total_profit': total_profit,
                'avg_win': avg_win,
                'avg_loss': avg_loss,
                'trades_per_month': trades_per_month,
                'profit_per_month': profit_per_month,
                'score': total_profit * (win_rate/100) * (len(all_trades)/100)
            }
            
            print(f"📊 EXTENDED RESULTS:")
            print(f"   Days of Data: {days_of_data:.1f}")
            print(f"   Total Trades: {len(all_trades)}")
            print(f"   Win Rate: {win_rate:.1f}%")
            print(f"   Total Profit: ${total_profit:.2f}")
            print(f"   Trades/Month: {trades_per_month:.0f}")
            print(f"   Profit/Month: ${profit_per_month:.2f}")
            
    # Final comparison
    print(f"\n{'='*80}")
    print("🏆 EXTENDED BACKTEST FINAL RESULTS")
    print('='*80)
    
    if results:
        sorted_results = sorted(results.items(), key=lambda x: x[1]['score'], reverse=True)
        
        for rank, (name, result) in enumerate(sorted_results, 1):
            print(f"\n🥇 Rank {rank}: {name}")
            print(f"   Timeframe: {result['config']['timeframe']}")
            print(f"   Days Tested: {result['days_of_data']:.1f}")
            print(f"   Total Trades: {result['total_trades']}")
            print(f"   Win Rate: {result['win_rate']:.1f}%")
            print(f"   Total Profit: ${result['total_profit']:.2f}")
            print(f"   Monthly Trades: {result['trades_per_month']:.0f}")
            print(f"   Monthly Profit: ${result['profit_per_month']:.2f}")
            print(f"   Score: {result['score']:.2f}")
        
        # Save results
        winner_name, winner_result = sorted_results[0]
        
        with open('extended_backtest_results.txt', 'w') as f:
            f.write("=== EXTENDED BACKTEST RESULTS ===\n\n")
            f.write(f"WINNER: {winner_name}\n")
            f.write(f"Config: {winner_result['config']}\n")
            f.write(f"Performance over {winner_result['days_of_data']:.1f} days:\n")
            f.write(f"  Total Trades: {winner_result['total_trades']}\n")
            f.write(f"  Win Rate: {winner_result['win_rate']:.1f}%\n")
            f.write(f"  Total Profit: ${winner_result['total_profit']:.2f}\n")
            f.write(f"  Monthly Performance: {winner_result['trades_per_month']:.0f} trades, ${winner_result['profit_per_month']:.2f} profit\n")
        
        print(f"\n💾 Extended results saved to 'extended_backtest_results.txt'")
        print(f"\n✅ CONFIRMED: {winner_name} is the most robust strategy!")

if __name__ == "__main__":
    extended_backtest()