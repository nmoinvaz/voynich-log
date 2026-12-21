"""T449: formula-book Latin written by copying. Heavy-abbreviated medical Latin (Pliny 20-27; Apicius second) where each
word, with probability p, is replaced by a one-sign variant of a word among the last k words. Plan: results/t449/plan.md.
Stages: controls | grid | final | explore. Usage: t449_formula_copy.py REPO BIBLES WORK DL OUTDIR STAGE"""
import itertools, json, multiprocessing as mp, random, re, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T  # noqa: E402

SEED = 448
SEEDS = [449, 450, 451, 452, 453]
PS, KS = [0.20, 0.35, 0.50], [2, 5, 10]
GRID = [(p, k) for p in PS for k in KS]
KEYS = T.KEYS
G = {}


def pliny_books(dl, lo, hi):
    s = open(next((dl / "pliny").glob("*.xml")), encoding="utf-8").read()
    a, b = s.find(f'subtype="book" n="{lo}"'), s.find(f'subtype="book" n="{hi + 1}"')
    t = re.sub(r"<note.*?</note>", " ", s[a:b], flags=re.S)
    return [w for w in map(T.norm, re.findall(r"[A-Za-z]+", re.sub(r"<[^>]+>", " ", t))) if w]


def apicius(dl):
    out = []
    for f in sorted((dl / "apicius").glob("apicius[1-5].shtml")):
        s = open(f, encoding="utf-8", errors="replace").read()
        s = s[s.lower().find("<body"):]
        s = re.sub(r"<p class=pagehead>.*?</p>", " ", s, flags=re.S | re.I)
        for tok in re.findall(r"[A-Za-z]+", re.sub(r"<[^>]+>", " ", s)):
            if (tok.isupper() and set(tok) <= set("IVXLCDM")) or tok == "p": continue
            w = T.norm(tok)
            if w: out.append(w)
    return out


def variant(w, rnd, signs, cum):
    while True:
        op = rnd.choice(("sub", "ins", "del") if len(w) >= 2 else ("sub", "ins")); l = list(w)
        if op == "sub": l[rnd.randrange(len(l))] = rnd.choices(signs, cum_weights=cum)[0]
        elif op == "ins": l.insert(rnd.randrange(len(l) + 1), rnd.choices(signs, cum_weights=cum)[0])
        else: del l[rnd.randrange(len(l))]
        v = tuple(l)
        if v != w: return v


def copy_stream(ws, p, k, seed):
    if p == 0: return list(ws)
    rnd = random.Random(seed); c = Counter(x for w in ws for x in w); signs = sorted(c)
    cum = list(itertools.accumulate(c[x] for x in signs)); out = []
    for w in ws:
        if out and rnd.random() < p: out.append(variant(out[rnd.randrange(max(0, len(out) - k), len(out))], rnd, signs, cum))
        else: out.append(w)
    return out


def job(a):
    text, kind, p, k, seed, L = a
    s = copy_stream(G["base"][(text, kind)], p, k, seed)
    off = 30000 if L == "B" and len(s) > (200000 if text == "WholePliny" else 75000) else 0
    sk, vm = G["sk"][L], G["vm"][L]
    X = SC.wrap_into(s[off:], sk, SC.mean_len(s[:20000]) / vm)
    r = T.measures(X, SEED); r["nwords"] = sum(len(ln) for pg in X for ln in pg)
    return a, r


def setup(argv):
    mx.setup(argv[1], argv[4]); dl = Path(argv[4])
    texts = {"Pliny": pliny_books(dl, 20, 27), "Apicius": apicius(dl), "WholePliny": T.pliny(dl)}
    G["base"] = {}
    for n, ws in texts.items():
        G["base"][(n, "plain")] = [tuple(w) for w in ws]; G["base"][(n, "heavy")] = [T.abbreviate(w, True) for w in ws]
    G["len"] = {n: len(w) for n, w in texts.items()}
    G["sk"], G["vm"] = {}, {}
    for L in "AB":
        V = SC.structure(L); G["sk"][L] = SC.skeleton(V); G["vm"][L] = SC.mean_len(SC.words(V))


def run(jobs):
    with mp.get_context("fork").Pool(4) as pool: return dict(pool.imap_unordered(job, jobs, chunksize=1))


def refs(out):
    j = json.load(open(out.parent / "t448" / "t448.json")); R = {}
    for L in "AB":
        t = j[L]["Voynich"]; R[L] = {"target": t, "heavy": j[L]["Pliny heavy"], "timm": j[L]["Timm"]}
        for n in ("heavy", "timm"): R[L][n + "_miss"] = [k for k in KEYS if not SC.match(k, R[L][n][k], t[k])]
    return R


def point(runs, L, R):
    """runs: list of per-seed trait dicts -> matched set (>= 3 of 5 seeds), misses, median values."""
    t = R[L]["target"]; thr = len(runs) / 2
    m = [k for k in KEYS if sum(SC.match(k, r[k], t[k]) for r in runs) > thr]
    med = {k: (statistics.median(r[k][0] if k == "drift" else r[k] for r in runs)) for k in KEYS}
    return {"matched": m, "misses": 12 - len(m), "per_seed": [sum(not SC.match(k, r[k], t[k]) for k in KEYS) for r in runs],
            "median": med, "n": len(runs), "runs": runs}


def cell(k, v):
    if k == "drift": return f"{v:+.2f}" if isinstance(v, float) else SC.fmt(k, v)
    return f"{v:.3f}" if k in T.EXTRA else SC.fmt(k, v)


def seeds_for(p): return [0] if p == 0 else SEEDS


def main():
    argv = sys.argv; out = Path(argv[5]); stage = argv[6]; out.mkdir(parents=True, exist_ok=True)
    setup(argv); R = refs(out); print("stage", stage, "lens", G["len"], file=sys.stderr, flush=True)
    if stage == "controls":
        L1 = []
        rnd_ok = copy_stream(G["base"][("Pliny", "heavy")], 0, 5, 1) == G["base"][("Pliny", "heavy")]
        L1.append(f"- C1 copy at p=0 returns the stream unchanged: {'pass' if rnd_ok else 'FAIL'}")
        c3 = (len(R["A"]["heavy_miss"]), len(R["B"]["heavy_miss"]), len(R["A"]["timm_miss"]), len(R["B"]["timm_miss"])) == (8, 8, 7, 4)
        L1.append(f"- C3 reference misses recompute (heavy Pliny A/B, Timm A/B) = {len(R['A']['heavy_miss'])}/{len(R['B']['heavy_miss'])}, "
                  f"{len(R['A']['timm_miss'])}/{len(R['B']['timm_miss'])} (expected 8/8, 7/4): {'pass' if c3 else 'FAIL'}")
        res = run([("WholePliny", "heavy", 0, 0, 0, L) for L in "AB"] + [("Pliny", "heavy", 0, 2, 0, "A"), ("Pliny", "heavy", .5, 2, 449, "A")])
        c2 = True
        for L in "AB":
            r, ref = res[("WholePliny", "heavy", 0, 0, 0, L)], R[L]["heavy"]
            for k in KEYS:
                a, b = (r[k][0], ref[k][0]) if k == "drift" else (r[k], ref[k]); tol = 2e-3 if k == "drift" else 1e-9
                if abs(a - b) > tol: c2 = False; L1.append(f"  - mismatch {L} {k}: {a} vs T448 {b}")
        L1.append(f"- C2 positive control: whole-Pliny heavy at p=0 reproduces T448 heavy Pliny in A and B: {'pass' if c2 else 'FAIL'}")
        r0, r5 = res[("Pliny", "heavy", 0, 2, 0, "A")], res[("Pliny", "heavy", .5, 2, 449, "A")]
        c4 = r5["near"] > r0["near"] and r5["oneedit"] > r0["oneedit"]
        L1.append(f"- C4 mechanism, A: near-repeat excess {r0['near']:+.1%} -> {r5['near']:+.1%}, one-edit share {r0['oneedit']:.1%} -> {r5['oneedit']:.1%}"
                  f" at p=.5,k=2: {'pass' if c4 else 'FAIL'}")
        ok = rnd_ok and c3 and c2 and c4
        txt = ["## T449 controls", "", f"Words: Pliny 20-27 {G['len']['Pliny']}, Apicius {G['len']['Apicius']}, whole Pliny {G['len']['WholePliny']}", ""] + L1 + ["", f"Controls pass: {ok}", ""]
        (out / "controls.md").write_text("\n".join(txt)); json.dump({"ok": ok}, open(out / "controls.json", "w")); print("\n".join(txt))
        return
    if not json.load(open(out / "controls.json"))["ok"]: print("controls failed; no scoring"); return
    if stage == "grid":
        jobs = [(t, kd, p, k, s, "A") for t in ("Pliny", "Apicius") for kd in ("heavy", "plain") for p, k in [(0, 0)] + GRID for s in seeds_for(p)]
        res = run(jobs); P = {}
        for t in ("Pliny", "Apicius"):
            for kd in ("heavy", "plain"):
                for p, k in [(0, 0)] + GRID:
                    P[f"{t}|{kd}|{p}|{k}"] = point([res[(t, kd, p, k, s, "A")] for s in seeds_for(p)], "A", R)
        choice = {}
        for t in ("Pliny", "Apicius"):
            for kd in ("heavy", "plain"):
                best = min(GRID, key=lambda pk: (P[f"{t}|{kd}|{pk[0]}|{pk[1]}"]["misses"], pk[0], pk[1])); choice[f"{t}|{kd}"] = list(best)
        json.dump({"points": P, "choice": choice}, open(out / "grid_A.json", "w"))
        mA = set(R["A"]["heavy_miss"]); lines = ["## T449 grid, layout A only", "",
              f"T448 heavy Pliny misses on A: {len(mA)} ({', '.join(sorted(mA))}); Timm {len(R['A']['timm_miss'])}", ""]
        for t in ("Pliny", "Apicius"):
            for kd in ("heavy", "plain"):
                lines += [f"### {t} {kd}", "", "| p | k | misses (per seed) | moved vs T448 heavy Pliny | broken | missed traits |", "|---:|---:|---|---:|---:|---|"]
                for p, k in [(0, 0)] + GRID:
                    q = P[f"{t}|{kd}|{p}|{k}"]; ms = set(q["matched"]); moved = sorted(mA & ms); broken = sorted(set(KEYS) - mA - ms)
                    star = " **chosen**" if [p, k] == choice[f"{t}|{kd}"] else ""
                    lines.append(f"| {p} | {k if p else '-'} | {q['misses']} ({','.join(map(str, q['per_seed']))}){star} | {len(moved)} ({','.join(moved)}) | {len(broken)} | {','.join(k_ for k_ in KEYS if k_ not in ms)} |")
                lines.append("")
        (out / "grid_A.md").write_text("\n".join(lines)); print("\n".join(lines)); return
    if stage == "lowp":
        LP = [(p, k) for p in (0.03, 0.06, 0.10) for k in KS]
        jobs = [("Pliny", "heavy", p, k, s, L) for p, k in LP for s in SEEDS for L in "AB"]
        res = run(jobs)
        lines = ["## T449 exploratory: low copy rates, Pliny 20-27 heavy (not in the plan's grid; chosen after seeing the overshoot)", "",
                 "| p | k | A misses | B misses | A near-repeat | B near-repeat | A one-edit | B one-edit | A misses | B misses |", "|---|---|---|---|---|---|---|---|---|---|"][:2]
        lines += ["| p | k | A misses (per seed) | B misses (per seed) | near A | near B | one-edit A | one-edit B | A missed | B missed |", "|---:|---:|---|---|---:|---:|---:|---:|---|---|"]
        for p, k in LP:
            qa = point([res[("Pliny", "heavy", p, k, s, "A")] for s in SEEDS], "A", R); qb = point([res[("Pliny", "heavy", p, k, s, "B")] for s in SEEDS], "B", R)
            ma = ",".join(x for x in KEYS if x not in qa["matched"]); mb = ",".join(x for x in KEYS if x not in qb["matched"])
            lines.append(f"| {p} | {k} | {qa['misses']} ({','.join(map(str, qa['per_seed']))}) | {qb['misses']} ({','.join(map(str, qb['per_seed']))}) | {qa['median']['near']:+.0%} | {qb['median']['near']:+.0%} | {qa['median']['oneedit']:.1%} | {qb['median']['oneedit']:.1%} | {ma} | {mb} |")
        (out / "explore_lowp.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines)); return
    if stage in ("final", "explore"):
        gj = json.load(open(out / "grid_A.json")); ch = gj["choice"]; PA = gj["points"]
        if stage == "final":
            need = {}
            for t in ("Pliny", "Apicius"):
                hp = tuple(ch[f"{t}|heavy"]); pp = tuple(ch[f"{t}|plain"])
                for kd, pk in (("heavy", hp), ("plain", pp), ("plain", hp)): need[(t, kd, *pk)] = 1
                for kd in ("heavy", "plain"): need[(t, kd, 0, 0)] = 1
        else:
            need = {(t, kd, p, k): 1 for t in ("Pliny", "Apicius") for kd in ("heavy", "plain") for p, k in GRID}
        jobs = [(t, kd, p, k, s, "B") for (t, kd, p, k) in need for s in seeds_for(p)]
        res = run(jobs); P = {}
        for (t, kd, p, k) in need: P[f"{t}|{kd}|{p}|{k}"] = point([res[(t, kd, p, k, s, "B")] for s in seeds_for(p)], "B", R)
        json.dump(P, open(out / ("final_B.json" if stage == "final" else "explore_B.json"), "w"))
        if stage == "explore":
            lines = ["## T449 exploratory: full grid on layout B (chosen after seeing nothing new; labeled exploratory)", ""]
            for t in ("Pliny", "Apicius"):
                for kd in ("heavy", "plain"):
                    lines += [f"### {t} {kd}", "", "| p | k | A misses | B misses (per seed) |", "|---:|---:|---:|---|"]
                    for p, k in GRID:
                        q = P[f"{t}|{kd}|{p}|{k}"]; lines.append(f"| {p} | {k} | {PA[f'{t}|{kd}|{p}|{k}']['misses']} | {q['misses']} ({','.join(map(str, q['per_seed']))}) |")
                    lines.append("")
            (out / "explore_B.md").write_text("\n".join(lines)); print("\n".join(lines)); return
        mA = set(R["A"]["heavy_miss"]); lines = ["## T449 results", ""]
        verdicts = {}
        for t in ("Pliny", "Apicius"):
            hp = ch[f"{t}|heavy"]; pp = ch[f"{t}|plain"]
            key = lambda kd, pk, PP: PP[f"{t}|{kd}|{pk[0]}|{pk[1]}"]
            Ah, Bh = key("heavy", hp, PA), key("heavy", hp, P)
            Bp_own, Bp_at = key("plain", pp, P), key("plain", hp, P)
            Ap_own = key("plain", pp, PA)
            B0h, B0p = P[f"{t}|heavy|0|0"], P[f"{t}|plain|0|0"]
            moved = sorted(mA & set(Ah["matched"])); broken = sorted(set(KEYS) - mA - set(Ah["matched"]))
            anymoved = max(len(mA & set(PA[f"{t}|heavy|{p}|{k}"]["matched"])) for p, k in GRID)
            fav = Bh["misses"] < len(R["B"]["timm_miss"]) and Bh["misses"] < len(R["B"]["heavy_miss"])
            ref = anymoved < 2
            v = "favored" if fav else ("refuted" if ref else "undecided"); verdicts[t] = v
            lines += [f"### {t}", "",
                      f"Chosen heavy point (A only): p={hp[0]}, k={hp[1]}; A misses {Ah['misses']}; moved vs T448 heavy Pliny {len(moved)} ({', '.join(moved)}), broken {len(broken)} ({', '.join(broken)}).",
                      f"Best moved count over the grid on A: {anymoved}.", "",
                      "| Quantity | A misses | B misses (per seed) |", "|---|---:|---|",
                      f"| Timm (T448) | {len(R['A']['timm_miss'])} | {len(R['B']['timm_miss'])} |",
                      f"| T448 heavy Pliny (whole text) | {len(R['A']['heavy_miss'])} | {len(R['B']['heavy_miss'])} |",
                      f"| {t} heavy, p=0 | {PA[f'{t}|heavy|0|0']['misses']} | {B0h['misses']} |",
                      f"| {t} plain, p=0 | {PA[f'{t}|plain|0|0']['misses']} | {B0p['misses']} |",
                      f"| {t} heavy + copy at chosen point (p={hp[0]}, k={hp[1]}) | {Ah['misses']} | {Bh['misses']} ({','.join(map(str, Bh['per_seed']))}) |",
                      f"| {t} plain + copy at its own best A point (p={pp[0]}, k={pp[1]}) | {Ap_own['misses']} | {Bp_own['misses']} ({','.join(map(str, Bp_own['per_seed']))}) |",
                      f"| {t} plain + copy at the heavy point | {PA[f'{t}|plain|{hp[0]}|{hp[1]}']['misses']} | {Bp_at['misses']} ({','.join(map(str, Bp_at['per_seed']))}) |", "",
                      f"Copying alone does as well as abbreviation + copying on B: own point {Bp_own['misses'] <= Bh['misses']}, heavy point {Bp_at['misses'] <= Bh['misses']}.",
                      f"Verdict ({t}): {v}", ""]
            tg = R["B"]["target"]
            lines += [f"Layout B trait detail, {t} (value, matched seeds of 5):", "", f"| Trait | Voynich B | Timm | T448 heavy Pliny | {t} heavy p=0 | {t} heavy+copy | {t} plain+copy (own) |", "|---|---:|---:|---:|---:|---:|---:|"]
            def c(q, k): return f"{cell(k, q['median'][k])} ({sum(SC.match(k, r[k], tg[k]) for r in q['runs'])}/{q['n']})"
            for k in KEYS:
                lines.append(f"| {SC.LABEL[k]} | {cell(k, tg[k])} | {cell(k, R['B']['timm'][k])} | {cell(k, R['B']['heavy'][k])} | {c(B0h, k)} | {c(Bh, k)} | {c(Bp_own, k)} |")
            lines.append("")
        lines += ["### Verdict", "", f"Pliny 20-27 (decides): {verdicts['Pliny']}. Apicius (replication): {verdicts['Apicius']}."]
        (out / "results.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))


if __name__ == "__main__": main()
