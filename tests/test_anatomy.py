from petryk import Petryk
from petryk.agents import ANATOMY


def test_ten_parts_ten_agents():
    assert len(ANATOMY) == 10
    assert len({a.name for a in ANATOMY.values()}) == 10


def test_nose_vetoes_rugs():
    hare = Petryk(seed=1)
    t = hare.market.new_token()
    t.dev_sold = True
    d = hare.think(t)
    assert d.action == "BLOCK" and d.chain == ["nose"]


def test_only_paw_buys():
    hare = Petryk(seed=7)
    hare.night(200)
    for d in hare.log:
        if d.action == "BUY":
            assert d.chain[-1] == "paw"


def test_night_is_deterministic_with_seed():
    a, b = Petryk(seed=42), Petryk(seed=42)
    assert a.night(150) == b.night(150)
