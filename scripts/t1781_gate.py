"""T1781 gate: planted Latin under the thinned matched merge. Reads no Voynich file."""
import json, sys
import t1781_lib as C

C.self_test()
T = C.T
counted = json.loads((C.OUT / "count.json").read_text())
assert counted["ok"], "count step failed"
words = T.words_of("Latin")
rows = []
for s in C.PICKS:
    planted = C.score(C.planted_latin(words, s), C.language_merge, s)
    raw = C.score(T.nine(words), C.language_merge, s)
    rows.append(dict(seed=s, planted=planted, raw=raw,
                     planted_ok=planted["G"] is not None and planted["G"] >= C.N.BAR))
passed = sum(r["planted_ok"] for r in rows)
ok = passed == len(C.PICKS)
reach = sum(n in counted["reach"] for n in counted["deciding"])
md = ["# T1781 gate\n",
      f"Deciding languages in range: {reach} of {len(counted['deciding'])} (needed {C.MINLANG}).\n",
      "| Seed | Text | Removed | Link before | Link after | G | Bar | Result |", "|---:|---|---:|---:|---:|---:|---|---|"]
for r in rows:
    for key, label, bar in (("planted", "planted Latin", "at least 1.3"), ("raw", "raw Latin", "not judged")):
        x = r[key]
        g = "undefined" if x["G"] is None else f"{x['G']:.4f}"
        result = ("pass" if r["planted_ok"] else "fail") if key == "planted" else ""
        md.append(f"| {r['seed']} | {label} | {x['share']:.2%} | {x['before']:.4f} | {x['after']:.4f} | {g} "
                  f"| {bar} | {result} |")
md.append(f"\nPlanted Latin: {passed} of 5 pass. Gate: **{'pass' if ok else 'FAIL (control-failed)'}**.")
C.write("gate", dict(rows=rows, ok=ok), md)
print("\n".join(md))
sys.exit(0 if ok else 2)
