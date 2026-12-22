"""T458: Gaskell & Bowern's gibberish classifier on self-citation text and the Voynich. Plan: results/t458/plan.md.
Usage: t458_classifier.py REPO BIBLES WORK DL OUTDIR STAGE   (STAGE: measure, controls, selfcite, voynich, report)"""
import csv, json, multiprocessing, os, random, sys
from pathlib import Path
import numpy as np
os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t458_features as F  # noqa: E402
import t458_selfcite as SELF  # noqa: E402
import t434_load as LD  # noqa: E402
from sklearn.ensemble import RandomForestClassifier  # noqa: E402

REPO, DL, OUT = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5])
SEED, FOLDS, REPEATS, TREES, FULL, W_DRAWS, W_TREES, CUTS = 458, 10, 5, 2000, 10000, 20, 500, 3
MAX_FOREIGN, BLOCK = .01, 2000


def save(name, obj): (OUT / name).write_text(json.dumps(obj, indent=None if name == "measures.json" else 1) + "\n")
def load(name): return json.loads((OUT / name).read_text())


def published(name="metrics_paperv1.csv"):
    with open(DL / "gaskell/repo/results" / name, encoding="utf-8") as f:
        r = csv.DictReader(f); assert r.fieldnames[1:] == F.NAMES
        return {row["text"]: [float(row[k]) for k in F.NAMES] for row in r}


def kind(t): return "gibberish" if t.startswith("Gibberish") else "voynich" if t.startswith("Voynichese") else "meaningful"


def group(t):
    p = t.split(" - ")
    if p[0] == "Gibberish": return "authors" if p[1] in ("DC_15", "DC_21", "DC_42") else "DA" if p[1].startswith("DA") else p[1]
    g = p[1].split(" (")[0]
    return "English" if g == "LOLCat" else g


def folds(names, seed):
    rnd, out = random.Random(seed), {}
    for k in ("gibberish", "meaningful"):
        gs = sorted({group(n) for n in names if kind(n) == k}); rnd.shuffle(gs)
        out.update({(k, g): i % FOLDS for i, g in enumerate(gs)})
    return {n: out[kind(n), group(n)] for n in names}


def forest(X, y, trees, seed):
    return RandomForestClassifier(trees, max_features=6, random_state=seed, n_jobs=1).fit(X, y)


def heldout(job):
    """Held-out share of 'meaningful' votes for one fold. `extra` rows are scored with their source text held out."""
    rows, extra, fold, k, trees, seed = job
    tr = [n for n in rows if fold[n] != k]; m = forest([rows[n] for n in tr], [kind(n) == "meaningful" for n in tr], trees, seed)
    te = [("row", n, rows[n]) for n in rows if fold[n] == k] + [("extra", e, v) for e, (src, v) in extra.items() if fold[src] == k]
    p = m.predict_proba([v for _, _, v in te])[:, 1]
    return [(a, n, float(x)) for (a, n, _), x in zip(te, p)]


def cross(pool, rows, extra=None, trees=TREES, repeats=REPEATS):
    got = {}
    jobs = [(rows, extra or {}, fd, k, trees, 1000 * r + k) for r in range(repeats) for fd in [folds(rows, SEED + r)] for k in range(FOLDS)]
    for res in pool.imap_unordered(heldout, jobs):
        for a, n, p in res: got.setdefault((a, n), []).append(p)
    return {k: float(np.mean(v)) for k, v in got.items()}


def accuracy(scores):
    """Balanced accuracy, gibberish recall, meaningful recall from {name: score}."""
    g = np.mean([p < .5 for n, p in scores.items() if kind(n) == "gibberish"]); m = np.mean([p >= .5 for n, p in scores.items() if kind(n) == "meaningful"])
    return dict(balanced=float((g + m) / 2), gibberish=float(g), meaningful=float(m), n=len(scores))


def one_table(job): name, lines, seed = job; return name, F.table(lines, seed).tolist()
def one_run(job): name, lines, n = job; return name, F.measures(lines, n)


def cut_lines(lines, n, rnd):
    """A contiguous stretch of whole lines with about n words."""
    keep = [l for l in lines if l.split()]; tot = np.cumsum([len(l.split()) for l in keep])
    last = int(np.searchsorted(tot, tot[-1] - n, "right")); i = rnd.randint(0, max(last, 0)); out, c = [], 0
    while i < len(keep) and c < n: out.append(keep[i]); c += len(keep[i].split()); i += 1
    return out


def stage_measure(pool):
    C, texts = F.corpus(DL), {}
    for n, raw in sorted(C.items()):
        lines, bad = F.clean(raw, voynich=n.startswith("Voynichese"), digits=n in (
            "Historical - Mayan (Kaqchikel) - Literary - Annals of the Cakchiquels", "Voynichese - v101"))
        if bad <= MAX_FOREIGN: texts[n] = lines
        else: print(f"left out, {bad:.0%} of letters not Latin: {n}")
    print({k: sum(kind(n) == k for n in texts) for k in ("gibberish", "meaningful", "voynich")})
    lengths = [sum(len(l.split()) for l in v) for n, v in texts.items() if kind(n) == "gibberish"]; rnd = random.Random(SEED); jobs = []
    for i, (n, lines) in enumerate(texts.items()): jobs.append((n, lines, SEED + i))
    cuts = {}
    for n, lines in texts.items():
        if kind(n) == "meaningful":
            for c in range(CUTS):
                k = rnd.choice(lengths); cuts[f"{n}|cut {c} of {k} words"] = n; jobs.append((f"{n}|cut {c} of {k} words", cut_lines(lines, k, rnd), SEED))
    tab = dict(pool.imap_unordered(one_table, jobs, chunksize=2)); rj = []
    for n, lines in texts.items():
        rs = F.runs(lines)
        if kind(n) == "voynich" or not rs: continue
        for i, (r, k) in enumerate(rs if len(rs) <= 30 else rnd.sample(rs, 30)): rj.append((f"{n}|run {i}", r, k))
    run = dict(pool.imap_unordered(one_run, rj, chunksize=20))
    save("measures.json", dict(table={n: tab[n] for n in texts}, cuts={c: [s, tab[c]] for c, s in cuts.items()}, runs=run, gibberish_lengths=sorted(lengths)))
    print("texts", len(texts), "cuts", len(cuts), "runs", len(run))


def w_sample(runs, rnd):
    by = {}
    for r in runs: by.setdefault(r.split("|")[0], []).append(r)
    return {n: runs[rnd.choice(sorted(v))] for n, v in sorted(by.items())}


def w_cross(job):
    rows, seed = job; fd = folds(rows, seed); out = []
    for k in range(FOLDS): out += heldout((rows, {}, fd, k, W_TREES, seed * 10 + k))
    return out


def stage_controls(pool):
    P, P2, M = published(), published("metrics_enciphered.csv"), load("measures.json"); R = {}
    train = {n: v for n, v in P.items() if kind(n) != "voynich"}
    m = forest(list(train.values()), [kind(n) == "meaningful" for n in train], FULL, SEED)
    s = dict(zip(P, m.predict_proba(list(P.values()))[:, 1].tolist())); g = {n: p for n, p in s.items() if kind(n) == "gibberish"}
    top = max(g, key=g.get); V = {n: p for n, p in s.items() if kind(n) == "voynich"}
    R["C1"] = dict(passed=all(p < .5 for p in V.values()) and top == "Gibberish - DC_18", voynich=V, top_gibberish=top, top_score=g[top],
                   importance=sorted(zip(F.NAMES, m.feature_importances_.tolist()), key=lambda x: -x[1])[:10])
    both = [n for n in M["table"] if n in P and n in P2]; rows = []
    a, b, c = (np.array([d[n] for n in both]) for d in (M["table"], P, P2))
    for j, f in enumerate(F.NAMES):
        r = float(np.corrcoef(a[:, j], b[:, j])[0, 1]); e, own = (float(np.sqrt(np.mean((x[:, j] - b[:, j]) ** 2))) for x in (a, c))
        rows.append(dict(measure=f, r=r, error=e, their_rerun=own, r_their_rerun=float(np.corrcoef(c[:, j], b[:, j])[0, 1]), passed=r >= .95 or e <= 1.5 * own))
    ok = sum(x["passed"] for x in rows); R["C2"] = dict(passed=ok >= 38, measures_passing=ok, texts=len(both), rows=rows)
    allp = cross(pool, train); R["C3_all"] = accuracy({n: p for (_, n), p in allp.items()}); R["heldout_published"] = {n: p for (_, n), p in allp.items()}
    same = {n: P[n] for n in M["table"] if n in train}; mine = {n: M["table"][n] for n in same}
    ps = {n: p for (_, n), p in cross(pool, same).items()}; R["C3_same_published"] = accuracy(ps)
    ex = {c: (s, v) for c, (s, v) in M["cuts"].items() if s in mine}
    got = cross(pool, mine, ex); ms = {n: p for (a_, n), p in got.items() if a_ == "row"}; cs = {n: p for (a_, n), p in got.items() if a_ == "extra"}
    R["C3_mine"] = accuracy(ms)
    R["C3"] = dict(passed=R["C3_all"]["balanced"] >= .75 and abs(R["C3_mine"]["balanced"] - R["C3_same_published"]["balanced"]) <= .05)
    short = float(np.mean([p >= .5 for p in cs.values()])); R["C4"] = dict(balanced=(R["C3_mine"]["gibberish"] + short) / 2, cuts_called_meaningful=short,
                                                                          full_texts_called_meaningful=R["C3_mine"]["meaningful"], cuts=cs)
    R["C4"]["passed"] = R["C4"]["balanced"] >= .75; R["heldout_mine"] = ms
    got = {}
    for res in pool.imap_unordered(w_cross, [(w_sample(M["runs"], random.Random(SEED + d)), SEED + d) for d in range(W_DRAWS)]):
        for _, n, p in res: got.setdefault(n, []).append(p)
    ws = {n: float(np.mean(v)) for n, v in got.items()}; R["C6"] = accuracy(ws); R["C6"]["passed"] = R["C6"]["balanced"] >= .75; R["heldout_W"] = ws
    save("classifier_controls.json", R)
    for k in ("C1", "C2", "C3_all", "C3_same_published", "C3_mine", "C3", "C4", "C6"): print(k, {a: b for a, b in R[k].items() if a not in ("rows", "cuts")})
    print("C2 failing:", [(x["measure"], round(x["r"], 3), round(x["r_their_rerun"], 3)) for x in R["C2"]["rows"] if not x["passed"]])


def p_forest():
    P = {n: v for n, v in published().items() if kind(n) != "voynich"}
    return forest(list(P.values()), [kind(n) == "meaningful" for n in P], FULL, SEED)


def w_forests():
    runs = load("measures.json")["runs"]; out = []
    for d in range(W_DRAWS):
        s = w_sample(runs, random.Random(SEED + d)); out.append(forest(list(s.values()), [kind(n) == "meaningful" for n in s], W_TREES, d))
    return out


def score_texts(pool, texts):
    """{name: lines} -> P score of the whole text and of blocks, W score of every run."""
    jobs = [(n, t, SEED) for n, t in texts.items()]; rj = []
    for n, t in texts.items():
        jobs += [(f"{n}|block {i}", b, SEED) for i, (b, _) in enumerate(F.runs(t, BLOCK))]; rj += [(f"{n}|run {i}", r, k) for i, (r, k) in enumerate(F.runs(t))]
    tab = dict(pool.imap_unordered(one_table, jobs, chunksize=2)); run = dict(pool.imap_unordered(one_run, rj, chunksize=20))
    p = dict(zip(tab, p_forest().predict_proba(list(tab.values()))[:, 1].tolist()))
    w = dict(zip(run, np.mean([f.predict_proba(list(run.values()))[:, 1] for f in w_forests()], axis=0).tolist()))
    return dict(P=p, W=w, P_measures={n: tab[n] for n in texts})


def summary(S, names):
    for n in names:
        b = [p for k, p in S["P"].items() if k.startswith(f"{n}|block")]; w = [p for k, p in S["W"].items() if k.startswith(f"{n}|run")]
        print(f"{n:24} P {S['P'][n]:.3f} blocks {len(b):3} [{min(b):.3f}, {max(b):.3f}] | W runs {len(w):3} median {np.median(w):.3f} called gibberish {np.mean(np.array(w) < .5):.0%}")


def stage_selfcite(pool):
    texts = {f"self-citation seed {s}": [" ".join("".join(w) for w in json.loads(l)) for l in open(OUT / f"selfcite_seed{s}.lines.jsonl")] for s in SELF.SEEDS}
    S = score_texts(pool, texts); summary(S, texts); p = [S["P"][n] for n in texts]
    w = [np.mean([v < .5 for k, v in S["W"].items() if k.startswith(f"{n}|run")]) for n in texts]
    S["C5"] = dict(passed=bool(np.median(p) < .5 and sum(x < .5 for x in p) >= 8), median=float(np.median(p)), seeds_gibberish=sum(x < .5 for x in p),
                   W_passed=bool(sum(x >= .5 for x in w) >= 8), W_seed_shares=[float(x) for x in w])
    print("C5", S["C5"]); save("classifier_selfcite.json", S)


def stage_voynich(pool):
    C, S5 = load("classifier_controls.json"), load("classifier_selfcite.json")["C5"]
    p_ok = all(C[k]["passed"] for k in ("C1", "C2", "C3")) and S5["passed"]
    print("P controls", p_ok, "| C4", C["C4"]["passed"], "| W controls", C["C6"]["passed"] and S5["W_passed"])
    if not p_ok: sys.exit("control-failed: the Voynich is not scored")
    texts, L = {"Voynich A": [], "Voynich B": []}, LD.vlines(REPO, "ZL")
    names = {"H": "herbal", "P": "pharma", "B": "bathing", "S": "stars", "C": "cosmos", "T": "text", "A": "astro", "Z": "zodiac"}
    for l in L:
        if l["lang"] in ("A", "B"):
            texts[f"Voynich {l['lang']}"].append(" ".join(l["words"])); texts.setdefault(f"Voynich {l['lang']} {names.get(l['ill'], l['ill'])}", []).append(" ".join(l["words"]))
    texts = {n: t for n, t in texts.items() if sum(len(x.split()) for x in t) >= BLOCK}
    S = score_texts(pool, texts); summary(S, texts); save("classifier_voynich.json", S)


if __name__ == "__main__":
    with multiprocessing.Pool(2) as pool: globals()["stage_" + sys.argv[6]](pool)
