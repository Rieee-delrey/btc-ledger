"""BTC Ledger bot: Steady Basket + Crash Guard.

Strategy (see STRATEGY.md for the full reasoning):
- At the first candle of each asset, deploy 33% of equity into each of
  ETH, SOL and RAY (99% deployed, 1% cash buffer) and hold.
- Crash guard: if an asset's trailing 48-candle (12h) return falls below
  -4% while we hold it, sell 100% of it. Rebuy 33% when the trailing
  48-candle return turns positive again.
- No other trades. No randomness, no clock, no network: the same input
  always produces the same output.

Books mirror the harness exactly: fills happen at the next candle's open
with a 0.3% fee; a buy/sell decided on step k fills on step k+1. The bot
tracks pending orders so it never double-buys or sells what it does not
hold. All money is integer pBTC; prices are pBTC per whole unit.
"""
import json
import sys

STEP_MS = 900_000
UNIVERSE = ("ETH", "SOL", "RAY")
START_PBTC = 10 ** 12
FEE_NUM = 9970  # 0.3% fee: keep 99.70%
LOOKBACK = 48
EXIT_RET = -0.04
BUY_PCT = 33
HOLD = '{"action":"hold"}'


class Books:
    """Our own portfolio, from the bot's point of view."""

    def __init__(self):
        self.btc = START_PBTC
        self.qty = {a: 0 for a in UNIVERSE}
        self.pending = {}  # asset -> ("buy"/"sell", amount, t)
        self.latest = {}
        self.closes = {a: [] for a in UNIVERSE}  # close history (pBTC)
        self.t = 0

    def equity(self):
        e = self.btc
        for a, q in self.qty.items():
            if q > 0:
                e += (q * self.latest[a]) // 10 ** 12
        return e

    def note_line(self, cd):
        """Settle any fill due on this line, then record the close."""
        a, t = cd["asset"], cd["t"]
        pend = self.pending.get(a)
        if pend is not None:
            side, amount, pt = pend
            if t == pt + STEP_MS:
                fill = int(cd["open"])
                if side == "buy":
                    q = ((amount * FEE_NUM // 10_000) * 10 ** 12) // fill
                    if q > 0:
                        self.btc -= amount
                        self.qty[a] += q
                else:
                    gross = (amount * fill) // 10 ** 12
                    self.btc += gross * FEE_NUM // 10_000
                    self.qty[a] -= amount
            del self.pending[a]
        self.latest[a] = int(cd["close"])
        self.closes[a].append(int(cd["close"]))

    def buy(self, asset, pct):
        e = self.equity()
        want = e * pct // 100
        waiting = sum(v[1] for v in self.pending.values() if v[0] == "buy")
        if want > self.btc - waiting or want <= 0:
            return HOLD
        self.pending[asset] = ("buy", want, self.t)
        return json.dumps({"action": "buy", "pct": pct}, separators=(",", ":"))

    def sell(self, asset, pct):
        e = self.equity()
        want = e * pct // 100
        selling = sum(
            v[1] for k, v in self.pending.items() if v[0] == "sell" and k == asset
        )
        left = self.qty[asset] - selling
        if left <= 0:
            return HOLD
        q = (want * 10 ** 12) // self.latest[asset]
        if q == 0:
            return HOLD
        self.pending[asset] = ("sell", min(q, left), self.t)
        return json.dumps({"action": "sell", "pct": pct}, separators=(",", ":"))


def decide(books, cd):
    a = cd["asset"]
    hist = books.closes[a]
    # First candle of the asset: deploy the basket leg.
    if len(hist) == 1 and books.qty[a] == 0 and a not in books.pending:
        return books.buy(a, BUY_PCT)
    if len(hist) < LOOKBACK + 1:
        return HOLD
    ret = hist[-1] / hist[-LOOKBACK - 1] - 1
    held = books.qty[a] > 0 or (
        a in books.pending and books.pending[a][0] == "buy"
    )
    if ret < EXIT_RET and books.qty[a] > 0:
        return books.sell(a, 100)
    if ret > 0 and not held:
        return books.buy(a, BUY_PCT)
    return HOLD


def main():
    books = Books()
    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            cd = json.loads(line)
            asset = cd["asset"]
            if asset not in UNIVERSE:
                print(HOLD, flush=True)
                continue
            books.t = int(cd["t"])
            books.note_line(cd)
            print(decide(books, cd), flush=True)
        except Exception:
            print(HOLD, flush=True)


if __name__ == "__main__":
    main()
