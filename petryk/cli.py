"""python -m petryk  - run one paper night in the terminal."""
import argparse
import sys
import time

from .body import Petryk

C = {"BUY": "\033[96m", "SELL": "\033[92m", "STOP": "\033[91m", "BLOCK": "\033[95m",
     "SKIP": "\033[90m", "end": "\033[0m"}

PART_NAMES = {"ear_b": "back ear", "ear_f": "front ear", "eye": "eye", "nose": "nose",
              "whisk": "whiskers", "chest": "heart", "paw": "paw", "haunch": "hind leg",
              "foot": "foot", "tail": "tail"}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="petryk", description="one hare. 10 agents. one night.")
    ap.add_argument("--steps", type=int, default=300)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--start", type=float, default=40.0)
    ap.add_argument("--fast", action="store_true", help="no delay between lines")
    ap.add_argument("--quiet", action="store_true", help="only print the summary")
    a = ap.parse_args(argv)

    hare = Petryk({"start_balance": a.start}, seed=a.seed)
    for _ in range(a.steps):
        d = hare.step()
        if a.quiet or d.action == "SKIP":
            continue
        path = " > ".join(PART_NAMES[p] for p in d.chain)
        money = f"{d.pnl:+.2f}" if d.action in ("SELL", "STOP") else (f"size {d.size:.0%}" if d.size else "skip")
        print(f"{C[d.action]}{d.action:<5}{C['end']} {d.token:<8} {money:>10}   [{path}]  {d.note}")
        if not a.fast:
            time.sleep(0.03)
    s = hare.stats()
    print(f"\n${a.start:.2f} -> ${s['balance']:,.2f} · {s['trades']} trades · {s['wins']} wins · "
          f"{s['rugs_blocked']} rugs blocked · best {s['best']:+.2f} · worst {s['worst']:+.2f}")
    return 0


def _safe():
    try:
        return main()
    except BrokenPipeError:
        return 0


if __name__ == "__main__":
    sys.exit(main())
