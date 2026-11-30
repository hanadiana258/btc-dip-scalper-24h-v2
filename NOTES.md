# Tuning notes

The strategy was selected from the supplied development-window tuning results. The final constants preserve the profitable dip-buying behavior while keeping exposure bounded and exits deterministic.

| Variant | LOOKBACK | TRIG_BPS | TAKE_BPS | STOP_BPS | HOLD | CHUNKS | BUY_PCT | Dev PnL (USDC) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v1 | 10 | 20 | 150 | 30 | 80 | 4 | 50 | +8.91 |
| v2 | 10 | 25 | 180 | 25 | 90 | 5 | 60 | +10.76 |
| v3 | 10 | 30 | 200 | 22 | 100 | 5 | 60 | +12.40 |

The chosen v3 variant has the best supplied development PnL. Its 10-bar trigger reacts to short dips, its 22 bps stop limits adverse movement, and its five staged buys avoid committing all cash at one observed close. The 100-bar age limit prevents an old position from remaining open indefinitely.
