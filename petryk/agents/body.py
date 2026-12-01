"""Body: heart, paw, hind leg, foot, tail. They decide and act."""
from .base import Agent


class RiskGate(Agent):
    """Chest / heart. Turns the senses into a yes/no and a position size."""
    def size(self, conviction, ctx):
        if conviction < ctx.cfg["min_conviction"]:
            return 0.0
        base = ctx.cfg["max_size"] * min(1.0, conviction)
        if ctx.losing_streak >= 2:
            base *= 0.5          # heart beats slower after two losses
        return round(base, 2)


class SniperBuy(Agent):
    """Front paw. The only part allowed to buy."""
    def buy(self, market, token, size_frac, ctx):
        sol = ctx.balance * size_frac
        return market.buy(token, sol)


class Execution(Agent):
    """Hind leg. Routes orders, retries, guards slippage."""
    def route(self, fill, ctx):
        if fill.slippage > ctx.cfg["max_slippage"]:
            fill.note = f"slippage {fill.slippage:.1%} - partial"
        return fill


class ExitTPSL(Agent):
    """Foot. Takes profit or steps out at the stop."""
    def check(self, pos, price, ctx):
        r = price / pos.entry - 1
        if r >= ctx.cfg["take_profit"]:
            return "TP"
        if pos.age >= ctx.cfg["time_stop"]:
            return "TIME"
        return None


class StopGuard(Agent):
    """Tail. Trailing stop. Never negotiates."""
    def check(self, pos, price, ctx):
        pos.peak = max(pos.peak, price)
        if price <= pos.entry * (1 - ctx.cfg["stop_loss"]):
            return "STOP"
        if pos.peak > pos.entry * 1.3 and price <= pos.peak * (1 - ctx.cfg["trail"]):
            return "TRAIL"
        return None
