"""Sukhotin's vowel algorithm (1962): letters that alternate with the most others are vowels.
Adjacency counted inside words. Control: Latin (must find a e i o u)."""
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import repeat_screen as rs, song_check as sc  # noqa: E401,E402

def sukhotin(words):
    m = defaultdict(Counter)
    for w in words:
        for a, b in zip(w, w[1:]):
            if a != b:
                m[a][b] += 1; m[b][a] += 1
    total = Counter(s for w in words for s in w)
    syms = [s for s, v in total.items() if v / sum(total.values()) >= 0.002]
    rows = {s: sum(m[s][t] for t in syms) for s in syms}
    vowels = []
    while True:
        cand = [s for s in syms if s not in vowels and rows[s] > 0]
        if not cand:
            return vowels, total
        v = max(cand, key=lambda s: rows[s]); vowels.append(v)
        for s in syms:
            if s not in vowels:
                rows[s] -= 2 * m[s][v]

vy = rs.voynich_by_language()
texts = {"Latin Bible (control)": [list(w) for w in rs.bible_words(rs.BIBLES / "Latin.xml")[:40000]],
         "Voynich A": [sc.TOK.findall(w) for w in vy["A"]], "Voynich B": [sc.TOK.findall(w) for w in vy["B"]]}
print("| Text | Vowels found (in order found) | Share of all symbols |\n|---|---|---:|")
for name, words in texts.items():
    v, tot = sukhotin(words)
    print(f"| {name} | {' '.join(v)} | {sum(tot[x] for x in v) / sum(tot.values()):.0%} |")
