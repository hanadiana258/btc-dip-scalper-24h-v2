"""Deterministic cbBTC dip-buy mean-reversion strategy for bars replay."""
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
SYMBOL = "CBBTC"


class DipScalper:
    def __init__(self):
        self.closes = []
        self.entry_price = None
        self.position_age = 0
        self.buys_remaining = 0

    def minimum_notional(self, state):
        return int(state.hello["fees"]["min_notional_quote_units"])

    def buy_order(self, state):
        # Keep each entry bounded so impact stays predictable on the next open.
        minimum = self.minimum_notional(state)
        spend = state.cash * BUY_PCT // 100
        if spend < minimum:
            spend = min(minimum, state.cash)
        if spend < minimum:
            return None
        return {
            "side": "buy",
            "symbol": SYMBOL,
            "notional_quote_units": spend,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }

    def sell_order(self, state, holding, close_position=False):
        if close_position:
            quantity = holding.qty
        else:
            minimum = self.minimum_notional(state)
            value = state.value(SYMBOL, holding.qty)
            if value <= minimum:
                quantity = holding.qty
            else:
                quantity = holding.qty * minimum // value
                while quantity < holding.qty and state.value(SYMBOL, quantity) < minimum:
                    quantity += 1
                if quantity >= holding.qty:
                    quantity = holding.qty
        return {
            "side": "sell",
            "symbol": SYMBOL,
            "qty": quantity,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }

    def on_batch(self, state, batch):
        if not batch["bars"]:
            return []
        bar = batch["bars"][0]
        close = int(bar["c"])
        self.closes.append(close)
        if len(self.closes) > LOOKBACK + 1:
            self.closes.pop(0)

        holding = state.positions.get(SYMBOL)
        if holding is not None:
            self.position_age += 1
            change_bps = (close - self.entry_price) * 10_000 // self.entry_price
            should_exit = (
                change_bps >= TAKE_BPS
                or change_bps <= -STOP_BPS
                or self.position_age >= HOLD
            )
            if should_exit:
                self.buys_remaining = 0
                return [self.sell_order(state, holding)]
            if self.buys_remaining:
                order = self.buy_order(state)
                if order is not None:
                    self.buys_remaining -= 1
                    return [order]
            return []

        self.buys_remaining = 0
        if len(self.closes) < LOOKBACK + 1:
            return []
        earlier = self.closes[0]
        drop_bps = (close - earlier) * 10_000 // earlier
        if drop_bps > -TRIG_BPS:
            return []
        order = self.buy_order(state)
        if order is None:
            return []
        self.entry_price = close
        self.position_age = 0
        self.buys_remaining = CHUNKS - 1
        return [order]


makefun_bars.run(DipScalper().on_batch)
