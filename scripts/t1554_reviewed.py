"""T1554: the recount under the reviewed code's convention for the steps the plan lists as unstated.
Usage: t1554_reviewed.py OUT.json"""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1554_recount as B  # noqa: E402
import vx  # noqa: E402


def scribe(layout, master, R, seed, J):
    r = random.Random(seed); mw = [w for w, _ in master]; mp = [n for _, n in master]; pages = []; prev = []
    F1 = B.F1
    for lines in layout:
        page = []; written = []; thread = None
        for n in lines:
            line = []; held = None
            while len(line) < n:
                j = len(line); u = r.random(); src = None; variant = False
                if thread is not None and thread + 1 < len(written) - 1 and r.random() < R["suite"]:
                    thread += 1; src = written[thread]
                elif page and u < R["haut"]:
                    h = page[-1]; src = h[min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1))))]
                elif line and u < R["haut"] + R["gauche"]:
                    src = line[-r.choice((1, 1, 2, 3)) if len(line) >= 3 else -1]; variant = True
                elif written and u < R["haut"] + R["gauche"] + R["page"]:
                    thread = max(0, len(written) - 1 - int(r.expovariate(1 / B.L))); src = written[thread]
                if src is None:
                    src = r.choice(prev) if prev and r.random() < B.V else r.choices(mw, mp)[0]
                w = src
                if variant or r.random() > R["tel_quel"]:
                    w = F1.retoucher(w, r)
                    if r.random() < R["deux_retouches"]: w = F1.retoucher(w, r)
                if line and r.random() < R["accord"]:
                    p = line[-1]
                    if p.endswith("y") and w.startswith("o"): w = "q" + w
                    elif p[-1] in "rlns" and w.startswith("qo"): w = w[1:]
                    elif p[-1] in "rl" and w.startswith("d") and len(w) > 2: w = w[1:]
                if j == 0 and r.random() < R["marque_debut"]:
                    w = r.choice(F1.INITIALES) + (w[1:] if r.random() < 0.5 and len(w) > 2 else w)
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(F1.FINALES, len(F1.FINALES)):
                        if w.endswith(a) and len(w) > len(a): w = w[:len(w) - len(a)] + b; break
                if j < n - 1 and len(w) >= 4 and r.random() < R["coupure"]:
                    for g in r.sample(F1.COUPES, len(F1.COUPES)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w):
                            line.append(w[:k]); written.append(w[:k]); w = g; break
                # a held word goes on the second half of a split; the position is the one before the split
                if held is not None: w = held + w; held = None
                elif J and j < n - 1 and r.random() < J: held = w; continue
                line.append(w); written.append(w)
            page.append(line)
        pages.append(page); prev = written
    return pages


def splits(words):
    """Same share, splitting between glyphs (ch, sh and the gallows pairs are one unit)."""
    c = B.Counter(tuple(vx.glyphs(w)) for w in words); once = [w for w, n in c.items() if n == 1]
    return sum(any(c.get(w[:i], 0) >= 5 and c.get(w[i:], 0) >= 5 for i in range(1, len(w))) for w in once) / len(once)


def tie(run, v):
    d = run["drift"]; cv = d["cv"]
    return run["dist"] + abs(d["style"] - v["style"]) / v["style"] + abs(d["rise"] - v["rise"]) + sum(abs(cv[s] - v["cv"][s]) for s in ("24", "384", "6144"))


if __name__ == "__main__":
    B.scribe, B.splits = scribe, splits
    out = Path(sys.argv[1])
    B.main()
    res = json.loads(out.read_text()); v = res["voynich"]["drift"]
    for r in res["runs"] + res["nmel30"]:
        r["tie"] = tie(r, v)
    out.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
