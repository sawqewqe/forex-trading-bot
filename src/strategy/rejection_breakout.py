import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class RejectionBreakoutStrategy:
    def __init__(self, timeframe='1Min', wick_ratio=1.2, risk_reward=2.0):  # Betere RR ratio
        self.timeframe = timeframe
        self.wick_ratio = wick_ratio  # Nog minder streng
        self.risk_reward = risk_reward  # 1:2 RR voor betere profits
        self.max_trades_per_day = None  # GEEN LIMIET - laten we zien hoeveel trades er zijn
        self.trades_today = 0
        self.min_wick_size = 0.05  # Minimum wick size
        
    def is_rejection_candle(self, candle):
        """
        VEEL AGRESSIEVERE rejection candle detectie
        """
        open_price = candle['open']
        high_price = candle['high']
        low_price = candle['low']
        close_price = candle['close']
        
        # Calculate body and wick sizes
        body_size = abs(close_price - open_price)
        lower_wick = min(open_price, close_price) - low_price
        upper_wick = high_price - max(open_price, close_price)
        total_range = high_price - low_price
        
        # Minimale filtering om noise uit te sluiten
        if total_range < 0.01:
            return None
        
        # AGRESSIEVE CRITERIA - meerdere manieren om rejection te detecteren:
        
        # 1. Klassieke wick ratio
        wick_ratio_ok = (lower_wick > body_size * self.wick_ratio or 
                        upper_wick > body_size * self.wick_ratio)
        
        # 2. Wick is significant deel van totale range
        wick_percentage_ok = (lower_wick > total_range * 0.4 or 
                             upper_wick > total_range * 0.4)
        
        # 3. Absolute wick size
        absolute_size_ok = (lower_wick > self.min_wick_size or 
                           upper_wick > self.min_wick_size)
        
        # 4. Doji-achtige candles (kleine body, grote wicks)
        doji_like = body_size < total_range * 0.3
        
        # Als ANY van deze criteria waar is + wick groot genoeg
        if (wick_ratio_ok or wick_percentage_ok or absolute_size_ok) and doji_like:
            # Bepaal richting op basis van welke wick groter is
            if lower_wick > upper_wick and lower_wick > self.min_wick_size:
                return 'bullish'
            elif upper_wick > lower_wick and upper_wick > self.min_wick_size:
                return 'bearish'
        
        return None
    
    def check_breakout(self, rejection_candle, current_candle, rejection_type):
        """
        AGRESSIEVE breakout detectie
        """
        if rejection_type == 'bullish':
            # Meerdere breakout criteria
            high_break = current_candle['high'] > rejection_candle['high']
            close_above_mid = current_candle['close'] > (rejection_candle['high'] + rejection_candle['close']) / 2
            strong_close = current_candle['close'] > rejection_candle['close']
            
            return high_break or (close_above_mid and strong_close)
            
        elif rejection_type == 'bearish':
            low_break = current_candle['low'] < rejection_candle['low']
            close_below_mid = current_candle['close'] < (rejection_candle['low'] + rejection_candle['close']) / 2
            strong_close = current_candle['close'] < rejection_candle['close']
            
            return low_break or (close_below_mid and strong_close)
        
        return False
    
    def calculate_entry_exit(self, rejection_candle, current_candle, rejection_type):
        """
        Betere entry/exit berekening met 1:2 RR
        """
        if rejection_type == 'bullish':
            entry_price = rejection_candle['high'] + 0.01  # Kleine buffer
            stop_loss = rejection_candle['low'] - 0.01
            risk = entry_price - stop_loss
            take_profit = entry_price + (risk * self.risk_reward)  # 1:2 RR
            direction = 'buy'
        else:  # bearish
            entry_price = rejection_candle['low'] - 0.01  # Kleine buffer
            stop_loss = rejection_candle['high'] + 0.01
            risk = stop_loss - entry_price
            take_profit = entry_price - (risk * self.risk_reward)  # 1:2 RR
            direction = 'sell'
        
        return {
            'direction': direction,
            'entry': entry_price,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'risk': risk
        }
    
    def analyze_candles(self, candles_df):
        """
        Analyze candles - GEEN TRADE LIMIET
        """
        signals = []
        
        if len(candles_df) < 5:  # Meer context nodig
            return signals
        
        # GEEN MAX TRADES LIMIET MEER!
        
        # Check laatste 5 candles voor rejection patterns
        for i in range(-5, -1):  # Check laatste 5 candles
            if abs(i) >= len(candles_df):
                continue
                
            rejection_candle = candles_df.iloc[i]
            current_candle = candles_df.iloc[-1]
            
            # Check if this candle was a rejection candle
            rejection_type = self.is_rejection_candle(rejection_candle)
            
            if rejection_type:
                # Check for breakout
                if self.check_breakout(rejection_candle, current_candle, rejection_type):
                    # Calculate trade parameters
                    trade_params = self.calculate_entry_exit(rejection_candle, current_candle, rejection_type)
                    
                    # Filter uit trades met te klein risico
                    if trade_params['risk'] > 0.02:  # Minimum $0.02 risk
                        signal = {
                            'timestamp': current_candle.name,
                            'symbol': 'AAPL',
                            'timeframe': self.timeframe,
                            'signal_type': 'entry',
                            **trade_params
                        }
                        
                        signals.append(signal)
                        self.trades_today += 1
                        break  # Only one signal per current candle
        
        return signals