"""The hare itself: wires ten agents into one body and runs the night."""
from dataclasses import dataclass, field

from .agents import ANATOMY, SENSES
from .market import PaperMarket, Position

DEFAULTS = {
    "start_balance": 40.0,
    "whale_exit_sol": 15,
    "max_top10_pct": 60,
    "max_bundle_wallets": 8,
    "min_conviction": 0.35,
    "max_size": 0.57,
    "max_slippage": 0.03,
    "take_profit": 0.6,
    "stop_loss": 0.18,
    "trail": 0.15,
    "time_stop": 20,
}


@dataclass
class Decision:
    token: str
    action: str           # BUY / BLOCK / SKIP / SELL / STOP
    size: float = 0.0
    pnl: float = 0.0
    chain: list = field(default_factory=list)   # body parts that lit up, in order
    note: str = ""


class Ctx:
    def __init__(self, cfg):
        self.cfg = cfg
        self.balance = cfg["start_balance"]
        self.losing_streak = 0


class Petryk:
    def __init__(self, cfg=None, seed=None):
        self.cfg = {**DEFAULTS, **(cfg or {})}
        self.ctx = Ctx(self.cfg)
        self.market = PaperMarket(seed)
        self.parts = ANATOMY
        self.log = []

    # ---- senses -> heart -------------------------------------------------
    def think(self, token):
        signals = [self.parts[p].sense(token, self.ctx) for p in SENSES]
        veto = next((s for s in signals if s.veto), None)
        if veto:
            return Decision(token.symbol, "BLOCK", chain=["nose"], note=veto.note)
        wsum = sum(self.parts[s.part].weight for s in signals)
        conviction = sum(s.score * self.parts[s.part].weight for s in signals) / wsum
        size = self.parts["chest"].size(conviction, self.ctx)
        chain = ["ear_b", "ear_f", "whisk", "eye", "chest"]
        if size <= 0:
            return Decision(token.symbol, "SKIP", chain=chain, note=f"conviction {conviction:.2f}")
        best = max(signals, key=lambda s: s.score)
        return Decision(token.symbol, "BUY", size=size, chain=chain + ["paw"], note=best.note)

    # ---- paw -> leg -> foot / tail ---------------------------------------
    def trade(self, token, d):
        fill = self.parts["paw"].buy(self.market, token, d.size, self.ctx)
        fill = self.parts["haunch"].route(fill, self.ctx)
        self.ctx.balance -= fill.sol
        pos = Position(token, fill.sol, fill.price, peak=fill.price)
        while True:
            price = self.market.tick(token)
            pos.age += 1
            why = self.parts["tail"].check(pos, price, self.ctx)
            part = "tail"
            if not why:
                why = self.parts["foot"].check(pos, price, self.ctx)
                part = "foot"
            if why:
                back = pos.sol * price / pos.entry
                pnl = back - pos.sol
                self.ctx.balance += back
                self.ctx.losing_streak = self.ctx.losing_streak + 1 if pnl < 0 else 0
                act = "STOP" if part == "tail" else "SELL"
                chain = ["chest", "tail", "foot"] if act == "STOP" else ["eye", "haunch", "foot"]
                return Decision(token.symbol, act, pnl=pnl, chain=chain, note=why)

    def step(self):
        token = self.market.new_token()
        d = self.think(token)
        self.log.append(d)
        if d.action == "BUY":
            self.log.append(self.trade(token, d))
        return self.log[-1]

    def night(self, steps=300):
        for _ in range(steps):
            self.step()
        return self.ctx.balance

    def stats(self):
        exits = [d for d in self.log if d.action in ("SELL", "STOP")]
        wins = [d for d in exits if d.pnl > 0]
        return {
            "balance": round(self.ctx.balance, 2),
            "trades": len(exits),
            "wins": len(wins),
            "rugs_blocked": sum(d.action == "BLOCK" for d in self.log),
            "best": round(max((d.pnl for d in exits), default=0), 2),
            "worst": round(min((d.pnl for d in exits), default=0), 2),
        }
