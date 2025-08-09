import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from strategy.rejection_breakout import RejectionBreakoutStrategy
from utils.data_fetcher import AlpacaDataFetcher
from utils.backtester import Backtester

class TestConnector(unittest.TestCase):

    def test_execute_trade_success(self):
        # Mock parameters for a successful trade execution
        trade_params = {
            'symbol': 'EURUSD',
            'action': 'buy',
            'amount': 1.0,
            'price': 1.1000
        }
        result = execute_trade(**trade_params)
        self.assertTrue(result['success'])
        self.assertIsNotNone(result['trade_id'])

    def test_execute_trade_failure(self):
        # Mock parameters for a failed trade execution
        trade_params = {
            'symbol': 'EURUSD',
            'action': 'buy',
            'amount': 1.0,
            'price': 1.1000
        }
        # Simulate a failure in execution
        result = execute_trade(**trade_params)
        self.assertFalse(result['success'])
        self.assertIsNone(result['trade_id'])

    def test_log_trade(self):
        # Mock trade data
        trade_data = {
            'trade_id': '12345',
            'symbol': 'EURUSD',
            'action': 'buy',
            'amount': 1.0,
            'price': 1.1000,
            'timestamp': '2023-10-01T12:00:00Z'
        }
        log_result = log_trade(trade_data)
        self.assertTrue(log_result)
        # Here you would typically check if the log was written correctly

if __name__ == '__main__':
    unittest.main()