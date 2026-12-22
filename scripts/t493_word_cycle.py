"""T493: tables used in turn, counted by whole word. Plan: results/t493/plan.md (written before any scoring).
The scribe takes the next of n tables for each whole word, going back to table 0 at each line, paragraph or page.
Unit = the written word (no segmenter). Statistic, null and guard as in T472 (IC by word position mod n; z_L; z_G on
D(n) = IC(n) - mean IC(n-3..n+3)); the null shuffles words inside each paragraph among slots of the same line role.
Usage: t493_word_cycle.py REPO BIBLES WORK DL OUTDIR WORKERS [control|voynich|report]"""
import collections, json, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import t472_cycle_tables as C  # noqa: E402

LEVELS, NS, TEST_N, ZBAR, ZLOW = C.LEVELS, C.NS, C.TEST_N, 4.0, 2.0
PLANT_N, REPS, FA_REPS, SHUF_CTL, SHUF_VOY = (2, 3, 6, 13), 8, 24, 200, 1000


def slots(paras, words):
    """words[p][l][w] = word string. Arrays per slot: word-type id, line role, paragraph, position at the three restarts."""
    uid, unit, role, para, pos = {}, [], [], [], [[], [], []]
    pg = collections.Counter()
    for pi, p in enumerate(paras):
        pp = 0
        for li, ln in enumerate(p["lines"]):
            nl = len(ln)
            for wi in range(nl):
                unit.append(uid.setdefault(words[pi][li][wi], len(uid))); role.append(0 if wi == 0 else 2 if wi == nl - 1 else 1)
                para.append(pi); pos[0].append(wi); pos[1].append(pp); pos[2].append(pg[p["page"]]); pp += 1; pg[p["page"]] += 1
    return dict(unit=np.array(unit, np.int64), role=np.array(role), para=np.array(para), pos=[np.array(x) for x in pos], nu=len(uid))


def evaluate(S, nsh, rnd, plain=False):
    sc = C.Scorer(S); obs = sc.ic(S["unit"]); rs = np.random.default_rng(rnd.randrange(2 ** 32)); N = len(S["unit"]); res = {}
    for name, grp in (("role", S["para"] * 3 + S["role"]),) + ((("plain", S["para"]),) if plain else ()):
        base = np.argsort(grp, kind="stable"); null = []
        for _ in range(nsh):
            idx = np.lexsort((rs.random(N), grp)); u = np.empty_like(S["unit"]); u[base] = S["unit"][idx]; null.append(sc.ic(u))
        null = np.array(null)
        res[name] = dict(zL=C.zscores(obs, null).round(2).tolist(), zG=C.zscores(C.guard(obs), C.guard(null)).round(2).tolist())
    res["N"] = N; res["types"] = S["nu"]
    return res


def generate(layout, kind, n, level, rnd):
    """Whole-word planting: the word at class c takes table order[c]; all its units are respelled from that table."""
    ST = C.ST; paras = ST["layout"][layout]; need = sum(len(ln) for p in paras for ln in p["lines"])
    r0 = rnd.randrange(0, len(ST["words"]) - need); W = iter(ST["words"][r0:r0 + need])
    offs = [(k * 138) // n for k in range(n)]; order = list(range(n)); rnd.shuffle(order); phase = rnd.randrange(138)
    li_ = {l: i for i, l in enumerate(ST["letters"])}; lv = LEVELS.index(level); pg = collections.Counter(); out = []
    for p in paras:
        pp = 0; pw = []
        for ln in p["lines"]:
            lw = []
            for wi in range(len(ln)):
                units, letters = next(W)
                if kind == "naibbe": s = "".join(u[1] for u in units)
                else:
                    k = order[(wi, pp, pg[p["page"]])[lv] % n]
                    s = "".join(ST["strip"][u[0]][(li_[y] + offs[k] + phase) % 138] for u, y in zip(units, letters))
                lw.append(s); pp += 1; pg[p["page"]] += 1
            pw.append(lw)
        out.append(pw)
    return out


def control_job(spec):
    kind, n, level, layout, rep = spec; rnd = random.Random(f"493-{kind}-{n}-{level}-{layout}-{rep}")
    w = generate(layout, kind, n, level, rnd)
    return dict(kind=kind, n=n, level=level, layout=layout, rep=rep, **evaluate(slots(C.ST["layout"][layout], w), SHUF_CTL, rnd))


def voynich_job(spec):
    (lang,) = spec; paras = C.ST["layout"][lang]; rnd = random.Random(f"493v-{lang}")
    return dict(lang=lang, **evaluate(slots(paras, [[["".join(w) for w in ln] for ln in p["lines"]] for p in paras]), SHUF_VOY, rnd, plain=True))


def control_specs():
    sp = [("plant", n, lv, ly, r) for n in PLANT_N for lv in LEVELS for ly in "AB" for r in range(REPS)]
    sp += [(k, n, "line", ly, r) for k, n in (("naibbe", 0), ("plant", 1)) for ly in "AB" for r in range(FA_REPS)]
    return sp


def run(fn, specs, key, workers, path):
    done = {key(r) for r in (json.loads(l) for l in open(path))} if path.exists() else set()
    todo = [s for s in specs if tuple(s) not in done]
    with ProcessPoolExecutor(workers, initializer=C.init, initargs=(C.ARGS,)) as ex, open(path, "a") as f:
        for r in ex.map(fn, todo):
            f.write(json.dumps(r) + "\n"); f.flush(); print("done", {k: r[k] for k in r if k in ("kind", "n", "level", "layout", "rep", "lang")}, file=sys.stderr, flush=True)


def load(p): return [json.loads(l) for l in open(p)] if p.exists() else []


def report(od):
    ctl = load(od / "control.jsonl"); vo = load(od / "voynich.jsonl"); md = ["# T493: tables used in turn, counted by whole word\n"]
    zz = lambda r, w, n, lv: r["role"][w][lv][n - 1]
    md += ["## Positive control: n tables planted over whole words; detected = z_L > 4 and z_G > 4 at the planted n and matching restart (8 replicates per cell)\n",
           "| Restart | n | Layout | z_L > 4 | z_G > 4 | both | z_G > 2 | mean z_G |", "|---|---:|---|---:|---:|---:|---:|---:|"]
    ok = {lv: True for lv in LEVELS}
    for lv in LEVELS:
        i = LEVELS.index(lv)
        for n in PLANT_N:
            for ly in "AB":
                rs = [r for r in ctl if r["kind"] == "plant" and r["n"] == n and r["level"] == lv and r["layout"] == ly]
                if not rs: ok[lv] = False; continue
                f = lambda c: sum(c(r) for r in rs) / len(rs)
                both = f(lambda r: zz(r, "zL", n, i) > ZBAR and zz(r, "zG", n, i) > ZBAR)
                ok[lv] &= both >= .9 and len(rs) == REPS
                md.append(f"| {lv} | {n} | {ly} | {f(lambda r: zz(r, 'zL', n, i) > ZBAR):.0%} | {f(lambda r: zz(r, 'zG', n, i) > ZBAR):.0%} | {both:.0%} | "
                          f"{f(lambda r: zz(r, 'zG', n, i) > ZLOW):.0%} | {np.mean([zz(r, 'zG', n, i) for r in rs]):.1f} |")
    md += ["\n## Negative control: original Naibbe words and one table; false alarm = any n 2..26 above 4 (48 runs per kind)\n",
           "| Texts | Restart | z_L alone | z_G alone | both at the same n | runs |", "|---|---|---:|---:|---:|---:|"]
    fa = {lv: 1.0 for lv in LEVELS}; worst = {lv: 0 for lv in LEVELS}
    for kind in ("naibbe", "plant"):
        rs = [r for r in ctl if (r["kind"] == "naibbe" if kind == "naibbe" else r["kind"] == "plant" and r["n"] == 1)]
        for lv in LEVELS:
            i = LEVELS.index(lv)
            a = sum(max(zz(r, "zL", n, i) for n in TEST_N) > ZBAR for r in rs); g = sum(max(zz(r, "zG", n, i) for n in TEST_N) > ZBAR for r in rs)
            b = sum(any(zz(r, "zL", n, i) > ZBAR and zz(r, "zG", n, i) > ZBAR for n in TEST_N) for r in rs)
            worst[lv] = max(worst[lv], b / max(len(rs), 1)) if rs else 1.0
            md.append(f"| {'original Naibbe' if kind == 'naibbe' else 'one table'} | {lv} | {a} | {g} | {b} | {len(rs)} |")
    have_neg = any(r["kind"] == "naibbe" for r in ctl) and any(r["kind"] == "plant" and r["n"] == 1 for r in ctl)
    usable = {lv: bool(ok[lv]) and have_neg and worst[lv] <= .05 for lv in LEVELS}
    md += ["\n## Control verdict per restart level (testable = >= 90% detected at n 2, 3, 6, 13 in A and B, and <= 5% false alarms)\n", "| Restart | testable |", "|---|---|"]
    md += [f"| {lv} | {'yes' if usable[lv] else 'no'} |" for lv in LEVELS]
    if not any(usable.values()):
        md.append("\nVerdict: control-failed. The Voynich was not scored.\n"); (od / "t493.md").write_text("\n".join(md)); print("\n".join(md)); return
    if not vo:
        md.append("\nControls pass for the levels above. The Voynich was not scored in this run.\n"); (od / "t493.md").write_text("\n".join(md)); print("\n".join(md)); return
    V = {r["lang"]: r for r in vo}
    md += ["\n## Voynich (null: words shuffled inside paragraphs, same line role; 1000 shuffles)\n", "| Restart | Lang | max z_L (n) | max z_G (n) | n with z_G > 4 | n with z_G > 2 | testable |", "|---|---|---|---|---|---|---|"]
    hit4, hit2, both = {}, {}, {}
    for lv in LEVELS:
        i = LEVELS.index(lv)
        for ly in "AB":
            r = V.get(ly)
            if not r: continue
            zl, zg = r["role"]["zL"][i], r["role"]["zG"][i]
            mL, mG = max(TEST_N, key=lambda n: zl[n - 1]), max(TEST_N, key=lambda n: zg[n - 1])
            hit4[lv, ly] = [n for n in TEST_N if zg[n - 1] > ZBAR]; hit2[lv, ly] = [n for n in TEST_N if zg[n - 1] > ZLOW]
            both[lv, ly] = {n for n in TEST_N if zg[n - 1] > ZBAR and zl[n - 1] > ZBAR}
            md.append(f"| {lv} | {ly} | {zl[mL - 1]:.1f} ({mL}) | {zg[mG - 1]:.1f} ({mG}) | {hit4[lv, ly]} | {hit2[lv, ly]} | {'yes' if usable[lv] else 'no'} |")
    if "A" in V and "B" in V and "plain" in V["A"]:
        md += ["\nCheck, plain within-paragraph shuffle (max z_G, n):"]
        for lv in LEVELS:
            i = LEVELS.index(lv); t = []
            for ly in "AB":
                zg = V[ly]["plain"]["zG"][i]; m = max(TEST_N, key=lambda n: zg[n - 1]); t.append(f"{ly} {zg[m - 1]:.1f} ({m})")
            md.append(f"- {lv}: " + "; ".join(t))
    fav = [(lv, n) for lv in LEVELS if usable[lv] for n in sorted(both.get((lv, "A"), set()) & both.get((lv, "B"), set()))]
    anyG = [(lv, ly, hit2[lv, ly]) for lv in LEVELS if usable[lv] for ly in "AB" if hit2.get((lv, ly))]
    cells = sum(len(TEST_N) for lv in LEVELS if usable[lv] for ly in "AB" if (lv, ly) in hit2)
    if fav: verdict = f"favored: z_L and z_G > 4 in A and B at {fav}"
    elif anyG: verdict = f"undecided: no (level, n) with z_L and z_G > 4 in both; z_G > 2 at {anyG} ({sum(len(x[2]) for x in anyG)} of {cells} testable cells; chance expects about {cells * .0228:.1f})"
    else: verdict = f"refuted at restart levels {[lv for lv in LEVELS if usable[lv]]}: no z_G > 2 at any n in A or B (untestable: {[lv for lv in LEVELS if not usable[lv]]})"
    md.append(f"\nVerdict: {verdict}\n"); (od / "t493.md").write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    C.ARGS = (repo, bib, dl); od.mkdir(parents=True, exist_ok=True)
    if phase == "control": run(control_job, control_specs(), lambda r: (r["kind"], r["n"], r["level"], r["layout"], r["rep"]), workers, od / "control.jsonl")
    elif phase == "voynich":
        if not (od / "control.jsonl").exists(): sys.exit("run the controls first")
        run(voynich_job, [(l,) for l in "AB"], lambda r: (r["lang"],), workers, od / "voynich.jsonl")
    elif phase == "report": report(od)
