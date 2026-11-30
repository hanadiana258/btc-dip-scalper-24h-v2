"""cbBTC dip-buying replay bot."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

LOOKBACK = 10
TRIG_BPS = 30
TAKE_BPS = 200
STOP_BPS = 22
HOLD = 100
CHUNKS = 5
MAX_SLIPPAGE_BPS = 100
BUY_PCT = 60


class DipScalper:
    def __init__(self):
        self.history = []
        self.entry_price = None
        self.age = 0
        self.chunks_left = 0
        self.sequence = 0

    def _buy_order(self, state, cash):
        amount = cash * BUY_PCT // 100
        minimum = int(state.hello["fees"]["min_notional_quote_units"])
        amount = min(cash, max(amount, minimum))
        if amount < minimum or amount <= 0:
            return None
        self.sequence += 1
        return {
            "side": "buy",
            "client_id": f"dip-buy-{self.sequence}",
            "symbol": "CBBTC",
            "notional_quote_units": amount,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }

    def _sell_order(self, state, holding):
        self.sequence += 1
        return {
            "side": "sell",
            "client_id": f"dip-sell-{self.sequence}",
            "symbol": "CBBTC",
            "qty": holding.qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }

    def on_batch(self, state, batch):
        bar = next((item for item in batch["bars"] if item["symbol"] == "CBBTC"), None)
        if bar is None:
            return []
        close = int(bar["c"])
        self.history.append(close)
        if len(self.history) > LOOKBACK + 1:
            del self.history[0]

        holding = state.positions.get("CBBTC")
        if holding is not None and holding.qty > 0:
            self.age += 1
            change_bps = (close - self.entry_price) * 10000 // self.entry_price
            if change_bps >= TAKE_BPS or change_bps <= -STOP_BPS or self.age >= HOLD:
                self.entry_price = None
                self.age = 0
                self.chunks_left = 0
                return [self._sell_order(state, holding)]
            if self.chunks_left > 0:
                order = self._buy_order(state, state.cash)
                if order is not None:
                    self.chunks_left -= 1
                    return [order]
            return []

        if len(self.history) == LOOKBACK + 1:
            old = self.history[0]
            drop_bps = (close - old) * 10000 // old
            if drop_bps <= -TRIG_BPS:
                order = self._buy_order(state, state.cash)
                if order is not None:
                    self.entry_price = close
                    self.age = 0
                    self.chunks_left = CHUNKS - 1
                    return [order]
        return []


strategy = DipScalper()
makefun_bars.run(strategy.on_batch)
