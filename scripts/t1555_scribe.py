"""T1555: recount of the near-the-pen scribe with favorite variations.
Usage: t1555_scribe.py OUT.json blind|code|pairs
blind: the steps of plan.md. code: the reviewed code's conventions. pairs: code, but weights count
distinct type pairs as the task row words it."""
import collections, contextlib, io, json, math, random, sys, time
from pathlib import Path

HOME = Path.home()
REPO = HOME / "Source/voynich-research"
FAB = REPO / "research/2026-12-19-fabrication"
sys.path.insert(0, str(Path(__file__).resolve().parent))
argv, sys.argv = sys.argv, [sys.argv[0], str(REPO), "bibles", "work", str(HOME / "Source/voynich-log/dl")]  # read at import
import mx  # noqa: E402
import t280_s79_pages as t280  # noqa: E402
sys.argv = argv
sys.path.insert(0, str(FAB))
import batterie as B  # noqa: E402
import fabriquer as F1  # noqa: E402
import fabriquer2 as F2  # noqa: E402

L_BACK, P_PREV = 60, 0.8


def weights(by_position):
    types = {w for p in B.voynich("ZL", "B") for l in p for w in l if w}
    out = []
    for a, b in F1.RETOUCHES:
        n = 0
        for x in types:
            s = "^" + x + "$"
            made = [(s[:i] + b + s[i + len(a):]).replace("^", "").replace("$", "") for i in range(len(s)) if s.startswith(a, i)]
            if not by_position: made = set(made)
            n += sum(y != x and y in types for y in made)
        out.append(1 + n)
    return out


def edit(w, r, W):
    for _ in range(8):
        a, b = r.choices(F1.RETOUCHES, W)[0]; s = "^" + w + "$"
        pos = [i for i in range(len(s)) if s.startswith(a, i)]
        if not pos: continue
        i = r.choice(pos); n = (s[:i] + b + s[i + len(a):]).replace("^", "").replace("$", "")
        if 1 <= len(n) <= 12 and n != w: return n
    return w


def near(n, r, mode):
    if mode == "blind":
        return max(0, n - 1 - int(math.log(1 - r.random()) / math.log(1 - 1 / L_BACK)))
    return max(0, n - 1 - int(r.expovariate(1 / L_BACK)))


def write_pages(layout, reserve, R, seed, W, mode):
    r = random.Random(seed); words = [w for w, _ in reserve]; freq = [n for _, n in reserve]; pages = []; prev = []
    for lines in layout:
        page = []; done = []; run = None
        for n in lines:
            line = []
            while len(line) < n:
                j = len(line); u = r.random(); src = None; variant = False
                if run is not None and run + 1 < len(done) - 1 and r.random() < R["suite"]:
                    run += 1; src = done[run]
                elif page and u < R["haut"]:
                    h = page[-1]; src = h[min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1))))]
                elif line and u < R["haut"] + R["gauche"]:
                    src = line[-r.choice((1, 1, 2, 3)) if len(line) >= 3 else -1]; variant = True
                elif done and u < R["haut"] + R["gauche"] + R["page"]:
                    run = near(len(done), r, mode); src = done[run]
                if src is None:
                    src = r.choice(prev) if prev and r.random() < P_PREV else r.choices(words, freq)[0]
                w = src
                if variant or r.random() > R["tel_quel"]:
                    w = edit(w, r, W)
                    if r.random() < R["deux_retouches"]: w = edit(w, r, W)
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
                            line.append(w[:k]); done.append(w[:k]); w = g; break
                line.append(w); done.append(w)
            page.append(line)
        pages.append(page); prev = done
    return pages


def drift(name, pages):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        r = t280.row(name, pages)
    r["printed"] = out.getvalue().strip()
    return r


def bars(r, v):
    return {"page style": abs(r["style"] - v["style"]) <= 0.25 * v["style"],
            "rise": abs(r["rise"] - v["rise"]) <= 0.10,
            "curve": all(abs(r["cv"][s] - v["cv"][s]) <= 0.10 for s in (24, 384, 6144))}


def run(R, seed, shuffles, W, V, mode):
    mep, res, known = F2.section("B", R["reserve"]); pages = write_pages(mep, res, R, seed, W, mode)
    B.N_MEL = shuffles; m = B.mesurer(pages); made = [w for p in pages for l in p for w in l]
    m["mots_existants"] = round(sum(w in known for w in made) / len(made), 4)
    m["formes_existantes"] = round(sum(w in known for w in set(made)) / len(set(made)), 4)
    inter = json.load(open(FAB / "INTERVALLES2.json"))["B"]; miss, dist = F2.note(m, inter)
    d = drift(f"seed {seed}", pages); held = bars(d, V)
    if mode != "blind":
        dist += abs(d["style"] - V["style"]) / V["style"] + abs(d["rise"] - V["rise"]) + sum(abs(d["cv"][s] - V["cv"][s]) for s in (24, 384, 6144))
    return {"seed": seed, "settings": R, "measures": m, "s79_missed": miss, "distance": dist,
            "drift": d, "held": held, "drift_missed": [k for k, ok in held.items() if not ok]}


def score(e):
    return len(e["s79_missed"]) + len(e["drift_missed"]), e["distance"]


def main():
    out, mode, trials = Path(sys.argv[1]), sys.argv[2], 40
    assert mode in ("blind", "code", "pairs")
    mx.setup(str(REPO), str(HOME / "Source/voynich-log/dl"))
    assert not [m for m in sys.modules if m.startswith(("t286", "t287", "t289", "t290"))]
    stated, placed = weights(False), weights(True); W = placed if mode == "code" else stated; V = drift("Voynich B", B.voynich("ZL", "B"))
    print(V["printed"], flush=True)
    base = json.load(open(FAB / "REGLAGES.json")); rng = random.Random(20261220 if mode == "blind" else 20261222); log = []
    for t in range(trials):
        start = time.time()
        start_from = base if mode == "blind" or not log else min(log, key=score)["settings"]
        e = run(dict(base) if t == 0 else F2.varier(start_from, rng), 1, 8, W, V, mode); e["trial"] = t; log.append(e)
        print(t, len(e["s79_missed"]), len(e["drift_missed"]), round(e["distance"], 3), flush=True)
        print(f"trial {t}: {time.time() - start:.1f} s", file=sys.stderr, flush=True)
    best = min(log, key=score)
    tests = [run(best["settings"], s, 30 if mode == "blind" else 8, W, V, mode) for s in (21, 22, 23)]
    mean = sum(len(e["s79_missed"]) for e in tests) / 3
    counts = {k: sum(e["held"][k] for e in tests) for k in ("page style", "rise", "curve")}
    drift_ok = all(n >= 2 for n in counts.values())
    call = "supported" if drift_ok and mean <= 2 else "partial" if drift_ok and mean < 5.0 else "not supported"
    named = lambda ws: [[f"{a}>{b}", w] for (a, b), w in zip(F1.RETOUCHES, ws)]
    res = {"mode": mode, "weights": named(W), "weights_stated": named(stated), "weights_by_position": named(placed), "voynich": V, "trials": log,
           "best_trial": best["trial"], "best": best["settings"], "tests": tests, "mean_misses": mean,
           "held_counts": counts, "call": call}
    out.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print("best", best["trial"], json.dumps(best["settings"]))
    for e in tests: print(e["drift"]["printed"], e["s79_missed"])
    print("held", counts, "mean", mean, call)


if __name__ == "__main__":
    main()
