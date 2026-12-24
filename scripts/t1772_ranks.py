"""Post-hoc: the headroom each text had, and where the Voynich ranks on the share of it that its excess fills."""
import json
from pathlib import Path

RES = Path(__file__).resolve().parent.parent / "results/t1772"
C, S, G = (json.loads((RES / f"{n}.json").read_text(encoding="utf-8")) for n in ("control", "score", "gate"))
texts, names = C["languages"], G["counted"]
for o in ("o1", "o2"):
    room = lambda v: 1 - v[o]["F_null"]
    share = lambda v: v[o]["E_start"] / room(v)
    top = max(names, key=lambda n: texts[n][o]["E_start"])
    for k, v in S["voynich"].items():
        hi = sorted((n for n in names if share(texts[n]) > share(v)), key=lambda n: -share(texts[n]))
        best = max(names, key=lambda n: share(texts[n]))
        print(f"{o} {k}: headroom {room(v):.4f} (largest language E2_start {top} {texts[top][o]['E_start']:+.4f}), "
              f"share filled {share(v):+.4f}, {len(hi)} counted languages higher, highest {best} {share(texts[best]):+.4f}"
              + "".join(f", {n} {share(texts[n]):+.4f}" for n in hi[1:4]))
