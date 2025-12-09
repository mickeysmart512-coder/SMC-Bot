# ai_analyzer.py
import pandas as pd
import numpy as np
from config import CONFLUENCE_THRESHOLD

class AIAnalyzer:
    def __init__(self):
        self.bias = None            # 4H directional bias: 'bullish' / 'bearish' / None
        self.erl = None             # External Range Liquidity (1H)
        self.irl = None             # Internal Range Liquidity (1H)
        self.poi = None             # Point of Interest from 15m (OB / FVG / Breaker)
        self.last_signal = None     # To prevent duplicate signals

    def update_multi_timeframe_context(self, df_4h, df_1h, df_15m, df_5m):
        """
        Called every new 5m candle with ALL timeframes already processed by SMCEngine
        """
        # 4H Directional Bias
        latest_4h = df_4h.iloc[-1]
        if latest_4h['last_bos'] == 'bull' and latest_4h['close'] > latest_4h['high'].shift(1):
            self.bias = 'bullish'
        elif latest_4h['last_bos'] == 'bear' and latest_4h['close'] < latest_4h['low'].shift(1):
            self.bias = 'bearish'
        else:
            self.bias = None  # No clear higher timeframe bias → stay out

        # 1H Liquidity (ERL = swing high/low, IRL = range inside)
        latest_1h = df_1h.iloc[-1]
        self.erl = {'high': latest_1h['liquidity_high'], 'low': latest_1h['liquidity_low']}
        range_1h = df_1h['high'].rolling(20).max() - df_1h['low'].rolling(20).min()
        self.irl = range_1h.iloc[-1] * 0.5  # 50% of recent range

        # 15m POI – strongest confluence zone right now
        latest_15m = df_15m.iloc[-1]
        poi_candidates = []
        if not pd.isna(latest_15m['bullish_ob']): poi_candidates.append(('bull_ob', latest_15m['bullish_ob']))
        if not pd.isna(latest_15m['bearish_ob']): poi_candidates.append(('bear_ob', latest_15m['bearish_ob']))
        if not pd.isna(latest_15m['fvg_up']): poi_candidates.append(('fvg_up', latest_15m['fvg_up']))
        if not pd.isna(latest_15m['fvg_down']): poi_candidates.append(('fvg_down', latest_15m['fvg_down']))
        if not pd.isna(latest_15m['inverse_fvg_up']): poi_candidates.append(('inverse_fvg', latest_15m['inverse_fvg_up']))
        if not pd.isna(latest_15m['inverse_fvg_down']): poi_candidates.append(('inverse_fvg', latest_15m['inverse_fvg_down']))
        
        self.poi = poi_candidates[0] if poi_candidates else None  # Take strongest (we can weight later)

    def generate_signal(self, df_5m) -> dict:
        """
        Main AI decision engine – called on every new 5m candle
        Returns signal dict or None
        """
        latest = df_5m.iloc[-1]
        
        # === HARD FILTERS – NO BIAS, NO TRADE ===
        if self.bias is None:
            return None
        
        # === WAIT FOR CHOCH ON 5M/15M ===
        if pd.isna(latest['last_choch']) or latest['last_choch'] != self.bias:
            return None  # Must have CHOCH in direction of bias
        
        # === MUST HAVE VALID POI ON 15M ===
        if not self.poi:
            return None
        
        poi_type, poi_price = self.poi
        
        # Price must be at or reacting to POI
        if 'bull' in poi_type and not (latest['low'] <= poi_price <= latest['high']):
            return None
        if 'bear' in poi_type and not (latest['high'] >= poi_price >= latest['low']):
            return None
        
        # === CONFLUENCE SCORE CHECK ===
        if abs(latest['confluence_score']) < CONFLUENCE_THRESHOLD:
            return None
        
        # === FINAL DIRECTIONAL CHECK ===
        is_buy = (
            self.bias == 'bullish' and
            latest['high_confluence_buy'] and
            latest['in_discount'] and
            latest.get('inducement_bull', False)
        )
        
        is_sell = (
            self.bias == 'bearish' and
            latest['high_confluence_sell'] and
            latest['in_premium'] and
            latest.get('inducement_bear', False)
        )
        
        if is_buy and self.last_signal != 'buy':
            self.last_signal = 'buy'
            return {
                'signal': 'BUY',
                'entry': latest['close'],
                'sl': min(df_5m['low'].tail(5).min(), poi_price * 0.999),  # Below swing or POI
                'tp': latest['close'] + 2 * (latest['close'] - self._get_sl(df_5m)),  # 1:2 RR base
                'poi_type': poi_type,
                'confluence': latest['confluence_score'],
                'reason': 'CHOCH + POI + Confluence + Inducement + HTF Bias'
            }
        
        if is_sell and self.last_signal != 'sell':
            self.last_signal = 'sell'
            return {
                'signal': 'SELL',
                'entry': latest['close'],
                'sl': max(df_5m['high'].tail(5).max(), poi_price * 1.001),
                'tp': latest['close'] - 2 * (self._get_sl(df_5m) - latest['close']),
                'poi_type': poi_type,
                'confluence': latest['confluence_score'],
                'reason': 'CHOCH + POI + Confluence + Inducement + HTF Bias'
            }
        
        return None

    def manage_open_trade(self, df_5m, open_trade: dict) -> dict:
        """
        Call this every tick/candle if you have an open position
        Handles the 75% profit SL adjustment rule
        """
        current_price = df_5m['close'].iloc[-1]
        entry = open_trade['entry']
        sl = open_trade['sl']
        tp = open_trade['tp']
        
        if open_trade['signal'] == 'BUY':
            profit_pips = current_price - entry
            target_pips = tp - entry
            if profit_pips >= 0.75 * target_pips:
                # Check for retest POI nearby
                if self.poi and abs(current_price - self.poi[1]) < target_pips * 0.1:
                    new_sl = entry  # Breakeven if retest risk
                else:
                    new_sl = entry + (profit_pips * 0.1)  # Trail above entry
                open_trade['sl'] = max(sl, new_sl)
        
        elif open_trade['signal'] == 'SELL':
            profit_pips = entry - current_price
            target_pips = entry - tp
            if profit_pips >= 0.75 * target_pips:
                if self.poi and abs(current_price - self.poi[1]) < target_pips * 0.1:
                    new_sl = entry
                else:
                    new_sl = entry - (profit_pips * 0.1)
                open_trade['sl'] = min(sl, new_sl)
        
        return open_trade