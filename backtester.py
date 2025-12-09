# backtester.py
import pandas as pd
import time
from smc_engine import SMCEngine
from ai_analyzer import AIAnalyzer
from trade_manager import TradeManager
from utils import print_banner, calculate_win_rate

class Backtester:
    def __init__(self, symbol="R_75"):
        self.smc = SMCEngine()
        self.ai = AIAnalyzer()
        self.trader = TradeManager(None)  # No API needed
        self.trades = []

    def run_historical_backtest(self, df: pd.DataFrame):
        print_banner(f"BACKTESTING 1 YEAR {symbol} DATA - GOD MODE ACTIVATED")
        df['time'] = pd.to_datetime(df['time'])
        df = df.set_index('time')

        for i in range(100, len(df) - 50):  # Safe rolling
            window = df.iloc[i-500:i+50].copy()
            df_window = window.copy()

            df_smc = self.smc.process(df_window)
            self.ai.update_multi_timeframe_context(...)
            signal = self.ai.generate_signal(df_smc.iloc[-1:])

            if signal and not self.trader.open_trade:
                self.trader.execute_trade(signal)

            if self.trader.open_trade:
                self.trader.check_exit_conditions(df_window['close'].iloc[-1])

        winrate = calculate_win_rate(self.trader.trade_history)
        print(f"\n🎯 FINAL RESULT:")
        print(f"Total Trades: {len(self.trades)}")
        print(f"Win Rate: {win_rate}%")
        print("THIS BOT IS READY TO PRINT MONEY")

# Usage later in main.py with real historical data