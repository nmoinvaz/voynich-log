"""Ranks of the Voynich among the counted languages on the values that do not decide, from the run's JSON files."""
import json
from pathlib import Path

RES = Path(__file__).resolve().parent.parent / "results/t1769"
C, S, G = (json.loads((RES / f"{n}.json").read_text()) for n in ("control", "score", "gate"))
texts, names = C["languages"], G["counted"]
for label, f in (("F", lambda v: v["F"]), ("E_start", lambda v: v["E_start"]), ("E_end", lambda v: v["E_end"]),
                 ("E_start - E_end", lambda v: v["E_start"] - v["E_end"])):
    for k, v in S["voynich"].items():
        hi = sorted((n for n in names if f(texts[n]) > f(v)), key=lambda n: -f(texts[n]))
        print(f"{label:16} {k} {f(v):+.4f}: {len(hi)} counted languages higher; " +
              ", ".join(f"{n} {f(texts[n]):+.4f}" for n in hi[:4]))
