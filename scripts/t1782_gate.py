"""T1782 gate: planted Latin above raw Latin under the thinned matched merge. Reads no Voynich file."""
import json, sys
import t1782_lib as L

C, T = L.C, L.C.T
C.self_test()
L.self_test()
counted = json.loads((C.OUT / "count.json").read_text())
assert counted["ok"], "count step failed"
assert counted["deciding"] == json.loads((T.ROOT / "results/t1781/count.json").read_text())["deciding"]
words = T.words_of("Latin")
rows = []
for s in C.PICKS:
    planted = C.score(C.planted_latin(words, s), C.language_merge, s)
    raw = C.score(T.nine(words), C.language_merge, s)
    rows.append(dict(seed=s, planted=planted, raw=raw, ok=L.planted_ok(planted["G"], raw["G"])))
passed = sum(r["ok"] for r in rows)
ok = passed == len(C.PICKS)
reach = sum(n in counted["reach"] for n in counted["deciding"])


def fmt(g):
    return "undefined" if g is None else f"{g:.4f}"


md = ["# T1782 gate\n",
      f"Deciding languages in range: {reach} of {len(counted['deciding'])} (needed {C.MINLANG}).\n",
      f"| Seed | Planted removed | Raw removed | Planted G | Raw G | Planted minus raw (at least {L.MARGIN}) | Result |",
      "|---:|---:|---:|---:|---:|---:|---|"]
for r in rows:
    p, w = r["planted"], r["raw"]
    diff = None if None in (p["G"], w["G"]) else p["G"] - w["G"]
    md.append(f"| {r['seed']} | {p['share']:.2%} | {w['share']:.2%} | {fmt(p['G'])} | {fmt(w['G'])} | {fmt(diff)} "
              f"| {'pass' if r['ok'] else 'fail'} |")
md.append(f"\nPlanted Latin: {passed} of 5 pass. Gate: **{'pass' if ok else 'FAIL (control-failed)'}**.")
C.write("gate", dict(rows=rows, ok=ok), md)
print("\n".join(md))
sys.exit(0 if ok else 2)
