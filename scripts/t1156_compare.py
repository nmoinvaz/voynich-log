"""T1156: compare the replayed T588 files with the logged ones. Run from the worktree root."""
import json, re
from pathlib import Path

NEW, OLD = Path("results/t1156/replay"), Path("results/t588")
load = lambda p: json.loads(p.read_text())

for n in ("pages.json", "voynich.json", "controls.json", "controls.md"):
    print(n, "identical" if (NEW / n).read_bytes() == (OLD / n).read_bytes() else "DIFFERS")
logs = (NEW / "controls.log").read_text()
print("controls.log against run.log", "identical" if logs == (OLD / "run.log").read_text() else "DIFFERS")

pages, voy, ctl = load(NEW / "pages.json"), load(NEW / "voynich.json"), load(NEW / "controls.json")
for L in "AB":
    for h in (1, 2):
        rows = [r for r in pages[L] if r["half"] == h]
        words = sum(r["words"] for r in rows)
        by_q = {}
        for r in rows: by_q[r["quire"]] = by_q.get(r["quire"], 0) + r["words"]
        q, n = max(by_q.items(), key=lambda x: x[1])
        print(f"{L} half {h}: {len(rows)} pages, {words} words, quires {sorted(by_q)}, largest quire {q}: {n} = {n / words:.2%}")

for L in "AB":
    for h in "012":
        m = voy[L][h]; t = m["t448"]; g = m["gates"]
        print(L, h, f"edgex {g['edge']:+.3f} edgemi {t['edge']:+.3f} R {t['R']:.3f} wordmi {t['wordmi']:+.3f} near {t['near']:+.1%}"
              f" single {g['single']:.1%} split {m['split']:.1%} types {t['types']:,.0f} h2g {g['h2g']:.3f} words {g['tokens']}"
              f" drift {t['drift'][0]:+.2f}/{t['drift'][1]:.3f}")
    h1 = voy[L]["1"]["t448"]
    print(L, "bands around half 1: wordmi %.3f near %.3f types %.0f" % (
        max(.25 * abs(h1["wordmi"]), .01), max(.25 * abs(h1["near"]), .05), max(.25 * h1["types"], 300)))
    print(L, "differ", ctl["differ"][L])
other = re.findall(r"the other direction \(half 1 around half 2\) gives (\d+)", (NEW / "controls.md").read_text())
print("other direction A B", other)
print({k: ctl[k] for k in ("pass", "reproduced", "halves_agree", "reader_pass", "whole_agrees")})
print("control", ctl["control"])
