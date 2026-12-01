"""Head: ears, eye, nose, whiskers. The senses. They look, they never trade."""
from .base import Agent


class WhaleRadar(Agent):
    """Back ear. Listens for large wallets entering or leaving."""
    def sense(self, t, ctx):
        flow = t.whale_net_sol
        if flow < -ctx.cfg["whale_exit_sol"]:
            return self.sig(-0.9, f"whale out {flow:+.1f} SOL")
        return self.sig(min(1.0, flow / 20), f"whale flow {flow:+.1f} SOL")


class XSentiment(Agent):
    """Front ear. Reads mentions velocity on X."""
    def sense(self, t, ctx):
        v = t.mentions_per_min
        return self.sig((v - 4) / 10, f"{v:.0f} mentions/min")


class ChartVision(Agent):
    """Eye. Reads the last candles: trend and how stretched price is."""
    def sense(self, t, ctx):
        c = t.closes[-12:]
        if len(c) < 6:
            return self.sig(0, "not enough candles")
        trend = (c[-1] - c[0]) / c[0]
        stretch = (c[-1] - min(c)) / min(c)
        score = trend * 4 - max(0, stretch - 0.6) * 2
        return self.sig(score, f"trend {trend:+.0%}, stretch {stretch:.0%}")


class RugSniff(Agent):
    """Nose. Hard filters. One bad smell and the paw never moves."""
    def sense(self, t, ctx):
        cfg = ctx.cfg
        if t.dev_sold:
            return self.sig(-1, "dev sold before", veto=True)
        if not t.lp_locked:
            return self.sig(-1, "LP unlocked", veto=True)
        if t.top10_pct > cfg["max_top10_pct"]:
            return self.sig(-1, f"top 10 hold {t.top10_pct:.0f}%", veto=True)
        if t.bundle_wallets >= cfg["max_bundle_wallets"]:
            return self.sig(-1, f"sniper bundle · {t.bundle_wallets} wallets", veto=True)
        return self.sig(0.3, "clean")


class VolumeFlow(Agent):
    """Whiskers. Feels buy/sell pressure in the tape."""
    def sense(self, t, ctx):
        r = t.buy_vol / max(1e-9, t.buy_vol + t.sell_vol)
        return self.sig((r - 0.5) * 3, f"buy share {r:.0%}")
