"""T471: a scribe with k signs per unit who tends to reuse the one he wrote last. Plan: results/t471/plan.md.
Usage: t471_repeat_habit.py REPO BIBLES SCRIPTS DL OUTDIR control|screen"""
import itertools, json, math, random, sys
from multiprocessing import Pool
from pathlib import Path
repo, bib, scripts, dl, out, mode = sys.argv[1], Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]), Path(sys.argv[5]), sys.argv[6]
sys.argv = [sys.argv[0], repo, str(bib), str(out), str(dl)]
sys.path.insert(0, scripts)
import repeat_screen as rs  # noqa: E402

LAGS = tuple(range(1, 11))
GRID = list(itertools.product((2, 4, 8, 16), (.3, .6, .8, .95), (2, 5, 10, 20)))
PLANT = (8, .8, 10)
SCHEMES = ("word", "letter", "chunk 1-2", "chunk 2", "chunk 3")


def respell(units, k, p, W, seed=1):
    r = random.Random(seed); last = {}; spelled = []; ids = {}
    for t, u in enumerate(units):
        h = last.get(u)
        s = h[1] if h and t - h[0] <= W and r.random() < p else r.randrange(k)
        last[u] = (t, s); spelled.append(ids.setdefault((u, s), len(ids)))
    return spelled


def types10k(words):
    n = [len(set(words[i:i + 10000])) for i in range(0, len(words) - 9999, 10000)]
    return sum(n) / len(n) if n else None


def profile(words):
    return rs.ratios(words, LAGS), types10k(words)


def loss(model, target):
    return sum(math.log(max(m, .01) / max(t, .01)) ** 2 for m, t in zip(model, target))


def score(profiles, a, b):
    """Fit on a among profiles {point: (lags, types)}, score on b."""
    pt = min(profiles, key=lambda g: loss(profiles[g][0], a[0]))
    lags, types = profiles[pt]
    dev = [m / t - 1 for m, t in zip(lags, b[0])]
    tdev = types / b[1] - 1 if types else None
    nok = sum(abs(d) <= .15 for d in dev)
    return {"k": pt[0], "p": pt[1], "W": pt[2], "lags": lags, "types": types, "lags_ok": nok,
            "worst_lag_dev": max(map(abs, dev)), "types_dev": tdev,
            "survives": nok == 10 and tdev is not None and abs(tdev) <= .25}


def fitted(units):
    return {g: profile(respell(units, *g)) for g in GRID}


def control(vy):
    na, nb = len(vy["A"]), len(vy["B"])
    words = rs.bible_words(bib / "Latin.xml")
    cand = {s: fitted(u) for s, u in rs.schemes(words).items()}
    import t448_abbreviated_latin as t448
    sources = {"bible": words[100000:], "pliny": t448.pliny(dl)}
    res = {}
    for src, w in sources.items():
        g = [x for word in w for x in rs.graphemes(word)]
        units = ["".join(g[j:j + 2]) for j in range(0, len(g) - 1, 2)]
        reps = []
        for i in range(20):
            start = i * 15000
            seg = units[start:start + na + nb]
            assert len(seg) == na + nb, (src, i, len(units))
            planted = respell(seg, *PLANT, seed=100 + i)
            a, b = profile(planted[:na]), profile(planted[na:])
            if i == 0 and src == "bible":
                with open(out / "control_planted.lines.jsonl", "w") as f:
                    text = [["u%d" % x] for x in planted]
                    for j in range(0, len(text), 10):
                        f.write(json.dumps(text[j:j + 10]) + "\n")
            true = score({PLANT: cand["chunk 2"][PLANT]}, a, b)
            reps.append({"a": a, "b": b, "true_params": true, **{s: score(cand[s], a, b) for s in SCHEMES}})
        res[src] = reps
        print(f"\n{src}: survivals in 20 replicates")
        print("| scheme | survives | mean lags within 15% | median worst lag deviation | replicate 0 k,p,W |\n|---|---:|---:|---:|---|")
        for s in ("true_params",) + SCHEMES:
            r = [x[s] for x in reps]
            print(f"| {s} | {sum(x['survives'] for x in r)} | {sum(x['lags_ok'] for x in r) / 20:.1f} | "
                  f"{sorted(x['worst_lag_dev'] for x in r)[10]:.2f} | {r[0]['k']},{r[0]['p']},{r[0]['W']} |")
    reps = res["bible"]
    n = {s: sum(x[s]["survives"] for x in reps) for s in SCHEMES}
    ok = n["chunk 2"] >= 16 and all(n[s] <= 4 for s in ("word", "letter", "chunk 3"))
    print("\nControl", "PASSED" if ok else "FAILED")
    json.dump({"passed": ok, "voynich": {L: profile(u) for L, u in vy.items()}, **res}, open(out / "control.json", "w"))


if __name__ == "__main__":
    vy = rs.voynich_by_language()
    if mode == "control":
        control(vy)
