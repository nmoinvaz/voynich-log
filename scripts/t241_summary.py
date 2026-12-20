"""T241 leaderboard from results/t241/*.json.
Usage: t241_summary.py RESULTDIR"""
import json, sys
from pathlib import Path

SCRAMBLED = {"Pliny shuffled", "Pliny iid letters", "English shuffled", "English iid letters"}
NAMES = {"len": "length", "wordmi": "word MI", "glyphs": "glyph types", "oneedit": "one-edit", "types": "types/10k"}

if __name__ == "__main__":
    rows = []
    for f in sorted(Path(sys.argv[1]).glob("*.json")):
        r = json.loads(f.read_text()); A, B = r["layouts"]["A"], r["layouts"]["B"]
        un = len(A["untuned_missed"]) + len(B["untuned_missed"]); al = len(A["missed"]) + len(B["missed"])
        rows.append((un, al, A["objective"] + B["objective"], r["text"], r["mech"], A, B))
    rows.sort(key=lambda x: x[:3])
    fmt = lambda L: (f"K {L['K']}, " if L["K"] else "") + f"b {L['beta']:g} g {L['gamma']:g} s {L['sigma']:g}"
    miss = lambda L: ", ".join(NAMES.get(k, k) for k in L["missed"]) or "none"
    print("## T241: contest leaderboard (fresh seed; 14 traits per layout)\n")
    print("| Rank | Text | Mechanism | Untuned misses A+B (of 22) | All misses A+B (of 28) | A missed | B missed | Settings A / B | Decodes |\n|---:|---|---|---:|---:|---|---|---|---|")
    for i, (un, al, d, t, m, A, B) in enumerate(rows, 1):
        mech = "W window hybrid" if m == "W" else "N nomenclator"; tag = " (scrambled)" if t in SCRAMBLED else ""
        print(f"| {i} | {t}{tag} | {mech} | {un} | {al} | {miss(A)} | {miss(B)} | {fmt(A)} / {fmt(B)} | {'yes' if A['decodes'] and B['decodes'] else 'NO'} |")
    real = [r for r in rows if r[3] not in SCRAMBLED]; scr = [r for r in rows if r[3] in SCRAMBLED]
    br, bs = real[0], scr[0]; gap = bs[1] - br[1]
    print(f"\nBest real text: {br[3]} {br[4]} ({br[1]} misses); best scrambled: {bs[3]} {bs[4]} ({bs[1]} misses); gap {gap:+d}. "
          f"Rule (gap >= 2): {'a message is needed' if gap >= 2 else 'the statistics do not need a message'}.")
    nw = [(r[3], r[4]) for r in rows if r[4] == "N" and "wordmi" not in r[5]["missed"] and "wordmi" not in r[6]["missed"]]
    print(f"Nomenclator entries matching word MI in both layouts: {', '.join(f'{t}' for t, _ in nw) or 'none'}.\n")
    print("| Text | Mechanism | Word MI A (Voynich +0.060) | Word MI B (Voynich +0.081) | Code-word share A / B |\n|---|---|---:|---:|---:|")
    for un, al, d, t, m, A, B in rows:
        print(f"| {t} | {m} | {A['wordmi']:+.3f} | {B['wordmi']:+.3f} | {A['code_share']:.0%} / {B['code_share']:.0%} |")
    print()
