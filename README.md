<p align="center">
  <img src="petryk-assets/assets/banner.png" alt="PETRYK - one hare. 10 agents.">
</p>

<p align="center">
  <img src="petryk-assets/assets/demo.gif" width="420" alt="PETRYK terminal demo">
</p>

---

Most bots are one brain doing everything. PETRYK is a body.

The ears listen, the eye reads, the nose refuses, the heart decides, the paw buys, the tail cuts. No part can do another part's job, and only one part is allowed to touch money.

## Anatomy

| Part | Agent | Job |
|---|---|---|
| back ear | `WHALE RADAR` | net SOL flow from large wallets, flags whale exits |
| front ear | `X SENTIMENT` | mentions per minute on X |
| eye | `CHART VISION` | trend over the last 12 candles, penalises overstretched pumps |
| nose | `RUG SNIFF` | hard veto: dev sold, LP unlocked, top-10 concentration, sniper bundles |
| whiskers | `VOLUME FLOW` | buy share of the tape |
| heart | `RISK GATE` | turns the senses into conviction and a position size, slows down after losses |
| front paw | `SNIPER · BUY` | the only part allowed to buy |
| hind leg | `EXECUTION` | routing and slippage guard |
| foot | `EXIT · TP/SL` | take profit and time stop |
| tail | `STOP GUARD` | hard stop and trailing stop, never negotiates |

## How a trade travels through the body

```
BUY    ears  >  whiskers  >  eye  >  heart  >  paw
SELL   eye   >  hind leg  >  foot
STOP   heart >  tail      >  foot
BLOCK  nose
```

If the nose says no, nothing else even wakes up.

## Quickstart

```bash
git clone https://github.com/rgkdegen/petryk
cd petryk
pip install -e .

petryk                    # one paper night, live log
petryk --seed 1 --fast    # reproducible night, no delay
petryk --quiet            # summary only
```

Sample output:

```
STOP  $SQUID        -2.01   [heart > tail > foot]  STOP
BLOCK $KOI           skip   [nose]  dev sold before
BLOCK $LOAF          skip   [nose]  top 10 hold 85%
BLOCK $MOTH          skip   [nose]  LP unlocked
SELL  $KOI          +7.71   [eye > hind leg > foot]  TP

$40.00 -> $316.15 · 35 trades · 23 wins · 91 rugs blocked · best +51.71 · worst -20.87
```

Not every night is green. Run a few seeds and watch the heart cut size after a losing streak.

## Use it in code

```python
from petryk import Petryk

hare = Petryk({"start_balance": 40, "take_profit": 0.6, "stop_loss": 0.18}, seed=5252)
hare.night(300)
print(hare.stats())

for d in hare.log[-5:]:
    print(d.action, d.token, d.chain, d.note)
```

## Add your own body part

Every agent is a small class with one method. Write a new sense, give it a slot, and the heart starts weighing it.

```python
from petryk.agents import Agent, ANATOMY, SENSES

class Teeth(Agent):
    """Bites only tokens older than 10 candles."""
    def sense(self, t, ctx):
        return self.sig(0.4 if len(t.closes) > 10 else -1, f"{len(t.closes)} candles")

ANATOMY["teeth"] = Teeth("teeth", "AGE BITE", weight=0.6)
SENSES.append("teeth")
```

## Config

| key | default | what it does |
|---|---|---|
| `start_balance` | 40 | paper SOL-equivalent to start with |
| `min_conviction` | 0.35 | heart threshold to buy |
| `max_size` | 0.57 | max share of balance per trade |
| `take_profit` | 0.6 | foot sells at +60% |
| `stop_loss` | 0.18 | tail cuts at -18% |
| `trail` | 0.15 | trailing stop after +30% |
| `time_stop` | 20 | candles before the foot walks away |
| `max_top10_pct` | 60 | nose veto on holder concentration |
| `max_bundle_wallets` | 8 | nose veto on sniper bundles |

## Layout

```
petryk/
  agents/
    base.py     Agent and Signal
    head.py     ears, eye, nose, whiskers
    body.py     heart, paw, hind leg, foot, tail
  body.py       wires ten agents into one hare
  market.py     paper market with synthetic pump.fun-style tokens
  cli.py        terminal log
tests/
```

## Tests

```bash
pip install pytest
pytest -q
```

## Disclaimer

PETRYK runs on a paper market with synthetic tokens. It does not connect to a wallet and does not place real orders. This is a framework for experimenting with multi-agent decision pipelines, not financial advice.

---

<p align="center"><img src="petryk-assets/assets/terminal.jpg" width="420" alt="PETRYK terminal"></p>
<p align="center"><b>PETRYK · built by RGK</b></p>
