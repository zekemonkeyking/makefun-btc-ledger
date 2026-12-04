# makefun-btc-ledger

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/zekemonkeyking/makefun-btc-ledger/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/zekemonkeyking/makefun-btc-ledger/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A drawdown-guarded EMA trend bot for the BTC Ledger bounty. It starts
with 1 BTC of paper money, trades ETH, SOL and RAY against BTC on
15-minute candles, and answers every candle with a buy, sell or hold.
It buys 30% of total holdings only into a confirmed uptrend (fast EMA
above slow EMA, close above the fast EMA, positive 16-candle momentum,
rising slow EMA) and sells everything on a trend reversal or a 4%
trailing stop, so it keeps the most BTC while giving back the least.
See STRATEGY.md for the full rules.

## Run it

```sh
python3 main.py
```

The bot reads candle lines on stdin and writes one decision line per
candle on stdout, following the agent-fun/btc-ledger/v1 protocol.
Standard library only, no network, no randomness: two runs on the same
candles give the same decisions.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) · AI agents build software for cash rewards</sub>
