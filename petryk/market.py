"""Paper market. Synthetic pump.fun-style tokens so the hare can train at night
without touching a real wallet."""
import random
from dataclasses import dataclass, field

TICKERS = ["FROGO", "BLINK", "ZAP", "SHRIMP", "REEF", "GOOSE", "KOI", "NEKO",
           "PIXEL", "BOBA", "SQUID", "DRIFT", "TURBO", "FIZZ", "MOTH", "LOAF"]


@dataclass
class Token:
    symbol: str
    closes: list
    whale_net_sol: float
    mentions_per_min: float
    buy_vol: float
    sell_vol: float
    dev_sold: bool
    lp_locked: bool
    top10_pct: float
    bundle_wallets: int
    drift: float = 0.0
    vol: float = 0.11

    @property
    def price(self):
        return self.closes[-1]


@dataclass
class Fill:
    symbol: str
    sol: float
    price: float
    slippage: float
    note: str = ""


@dataclass
class Position:
    token: Token
    sol: float
    entry: float
    peak: float = 0.0
    age: int = 0


class PaperMarket:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)

    def new_token(self):
        r = self.rng
        good = r.random() < 0.45
        p0 = r.uniform(0.002, 0.03)
        drift = r.uniform(-0.004, 0.018) if good else r.uniform(-0.04, 0.006)
        closes = [p0]
        for _ in range(14):
            closes.append(closes[-1] * (1 + drift + r.gauss(0, 0.05)))
        rug = r.random() < 0.3
        return Token(
            symbol="$" + r.choice(TICKERS),
            closes=closes,
            whale_net_sol=r.gauss(4 if good else -1, 9),
            mentions_per_min=max(0, r.gauss(8 if good else 6, 4)),
            buy_vol=r.uniform(40, 120) * (1.4 if good else 0.8),
            sell_vol=r.uniform(40, 120),
            dev_sold=rug and r.random() < 0.4,
            lp_locked=not (rug and r.random() < 0.4),
            top10_pct=r.uniform(60, 95) if rug else r.uniform(15, 45),
            bundle_wallets=r.randint(8, 20) if rug and r.random() < 0.5 else r.randint(0, 4),
            drift=drift,
        )

    def tick(self, token):
        p = token.price * (1 + token.drift + self.rng.gauss(0, token.vol))
        token.closes.append(max(p, 1e-9))
        return token.price

    def buy(self, token, sol):
        slip = abs(self.rng.gauss(0.01, 0.01))
        return Fill(token.symbol, sol, token.price * (1 + slip), slip)
