"""T108: chant on the key-free repeat screen with repeated notes merged (recitation removed).
Usage: t108_recitation.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import repeat_screen as rs  # noqa: E402

def merged(rows, level):
    pages = []
    for r in rows:
        prev, page = None, []
        for brk, word in mx.parse(r["v"]):
            units = [list(neu) for syl in word for neu in syl] if level == "neume" else [mx.notes(word)]
            for u in units:
                out = []
                for n in u:
                    if n != prev: out.append(n)
                    prev = n
                if out: page.append("".join(out))
        pages.append(page)
    return [u for p in pages for u in p]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); rs.PAGE = 300
    rows = mx.load()
    vy = rs.voynich_by_language(); VA, VB = (rs.ratios(vy[L], range(1, 11)) for L in "AB")
    bar = (0.85 * min(VA[0], VB[0]), 0.85 * min(VA[1], VB[1]), 0.85 * min(sum(VA[2:]), sum(VB[2:])) / 8)
    ok = lambda p: p[0] >= bar[0] and p[1] >= bar[1] and sum(p[2:]) / 8 >= bar[2]
    print(f"Bar: lag 1 >= {bar[0]:.2f}, lag 2 >= {bar[1]:.2f}, mean 3-10 >= {bar[2]:.2f}\n")
    print("| Text | Units | Lag 1 | Lag 2 | Mean 3-10 | Pass |\n|---|---:|---:|---:|---:|---|")
    sub = rows[:]  # all chants with melody, source order
    texts = {"Voynich A": vy["A"], "Voynich B": vy["B"],
             "Chant sung word, as is (check)": ["".join(mx.notes(w)) for r in sub for _, w in mx.parse(r["v"])],
             "Chant sung word, repeats merged": merged(sub, "word"),
             "Chant neume, as is": ["".join(neu) for r in sub for _, w in mx.parse(r["v"]) for s in w for neu in s],
             "Chant neume, repeats merged": merged(sub, "neume")}
    for n, u in texts.items():
        u = u[:600000]; p = rs.ratios(u, range(1, 11))
        print(f"| {n} | {len(u):,} | {p[0]:.2f} | {p[1]:.2f} | {sum(p[2:]) / 8:.2f} | {'yes' if ok(p) else 'no'} |", flush=True)
