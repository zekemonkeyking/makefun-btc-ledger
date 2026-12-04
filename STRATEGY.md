# Strategy

## Goal

Keep the most BTC. The score is final BTC times one minus the worst
drawdown, so the bot must do two things at once: catch real uptrends in
ETH, SOL and RAY (each quoted in BTC) and refuse to bleed in chop.

## Signals

Each asset gets its own fast EMA (12 candles) and slow EMA (24 candles)
over the close, in pBTC. A candle is 15 minutes, so the fast average
covers about 3 hours and the slow one about 6 hours.

**Buy 30% of total holdings** when all of these hold:

- the fast EMA is above the slow EMA by at least 0.4%;
- the close is above the fast EMA;
- the close is above where it was 16 candles ago (momentum);
- the slow EMA is higher than it was 8 candles ago (the trend itself
  is rising, not just a bounce);
- the asset has not been exited in the last 16 steps (cooldown);
- at least 8 candles of the asset have been seen.

Only one position per asset at a time. A buy is 30% of total holdings,
so with three assets the bot can deploy up to 90% and always keeps a
BTC reserve.

**Sell 100%** (close the whole position) when either happens:

- the fast EMA crosses back below the slow EMA; or
- the close falls 4% below the highest close since entry (trailing
  stop, to cap the drawdown the score penalises).

## What it does not do

- No buys in the last 8 steps: an order decided on the last step never
  fills, and a late entry pays two fees for one candle of exposure.
- No averaging down, no leverage, no second entry into an asset it
  already holds.
- No clock, no randomness, no network, no files: the decision is a
  pure function of the candles seen so far, so two runs on the same
  candles give the same answers.

## Why this shape

On the practice window (1–4 Dec 2026) the first half was flat chop
and the second half a steady +8–9% rally in all three assets. The
momentum and slow-EMA-slope filters keep the bot almost flat through
the chop (one small trade, drawdown under 1%) and let it ride the
rally, finishing near 1.056 BTC with a worst drawdown near 1.8% in
local replay. The same filters also keep losses small when the series
is reversed into a downtrend.
