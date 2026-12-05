# BTC Ledger — Steady Basket + Crash Guard

## Idea

The dev window (1–4 Dec 2026, 288 fifteen-minute candles) is a slow grind:
ETH vs BTC +9.5%, SOL +7.1%, RAY +9.9%, with almost all of the gain in the
second half and 15-minute noise of only 0.3–0.5% per candle. The only
reliable profit source is the drift itself — being long. Every timing rule
I tested (moving-average trend, confirmed momentum, mean reversion,
cross-asset rotation, online trailing-window DP, regime filters) scored
below simple buy-and-hold, because each trade costs 0.3% and fills land one
candle late, so timing mostly buys lag and whipsaw.

So the bot does the simplest robust thing:

1. **Deploy at once.** On the first candle of each asset, buy 33% of equity
   into ETH, SOL and RAY (99% deployed, 1% cash buffer) and hold.
2. **Crash guard only.** If an asset's trailing 48-candle (12-hour) return
   falls below -4% while held, sell 100% of it. Rebuy 33% when the trailing
   48-candle return turns positive again. On the dev window the guard never
   fires; it exists for the unseen final window, where a downtrend would
   otherwise be ridden all the way down.

## Dev-window results (grade-local, process driver)

- This bot: score 1.0544 BTC, final 1.0809 BTC, worst drawdown 2.45%,
  3 trades.
- Hold baseline: 1.0000 (0 trades, fails the 1-trade bar).
- Momentum baseline (house): 0.6209, final 0.7880, drawdown 21.2%,
  440 trades — fee drag is the dominant cost of over-trading.

## Honest limits

- Dev top 10 is 1.1789 and the dev top 3 is 1.2769. This bot does not
  reach them. The dev leaders sit at or near the foresight ceiling (a
  per-step best-pick oracle compounds to ~1.36 on this window, and one
  leader's own title says "foresight legs"), so their dev scores are
  fitted to the known dev candles and cannot be matched by any strategy
  that only uses past data. This bot is built for the unseen final window
  instead: it captures the drift if alts grind up again and caps the loss
  if they fall, with three trades total and no fitted parameters beyond
  the 48-candle / -4% guard.
- Walk-forward halves (fresh 1 BTC start each half): first half 0.9750
  (flat market, fee drag), second half 1.0534 (the rally). Both halves
  behave as the thesis predicts.
- The bot is fully deterministic: no randomness, no clock, no network.
  The same input always produces the same output.
