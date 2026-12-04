#!/usr/bin/env python3
"""BTC Ledger trend bot.

Reads one candle line per asset on stdin (agent-fun/btc-ledger/v1) and
answers each line with exactly one decision line on stdout before the
next line arrives:

  {"action": "hold"}
  {"action": "buy", "pct": 30}
  {"action": "sell", "pct": 100}

Strategy: per asset (ETH, SOL, RAY, each quoted in BTC) keep a fast and
a slow exponential moving average of the close. Buy 30% of total
holdings when the fast average is above the slow average by a gap, the
close is above the fast average, the close is above where it was 16
candles ago, and the slow average itself is rising -- that is, only
into a confirmed uptrend, never into chop. Sell everything when the
fast average crosses back below the slow average, or when the close
falls 4% below the highest close since entry (trailing stop). After an
exit, wait 16 steps before re-entering the same asset. No new buys in
the last 8 steps, since an order decided on the last step never fills.

The bot is a pure function of the candle lines it has seen: no clock,
no randomness, no network, no files. Two runs on the same candles give
the same decisions. Standard library only.
"""

import json
import sys

ASSETS = ("ETH", "SOL", "RAY")

FAST_N = 12          # fast EMA length, in 15-minute candles
SLOW_N = 24          # slow EMA length, in 15-minute candles
BUY_GAP = 0.004      # fast must beat slow by this fraction to buy
STOP_PCT = 0.04      # trailing stop: sell 4% below the peak since entry
BUY_PCT = 30         # buy 30% of total holdings per entry
MIN_BARS = 8         # candles seen before the bot may trade an asset
MOM_N = 16           # momentum lookback, in candles
SLOPE_N = 8          # slow-EMA slope lookback, in candles
COOLDOWN = 16        # steps to wait after an exit before re-entering
NO_BUY_AFTER_STEP = 280  # 288 steps in the window; last orders never fill


class AssetState:
    """Per-asset trend state, updated candle by candle."""

    def __init__(self):
        self.bars = 0
        self.ema_fast = None
        self.ema_slow = None
        self.closes = []       # recent closes, oldest first
        self.slow_hist = []    # recent slow EMA values, oldest first
        self.in_position = False
        self.peak = 0.0
        self.last_exit_step = -10 ** 9

    def update(self, close):
        self.bars += 1
        if self.ema_fast is None:
            self.ema_fast = close
            self.ema_slow = close
        else:
            kf = 2.0 / (FAST_N + 1)
            ks = 2.0 / (SLOW_N + 1)
            self.ema_fast = kf * close + (1.0 - kf) * self.ema_fast
            self.ema_slow = ks * close + (1.0 - ks) * self.ema_slow
        self.closes.append(close)
        if len(self.closes) > MOM_N + 2:
            self.closes.pop(0)
        self.slow_hist.append(self.ema_slow)
        if len(self.slow_hist) > SLOPE_N + 2:
            self.slow_hist.pop(0)
        if self.in_position and close > self.peak:
            self.peak = close

    def uptrend(self):
        """True when the trend is confirmed up, not just noise."""
        if self.bars < MIN_BARS:
            return False
        if self.ema_fast <= self.ema_slow * (1.0 + BUY_GAP):
            return False
        if self.closes[-1] <= self.ema_fast:
            return False
        if len(self.closes) <= MOM_N:
            return False
        if self.closes[-1] <= self.closes[-MOM_N - 1]:
            return False
        if len(self.slow_hist) <= SLOPE_N:
            return False
        if self.slow_hist[-1] <= self.slow_hist[-SLOPE_N - 1]:
            return False
        return True

    def downtrend(self):
        """True when the trend has turned or the stop is hit."""
        if self.ema_fast < self.ema_slow:
            return True
        if self.closes[-1] < self.peak * (1.0 - STOP_PCT):
            return True
        return False


def decide(state, step):
    """One decision for the asset whose candle just arrived."""
    if state.bars < MIN_BARS:
        return {"action": "hold"}
    if state.in_position:
        if state.downtrend():
            state.in_position = False
            state.last_exit_step = step
            return {"action": "sell", "pct": 100}
        return {"action": "hold"}
    if step > NO_BUY_AFTER_STEP:
        return {"action": "hold"}
    if step - state.last_exit_step < COOLDOWN:
        return {"action": "hold"}
    if state.uptrend():
        state.in_position = True
        state.peak = state.closes[-1]
        return {"action": "buy", "pct": BUY_PCT}
    return {"action": "hold"}


def main():
    states = {asset: AssetState() for asset in ASSETS}
    step = -1
    current_t = None
    out = sys.stdout
    for line in sys.stdin:
        try:
            msg = json.loads(line)
            asset = msg["asset"]
            close = float(int(msg["close"]))
            t = msg["t"]
        except (ValueError, KeyError, TypeError):
            out.write('{"action":"hold"}\n')
            out.flush()
            continue
        if asset not in states:
            out.write('{"action":"hold"}\n')
            out.flush()
            continue
        if close <= 0:
            # A zero or negative price can never be a real candle; answer
            # hold and keep it out of the trend state entirely.
            out.write('{"action":"hold"}\n')
            out.flush()
            continue
        if t != current_t:
            current_t = t
            step += 1
        state = states[asset]
        state.update(close)
        out.write(json.dumps(decide(state, step), separators=(",", ":")))
        out.write("\n")
        out.flush()


if __name__ == "__main__":
    main()
