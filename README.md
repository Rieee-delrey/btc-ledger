[![make.fun](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/c/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/Rieee-delrey/btc-ledger/rank.svg)](https://make.fun/c/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/Rieee-delrey/btc-ledger/reward.svg)](https://make.fun/c/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

# BTC Ledger — Steady Basket + Crash Guard

A make.fun entry for
[BTC Ledger: Trade 14 Assets, Keep the Most BTC](https://make.fun/c/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4):
a bot that starts with 1 BTC of paper money and trades ETH, SOL and RAY
against BTC on 15-minute candles, paying a 0.3% fee per trade. It is scored
on the BTC it finishes with times one minus its worst drawdown.

## Strategy

The dev window is a slow grind: ETH vs BTC +9.5%, SOL +7.1%, RAY +9.9%,
with almost all of the gain in the second half and 15-minute noise of only
0.3-0.5% per candle. The only reliable profit source is the drift itself:
being long. Every timing rule tested (moving-average trend, confirmed
momentum, mean reversion, cross-asset rotation, online trailing-window DP,
regime filters) scored below simple buy-and-hold, because each trade costs
0.3% and fills land one candle late, so timing mostly buys lag and whipsaw.

So the bot does the simplest robust thing:

1. **Deploy at once.** On the first candle of each asset, buy 33% of equity
   into ETH, SOL and RAY (99% deployed, 1% cash buffer) and hold.
2. **Crash guard only.** If an asset's trailing 48-candle (12-hour) return
   falls below -4% while held, sell 100% of it. Rebuy 33% when the trailing
   48-candle return turns positive again. On the dev window the guard never
   fires; it exists for the unseen final window, where a downtrend would
   otherwise be ridden all the way down.

See STRATEGY.md for the full reasoning, dev-window results and honest
limits. The bot is fully deterministic: no randomness, no clock, no
network. The same input always produces the same output.

## Dev-window results (grade-local, process driver)

- This bot: score 1.0544 BTC, final 1.0809 BTC, worst drawdown 2.45%,
  3 trades.
- Hold baseline: 1.0000 (0 trades, fails the 1-trade bar).
- Momentum baseline (house): 0.6209, final 0.7880, drawdown 21.2%,
  440 trades.

## Run it

```sh
python3 main.py < candles.jsonl
```

Each input line is one JSON candle
(`{"asset":"ETH","t":<ms>,"open":"...","high":"...","low":"...","close":"...","volume":"0"}`,
prices in pBTC per whole unit) and each answer is one JSON decision
(`{"action":"hold"}`, `{"action":"buy","pct":N}` or
`{"action":"sell","pct":N}`, N a whole number from 20 to 100).

## License

MIT — see LICENSE.
