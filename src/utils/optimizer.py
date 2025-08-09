import pandas as pd
import numpy as np
from itertools import product
import time

class ParameterOptimizer:
    def __init__(self, strategy_class, data_fetcher, backtester_class):
        self.strategy_class = strategy_class
        self.data_fetcher = data_fetcher
        self.backtester_class = backtester_class
        self.results = []
    
    def optimize(self, symbol, timeframe='3Min'):
        """
        Test verschillende parameter combinaties
        """
        print(f"🔬 Optimizing parameters for {symbol} on {timeframe} timeframe...")
        
        # Parameter ranges om te testen
        parameter_ranges = {
            'wick_ratio': [1.0, 1.2, 1.5, 2.0],           # Hoe streng de wick ratio is
            'risk_reward': [1.5, 2.0, 2.5, 3.0],          # Risk/Reward ratio
            'min_wick_size': [0.02, 0.05, 0.08, 0.10],    # Minimum wick grootte
        }
        
        # Genereer alle combinaties
        param_names = list(parameter_ranges.keys())
        param_values = list(parameter_ranges.values())
        combinations = list(product(*param_values))
        
        print(f"🧪 Testing {len(combinations)} parameter combinations...")
        
        best_result = None
        best_score = -999999
        
        for i, combo in enumerate(combinations):
            # Maak parameter dict
            params = dict(zip(param_names, combo))
            params['timeframe'] = timeframe
            
            print(f"\n📊 Test {i+1}/{len(combinations)}: {params}")
            
            # Test deze parameters
            result = self._test_parameters(symbol, params)
            
            if result and result['total_trades'] > 0:
                # Bereken score: profit * win_rate * trade_frequency
                score = (result['total_profit'] * 
                        (result['win_rate']/100) * 
                        (result['total_trades']/100))
                
                print(f"   📈 Score: {score:.2f} | Profit: ${result['total_profit']:.2f} | Win Rate: {result['win_rate']:.1f}% | Trades: {result['total_trades']}")
                
                if score > best_score:
                    best_score = score
                    best_result = {**result, 'parameters': params, 'score': score}
                    print(f"   🏆 NEW BEST!")
            
            self.results.append({
                'parameters': params,
                'result': result,
                'score': score if result and result['total_trades'] > 0 else 0
            })
        
        return best_result
    
    def _test_parameters(self, symbol, params):
        """
        Test een specifieke parameter set
        """
        try:
            # Maak strategie met deze parameters
            strategy = self.strategy_class(
                timeframe=params['timeframe'],
                wick_ratio=params['wick_ratio'],
                risk_reward=params['risk_reward']
            )
            strategy.min_wick_size = params['min_wick_size']
            
            # Run backtest
            backtester = self.backtester_class(strategy, self.data_fetcher)
            results = backtester.run_backtest(symbol, [params['timeframe']])
            
            return results.get(params['timeframe'])
            
        except Exception as e:
            print(f"   ❌ Error testing parameters: {e}")
            return None
    
    def print_top_results(self, top_n=5):
        """
        Print de beste resultaten
        """
        # Sorteer op score
        sorted_results = sorted(self.results, key=lambda x: x['score'], reverse=True)
        
        print(f"\n{'='*80}")
        print(f"🏆 TOP {top_n} PARAMETER COMBINATIONS")
        print('='*80)
        
        for i, result in enumerate(sorted_results[:top_n]):
            if result['result'] and result['result']['total_trades'] > 0:
                r = result['result']
                p = result['parameters']
                
                print(f"\n🥇 Rank {i+1}:")
                print(f"   Parameters: wick_ratio={p['wick_ratio']}, RR={p['risk_reward']}, min_wick={p['min_wick_size']}")
                print(f"   Score: {result['score']:.2f}")
                print(f"   Total Trades: {r['total_trades']}")
                print(f"   Win Rate: {r['win_rate']:.1f}%")
                print(f"   Total Profit: ${r['total_profit']:.2f}")
                print(f"   Avg Risk/Trade: ${r['avg_risk_per_trade']:.2f}")
    
    def get_best_parameters(self):
        """
        Return de beste parameters
        """
        if not self.results:
            return None
        
        best = max(self.results, key=lambda x: x['score'])
        return best['parameters'] if best['score'] > 0 else None