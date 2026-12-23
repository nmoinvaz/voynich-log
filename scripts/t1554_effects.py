"""T1554: the reviewed build with one unstated step at a time put back to the blind reading.
Usage: t1554_effects.py OUT.csv"""
import csv, json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1554_recount as B  # noqa: E402
import t1554_reviewed as R  # noqa: E402


def scribe(layout, master, R, seed, J, blind):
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
                    if "distance" in blind:
                        k = 1 + int(math.log(1 - r.random()) / math.log(1 - 1 / B.L)); thread = len(written) - min(k, len(written))
                    else:
                        thread = max(0, len(written) - 1 - int(r.expovariate(1 / B.L)))
                    src = written[thread]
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
                            first = w[:k]
                            if "join on first half" in blind and held is not None: first = held + first; held = None
                            line.append(first); written.append(first); w = g; break
                # a held word goes on the second half of a split; the position is the one before the split
                if held is not None: w = held + w; held = None
                elif J and (len(line) if "position after split" in blind else j) < n - 1 and r.random() < J: held = w; continue
                line.append(w); written.append(w)
            page.append(line)
        pages.append(page); prev = written
    return pages


def main():
    B.mx.setup(str(B.REPO), str(B.DL))
    voy = B.F2.B.voynich("ZL", "B"); layout, master, vocab = B.F2.section("B", B.SET["reserve"]); v = B.drift_row(voy)
    jobs = [(J, 1) for J in B.JS] + [(0.0, s) for s in B.TEST]
    rows = []
    for name in ("none", "distance", "join on first half", "position after split"):
        blind = () if name == "none" else (name,)
        B.scribe = lambda lay, mas, st, seed, J: scribe(lay, mas, st, seed, J, blind)
        for J, seed in jobs:
            if J == 0 and name in ("join on first half", "position after split"):
                continue  # no joining at J = 0
            run = B.measure(layout, master, vocab, J, seed, v, 8)
            fab = [w for p in B.scribe(layout, master, B.SET, seed, J) for l in p for w in l]
            chars = B_SPLITS(fab); glyphs = R.splits(fab)
            rows.append([name, J, seed, len(run["misses"]), " ".join(run["drift_misses"]), f"{glyphs:.4f}", f"{chars:.4f}"])
            print(*rows[-1], sep=" | ", flush=True)
    with open(sys.argv[1], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["put_back", "J", "seed", "s79_misses", "drift_misses", "split_glyphs", "split_eva_characters"]); w.writerows(rows)


B_SPLITS = B.splits
if __name__ == "__main__":
    main()
