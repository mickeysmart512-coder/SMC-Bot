# # smc_engine.py
# import pandas as pd
# import numpy as np

# class SMCEngine:
#     def __init__(self, lookback=200, swing_length=20):
#         self.lookback = lookback          # How many candles we analyse
#         self.swing_length = swing_length  # For swing highs/lows (ICT style)

#     def detect_swing_points(self, df):
#         """Detect swing highs and swing lows using classic ICT method"""
#         df = df.copy()
#         df['swing_high'] = df['high'].rolling(window=self.swing_length, center=True).max() == df['high']
#         df['swing_low'] = df['low'].rolling(window=self.swing_length, center=True).min() == df['low']
#         return df

#     def detect_market_structure(self, df):
#         """BOS & CHOCH detection"""
#         df = self.detect_swing_points(df)
        
#         df['bos_bull'] = (df['swing_high'] & (df['high'] > df['high'].shift(1).where(df['swing_high'].shift(1)).ffill()))
#         df['bos_bear'] = (df['swing_low'] & (df['low'] < df['low'].shift(1).where(df['swing_low'].shift(1)).ffill()))
        
#         df['choch_bull'] = (df['swing_low'] & (df['low'] > df['high'].shift(1).where(df['swing_high'].shift(1)).ffill()))
#         df['choch_bear'] = (df['swing_high'] & (df['high'] < df['low'].shift(1).where(df['swing_low'].shift(1)).ffill()))
        
#         df['last_bos'] = np.nan
#         df['last_choch'] = np.nan
#         df.loc[df['bos_bull'], 'last_bos'] = 'bull'
#         df.loc[df['bos_bear'], 'last_bos'] = 'bear'
#         df.loc[df['choch_bull'], 'last_choch'] = 'bull'
#         df.loc[df['choch_bear'], 'last_choch'] = 'bear'
        
#         df['last_bos'] = df['last_bos'].ffill()
#         df['last_choch'] = df['last_choch'].ffill()
        
#         return df

#     def detect_order_blocks(self, df):
#         """Bullish/Bearish Order Blocks – the LAST opposite candle before a strong move"""
#         df = df.copy()
#         df['bull_ob = []
#         bear_ob = []
        
#         for i in range(2, len(df)):
#             # Bullish OB
#             if (df['close'].iloc[i] > df['high'].iloc[i-1] and df['close'].iloc[i-1] < df['open'].iloc[i-1]):  # Strong bullish candle after bearish
#                 bull_ob.append(df['low'].iloc[i-1])   # Mitigation zone = low of the bearish candle
#             else:
#                 bull_ob.append(np.nan)
                
#             # Bearish OB
#             if (df['close'].iloc[i] < df['low'].iloc[i-1] and df['close'].iloc[i-1] > df['open'].iloc[i-1]):
#                 bear_ob.append(df['high'].iloc[i-1])
#             else:
#                 bear_ob.append(np.nan)
                
#         df['bullish_ob'] = bull_ob
#         df['bearish_ob'] = bear_ob
#         return df

#     def detect_fvg(self, df, min_gap=0.0001):
#         """Fair Value Gap (classic 3-candle pattern) + Inverse FVG"""
#         df = df.copy()
#         fvg_up = []
#         fvg_down = []
#         inverse_fvg_up = []
#         inverse_fvg_down = []
        
#         for i in range(2, len(df)):
#             candle1 = df.iloc[i-2]
#             candle2 = df.iloc[i-1]
#             candle3 = df.iloc[i]
            
#             # Classic FVG Up (gap between candle1 high and candle3 low)
#             if candle1['high'] < candle3['low']:
#                 gap_size = candle3['low'] - candle1['high']
#                 if gap_size > min_gap:
#                     fvg_up.append((candle1['high'] + gap_size / 2))  # midpoint
#                 else:
#                     fvg_up.append(np.nan)
#             else:
#                 fvg_up.append(np.nan)
                
#             # Classic FVG Down
#             if candle1['low'] > candle3['high']:
#                 gap_size = candle1['low'] - candle3['high']
#                 if gap_size > min_gap:
#                     fvg_down.append((candle3['high'] + gap_size / 2))
#                 else:
#                     fvg_down.append(np.nan)
#             else:
#                 fvg_down.append(np.nan)
                
#             # Inverse FVG (price enters the gap but reverses – high confluence)
#             if i > 3 and not np.isnan(fvg_up[-2]):  # Check previous FVG up
#                 if df['low'].iloc[i] < fvg_up[-2] < df['high'].iloc[i]:  # price entered gap
#                     inverse_fvg_up.append(fvg_up[-2])
#                 else:
#                     inverse_fvg_up.append(np.nan)
#             else:
#                 inverse_fvg_up.append(np.nan)
                    
#             if i > 3 and not np.isnan(fvg_down[-2]):
#                 if df['high'].iloc[i] > fvg_down[-2] > df['low'].iloc[i]:
#                     inverse_fvg_down.append(fvg_down[-2])
#                 else:
#                     inverse_fvg_down.append(np.nan)
#             else:
#                 inverse_fvg_down.append(np.nan)
        
#         df['fvg_up'] = [x if not np.isnan(x) else np.nan for x in fvg_up]
#         df['fvg_down'] = [x if not np.isnan(x) else np.nan for x in fvg_down]
#         df['inverse_fvg_up'] = inverse_fvg_up
#         df['inverse_fvg_down'] = inverse_fvg_down
        
#         return df

#     def detect_breaker_blocks(self, df):
#         """Breaker blocks – failed order blocks that get swept and reverse"""
#         df = df.copy()
#         df['breaker_bull'] = np.nan
#         df['breaker_bear'] = np.nan
        
#         # Simple version: after BOS, if price returns into the origin candle of the BOS → breaker
#         # (We'll improve this in v2 with more precision)
#         return df

#     def detect_liquidity_zones(self, df):
#         """Equal highs / equal lows or swing highs/lows clusters"""
#         df = df.copy()
#         df['liquidity_high'] = df['high'].rolling(10).max().shift(1)
#         df['liquidity_low'] = df['low'].rolling(10).min().shift(1)
#         return df

#     def premium_discount(self, df, period=50):
#         """Premium (>0.7 range) / Discount (<0.3 range)"""
#         df = df.copy()
#         range_high = df['high'].rolling(period).max()
#         range_low = df['low'].rolling(period).min()
#         df['pd_level'] = (df['close'] - range_low) / (range_high - range_low + 1e-8)
#         df['in_premium'] = df['pd_level'] > 0.7
#         df['in_discount'] = df['pd_level'] < 0.3
#         return df

#     def detect_inducement(self, df):
#         """Inducement – wick into liquidity / OB that gets swept before reversal"""
#         df = df.copy()
#         df['inducement_bull'] = (df['low'] < df['low'].shift(1)) & (df['close'] > df['open'])  # Sweep low then reverse
#         df['inducement_bear'] = (df['high'] > df['high'].shift(1)) & (df['close'] < df['open'])
#         return df

#     def confluence_score(self, df):
#         """THE GOD SCORE – this is what makes our bot elite"""
#         score = pd.Series(0, index=df.index)
        
#         conditions = [
#             ~df['bullish_ob'].isna(),           # +3
#             ~df['fvg_up'].isna(),               # +2
#             ~df['inverse_fvg_up'].isna(),       # +3 (huge confluence)
#             df['in_discount,                   # +2
#             df['inducement_bull'],              # +2
#             df['last_choch'] == 'bull'          # +3
#         ]
        
#         weights = [3, 2, 3, 2, 2, 3]
#         score += pd.DataFrame(conditions).T.sum(axis=1) * weights  # Bullish score
        
#         # Bearish score (opposite)
#         bear_conditions = [
#             ~df['bearish_ob'].isna(),
#             ~df['fvg_down'].isna(),
#             ~df['inverse_fvg_down'].isna(),
#             df['in_premium'],
#             df['inducement_bear'],
#             df['last_choch'] == 'bear'
#         ]
#         score -= pd.DataFrame(bear_conditions).T.sum(axis=1) * weights  # Negative for bearish
        
#         df['confluence_score'] = score.rolling(5).mean()  # Smooth it
#         df['high_confluence_buy'] = df['confluence_score'] >= 5
#         df['high_confluence_sell'] = df['confluence_score'] <= -5
        
#         return df

#     def process(self, df: pd.DataFrame) -> pd.DataFrame:
#         """Run the full SMC engine on a DataFrame (OHLC)"""
#         df = df.copy().tail(self.lookback).reset_index(drop=True)
        
#         df = self.detect_market_structure(df)
#         df = self.detect_order_blocks(df)
#         df = self.detect_fvg(df)
#         df = self.detect_breaker_blocks(df)
#         df = self.detect_liquidity_zones(df)
#         df = self.premium_discount(df)
#         df = self.detect_inducement(df)
#         df = self.confluence_score(df)
        
#         return df







# smc_engine.py
import pandas as pd
import numpy as np

class SMCEngine:
    def __init__(self, lookback=200, swing_length=20):
        self.lookback = lookback          # How many candles we analyse
        self.swing_length = swing_length  # For swing highs/lows (ICT style)

    def detect_swing_points(self, df):
        """Detect swing highs and swing lows using classic ICT method"""
        df = df.copy()
        df['swing_high'] = df['high'].rolling(window=self.swing_length, center=True).max() == df['high']
        df['swing_low'] = df['low'].rolling(window=self.swing_length, center=True).min() == df['low']
        return df

    def detect_market_structure(self, df):
        """BOS & CHOCH detection"""
        df = self.detect_swing_points(df)
        
        df['bos_bull'] = (df['swing_high'] & (df['high'] > df['high'].shift(1).where(df['swing_high'].shift(1)).ffill()))
        df['bos_bear'] = (df['swing_low'] & (df['low'] < df['low'].shift(1).where(df['swing_low'].shift(1)).ffill()))
        
        df['choch_bull'] = (df['swing_low'] & (df['low'] > df['high'].shift(1).where(df['swing_high'].shift(1)).ffill()))
        df['choch_bear'] = (df['swing_high'] & (df['high'] < df['low'].shift(1).where(df['swing_low'].shift(1)).ffill()))
        
        df['last_bos'] = np.nan
        df['last_choch'] = np.nan
        df.loc[df['bos_bull'], 'last_bos'] = 'bull'
        df.loc[df['bos_bear'], 'last_bos'] = 'bear'
        df.loc[df['choch_bull'], 'last_choch'] = 'bull'
        df.loc[df['choch_bear'], 'last_choch'] = 'bear'
        
        df['last_bos'] = df['last_bos'].ffill()
        df['last_choch'] = df['last_choch'].ffill()
        
        return df

    def detect_order_blocks(self, df):
        """Bullish/Bearish Order Blocks – the LAST opposite candle before a strong move"""
        df = df.copy()
        bull_ob = []
        bear_ob = []
        
        for i in range(2, len(df)):
            # Bullish OB
            if (df['close'].iloc[i] > df['high'].iloc[i-1] and df['close'].iloc[i-1] < df['open'].iloc[i-1]):  # Strong bullish candle after bearish
                bull_ob.append(df['low'].iloc[i-1])   # Mitigation zone = low of the bearish candle
            else:
                bull_ob.append(np.nan)
                
            # Bearish OB
            if (df['close'].iloc[i] < df['low'].iloc[i-1] and df['close'].iloc[i-1] > df['open'].iloc[i-1]):
                bear_ob.append(df['high'].iloc[i-1])
            else:
                bear_ob.append(np.nan)
                
        df['bullish_ob'] = bull_ob
        df['bearish_ob'] = bear_ob
        return df

    def detect_fvg(self, df, min_gap=0.0001):
        """Fair Value Gap (classic 3-candle pattern) + Inverse FVG"""
        df = df.copy()
        fvg_up = []
        fvg_down = []
        inverse_fvg_up = []
        inverse_fvg_down = []
        
        for i in range(2, len(df)):
            candle1 = df.iloc[i-2]
            candle2 = df.iloc[i-1]
            candle3 = df.iloc[i]
            
            # Classic FVG Up (gap between candle1 high and candle3 low)
            if candle1['high'] < candle3['low']:
                gap_size = candle3['low'] - candle1['high']
                if gap_size > min_gap:
                    fvg_up.append((candle1['high'] + gap_size / 2))  # midpoint
                else:
                    fvg_up.append(np.nan)
            else:
                fvg_up.append(np.nan)
                
            # Classic FVG Down
            if candle1['low'] > candle3['high']:
                gap_size = candle1['low'] - candle3['high']
                if gap_size > min_gap:
                    fvg_down.append((candle3['high'] + gap_size / 2))
                else:
                    fvg_down.append(np.nan)
            else:
                fvg_down.append(np.nan)
                
            # Inverse FVG (price enters the gap but reverses – high confluence)
            if i > 3 and not np.isnan(fvg_up[-2]):  # Check previous FVG up
                if df['low'].iloc[i] < fvg_up[-2] < df['high'].iloc[i]:  # price entered gap
                    inverse_fvg_up.append(fvg_up[-2])
                else:
                    inverse_fvg_up.append(np.nan)
            else:
                inverse_fvg_up.append(np.nan)
                    
            if i > 3 and not np.isnan(fvg_down[-2]):
                if df['high'].iloc[i] > fvg_down[-2] > df['low'].iloc[i]:
                    inverse_fvg_down.append(fvg_down[-2])
                else:
                    inverse_fvg_down.append(np.nan)
            else:
                inverse_fvg_down.append(np.nan)
        
        df['fvg_up'] = [x if not np.isnan(x) else np.nan for x in fvg_up]
        df['fvg_down'] = [x if not np.isnan(x) else np.nan for x in fvg_down]
        df['inverse_fvg_up'] = inverse_fvg_up
        df['inverse_fvg_down'] = inverse_fvg_down
        
        return df

    def detect_liquidity_voids(self, df, body_ratio=2):
        """Detect liquidity voids based on body to wick ratio"""
        df = df.copy()
        df['liquidity_void'] = np.nan

        for i in range(1, len(df)):
            body = abs(df['close'].iloc[i] - df['open'].iloc[i])
            wick_total = (df['high'].iloc[i] - df['low'].iloc[i])

            if body > wick_total / body_ratio:  
                df.loc[i, 'liquidity_void'] = df['close'].iloc[i]

        return df

    def detect_displacement(self, df, multiplier=1.5):
        """Detect strong directional moves (displacement)"""
        df = df.copy()
        df['displacement_bull'] = (
            (df['close'] > df['open']) &
            ((df['close'] - df['open']) > multiplier * df['close'].diff().abs().rolling(5).mean())
        )

        df['displacement_bear'] = (
            (df['close'] < df['open']) &
            ((df['open'] - df['close']) > multiplier * df['close'].diff().abs().rolling(5).mean())
        )

        return df

    def detect_rejection_blocks(self, df):
        """Detect rejection blocks (RB)"""
        df = df.copy()

        df['rb_bull'] = (
            (df['low'] < df['low'].shift(1)) &
            (df['close'] > df['open']) &
            (df['close'] > df['open'].shift(1))
        )

        df['rb_bear'] = (
            (df['high'] > df['high'].shift(1)) &
            (df['close'] < df['open']) &
            (df['close'] < df['open'].shift(1))
        )

        return df

    def detect_mitigation_blocks(self, df):
        """Detect mitigation blocks (sweep and reversal)"""
        df = df.copy()
        df['mitigation_bull'] = (
            (df['low'] < df['low'].shift(2)) &  # sweep
            (df['close'] > df['open'])          # reversal
        )
        df['mitigation_bear'] = (
            (df['high'] > df['high'].shift(2)) &
            (df['close'] < df['open'])
        )
        return df

    def detect_judas_swing(self, df):
        """Detect Judas Swing (false breakout)"""
        df = df.copy()
        df['judas_high'] = (df['high'] > df['high'].shift(1)) & (df['close'] < df['open'])
        df['judas_low'] = (df['low'] < df['low'].shift(1)) & (df['close'] > df['open'])
        return df

    def detect_bisi_sisi(self, df):
        """Detect BISI (Buy In Sell In) and SISI patterns"""
        df = df.copy()
        df['bisi'] = (df['high'] - df['low']) > 2 * abs(df['close'] - df['open'])
        df['sisi'] = (df['high'] - df['low']) > 2 * abs(df['close'] - df['open'])
        return df

    def detect_ote(self, df, period=30):
        """Detect Optimal Trade Entry (OTE) zones"""
        df = df.copy()
        high = df['high'].rolling(period).max()
        low = df['low'].rolling(period).min()

        df['ote_buy'] = df['close'].between(
            low + 0.62 * (high - low),
            low + 0.79 * (high - low)
        )

        df['ote_sell'] = df['close'].between(
            high - 0.79 * (high - low),
            high - 0.62 * (high - low)
        )

        return df

    def detect_range_context(self, df, period=50):
        """Detect range context for market structure analysis"""
        df = df.copy()

        df['external_high'] = df['high'].rolling(period).max()
        df['external_low']  = df['low'].rolling(period).min()

        df['internal_high'] = df['high'].rolling(period//2).max()
        df['internal_low']  = df['low'].rolling(period//2).min()

        return df

    def detect_breaker_blocks(self, df):
        """Breaker blocks – failed order blocks that get swept and reverse"""
        df = df.copy()
        df['breaker_bull'] = (
            (df['high'] < df['high'].shift(1)) &
            (df['close'] > df['open'])
        )

        df['breaker_bear'] = (
            (df['low'] > df['low'].shift(1)) &
            (df['close'] < df['open'])
        )

        return df

    def detect_liquidity_zones(self, df):
        """Equal highs / equal lows or swing highs/lows clusters"""
        df = df.copy()
        df['liquidity_high'] = df['high'].rolling(10).max().shift(1)
        df['liquidity_low'] = df['low'].rolling(10).min().shift(1)
        return df

    def premium_discount(self, df, period=50):
        """Premium (>0.7 range) / Discount (<0.3 range)"""
        df = df.copy()
        range_high = df['high'].rolling(period).max()
        range_low = df['low'].rolling(period).min()
        df['pd_level'] = (df['close'] - range_low) / (range_high - range_low + 1e-8)
        df['in_premium'] = df['pd_level'] > 0.7
        df['in_discount'] = df['pd_level'] < 0.3
        return df

    def detect_inducement(self, df):
        """Inducement – wick into liquidity / OB that gets swept before reversal"""
        df = df.copy()
        df['inducement_bull'] = (df['low'] < df['low'].shift(1)) & (df['close'] > df['open'])  # Sweep low then reverse
        df['inducement_bear'] = (df['high'] > df['high'].shift(1)) & (df['close'] < df['open'])
        return df

    def detect_turtle_soup(self, df, period=20):
        """Detect Turtle Soup pattern (failed breakout)"""
        df = df.copy()
        df['turtle_soup_bull'] = (df['high'] > df['high'].rolling(period).max().shift(1)) & (df['close'] < df['open'])
        df['turtle_soup_bear'] = (df['low'] < df['low'].rolling(period).min().shift(1)) & (df['close'] > df['open'])
        return df

    def confluence_score(self, df):
        """THE GOD SCORE – this is what makes our bot elite"""
        score = pd.Series(0, index=df.index)
        
        conditions = [
            ~df['bullish_ob'].isna(),           # +3
            ~df['fvg_up'].isna(),               # +2
            ~df['inverse_fvg_up'].isna(),       # +3 (huge confluence)
            df['in_discount'],                  # +2
            df['inducement_bull'],              # +2
            df['last_choch'] == 'bull',         # +3
            df['rb_bull'],                      # +2 (new)
            df['mitigation_bull'],              # +2 (new)
            df['judas_low'],                    # +2 (new)
            df['ote_buy'],                      # +2 (new)
            df['breaker_bull']                  # +2 (new)
        ]
        
        weights = [3, 2, 3, 2, 2, 3, 2, 2, 2, 2, 2]
        score += pd.DataFrame(conditions).T.sum(axis=1) * weights  # Bullish score
        
        # Bearish score (opposite)
        bear_conditions = [
            ~df['bearish_ob'].isna(),
            ~df['fvg_down'].isna(),
            ~df['inverse_fvg_down'].isna(),
            df['in_premium'],
            df['inducement_bear'],
            df['last_choch'] == 'bear',
            df['rb_bear'],
            df['mitigation_bear'],
            df['judas_high'],
            df['ote_sell'],
            df['breaker_bear']
        ]
        score -= pd.DataFrame(bear_conditions).T.sum(axis=1) * weights  # Negative for bearish
        
        df['confluence_score'] = score.rolling(5).mean()  # Smooth it
        df['high_confluence_buy'] = df['confluence_score'] >= 8  # Increased threshold due to more conditions
        df['high_confluence_sell'] = df['confluence_score'] <= -8
        
        return df

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        """Run the full SMC engine on a DataFrame (OHLC)"""
        df = df.copy().tail(self.lookback).reset_index(drop=True)
        
        # Core market structure
        df = self.detect_market_structure(df)
        df = self.detect_order_blocks(df)
        df = self.detect_fvg(df)
        
        # New SMC patterns
        df = self.detect_liquidity_voids(df)
        df = self.detect_displacement(df)
        df = self.detect_rejection_blocks(df)
        df = self.detect_mitigation_blocks(df)
        df = self.detect_judas_swing(df)
        df = self.detect_bisi_sisi(df)
        df = self.detect_ote(df)
        df = self.detect_turtle_soup(df)
        df = self.detect_range_context(df)
        
        # Existing patterns
        df = self.detect_breaker_blocks(df)
        df = self.detect_liquidity_zones(df)
        df = self.premium_discount(df)
        df = self.detect_inducement(df)
        
        # Final confluence scoring
        df = self.confluence_score(df)
        
        return df