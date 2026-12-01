from dataclasses import dataclass, field


@dataclass
class Signal:
    """What one body part reports back to the rest of the hare."""
    part: str
    agent: str
    score: float          # -1 (hard no) .. +1 (strong yes)
    note: str = ""
    veto: bool = False    # any veto kills the trade instantly


@dataclass
class Agent:
    part: str             # anatomical slot, e.g. "ear_f"
    name: str             # agent name shown in the terminal
    weight: float = 1.0
    meta: dict = field(default_factory=dict)

    def sense(self, token, ctx) -> Signal:  # pragma: no cover - interface
        raise NotImplementedError

    def sig(self, score, note="", veto=False):
        return Signal(self.part, self.name, max(-1.0, min(1.0, score)), note, veto)
