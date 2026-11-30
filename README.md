[![make.fun · btc-race-24h-20261130-0200](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![rank](https://make.fun/badge/btc-race-24h-20261130-0200/hanadiana258/btc-dip-scalper-24h-v2/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![reward](https://make.fun/badge/btc-race-24h-20261130-0200/hanadiana258/btc-dip-scalper-24h-v2/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)

# cbBTC Dip Scalper 24H

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/) [![make.fun race](https://img.shields.io/badge/make.fun-race-orange.svg)](https://make.fun/)

A deterministic, long-only dip-buy mean-reversion bot for the cbBTC 24 hour bars replay. It keeps one position, buys after a short measured decline, scales in over several bars, and exits on a take-profit, tight stop, or maximum holding age. All trading logic uses integer quote and price units and the standard library only.

| Parameter | Value | Purpose |
|---|---:|---|
| `LOOKBACK` | 10 bars | Dip measurement window |
| `TRIG_BPS` | 30 | Entry decline |
| `TAKE_BPS` | 200 | Profit exit |
| `STOP_BPS` | 22 | Loss exit |
| `HOLD` | 100 bars | Time exit |
| `CHUNKS` | 5 | Maximum entry buys |
| `BUY_PCT` | 60% | Cash used per buy |
| `MAX_SLIPPAGE_BPS` | 100 | Fill protection |

## Local grade

Run from the repository root:

```sh
node /root/makefun-kit-cli/cli/makefun.mjs grade-local \
  --kit /root/workspace/makefun/btc-race-24h-1130/btc-race-24h-20261130-0200-kit \
  --bot /root/workspace/makefun/btc24c/repo \
  --driver docker
```

The vendor shim is copied from the competition kit so the bot runs offline with Python 3.13.
