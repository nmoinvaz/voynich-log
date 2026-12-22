"""T472: glyph-group tables used in turn. Plan: results/t472/plan.md (written before any scoring).
Process tested: the scribe keeps n tables (one strip started at n places) and takes the next table for each word-half unit, going
back to table 0 at each line, paragraph or page. A unit's table is its position mod n from the restart.
Statistic: index of coincidence IC(n) of T423's blind word-half units inside classes (position mod n), against shuffles of the units
inside each paragraph (units swap only among slots of the same role; the plain shuffle is a check). z_L is the literal z of IC(n).
The guard z_G is the z of D(n) = IC(n) - mean IC over n-3..n+3 (a spike at n, not a trend), since local repetition and line
position raise IC at every n alike.
Phases: control (positive: Naibbe re-spelled with n rotated tables poured into the real line shape; negative: original Naibbe and
one table), voynich (A, B, three segmenter seeds), report.
Usage: t472_cycle_tables.py REPO BIBLES WORK DL OUTDIR WORKERS [control|voynich|report]"""
import collections, csv, json, random, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t325_oddity_screen as T  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402
import t423_halves_solve as H  # noqa: E402
from anomaly_map import headers  # noqa: E402

LEVELS = ("line", "paragraph", "page")
NMAX, NS, ZBAR = 29, tuple(range(1, 30)), 4.0
TEST_N = tuple(range(2, 27))
PLANT_N, REPS, FA_REPS, SHUF_CTL, SHUF_VOY = (2, 3, 6, 13), 8, 12, 200, 1000
G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
ROLE = {"W": 0, "U": 0, "P": 1, "S": 2}
ARGS, ST = None, {}


def init(args):
    global ARGS
    ARGS = args; repo, _, dl = args; mx.setup(str(repo), str(dl))
    rows = T.zl_lines(repo); hdr = headers(repo)
    ST["layout"] = {l: T.build(rows, l, hdr) for l in "AB"}
    O.NWORDS = 10 ** 9; O.ARGS = args
    pages, truth, _, _ = O.parse(repo); ws = [w for pg in pages for w in pg]; it = iter(truth)
    ST["words"] = [(w, [next(it) for _ in w]) for w in ws]
    strip = collections.defaultdict(dict)
    for r in csv.DictReader(open(Path(repo) / "voynich_20261028/controls/references/naibbe_tables.csv", encoding="utf-8-sig")):
        role, tab, let = r["code"].split("_")
        strip[{"unigram": "U", "prefix": "P", "suffix": "S"}[role]][tab, let] = r["glyphs"]
    ST["letters"] = sorted({l for k in strip for _, l in strip[k]}); assert len(ST["letters"]) == 23
    tabs = ("alpha", "beta1", "beta2", "beta3", "gamma1", "gamma2")
    ST["strip"] = {k: [strip[k][t, l] for t in tabs for l in ST["letters"]] for k in strip}; assert all(len(v) == 138 for v in ST["strip"].values())


def slots(paras, uw):
    """uw[p][l][w] = tuple of (role, string). Arrays per slot: unit id, role code, paragraph, position at the three restarts."""
    uid, unit, role, para, pos = {}, [], [], [], [[], [], []]
    pg = collections.Counter()
    for pi, p in enumerate(paras):
        pp = 0
        for li, ln in enumerate(p["lines"]):
            lp = 0
            for wi in range(len(ln)):
                for u in uw[pi][li][wi]:
                    unit.append(uid.setdefault(u, len(uid))); role.append(ROLE[u[0]]); para.append(pi)
                    pos[0].append(lp); pos[1].append(pp); pos[2].append(pg[p["page"]]); lp += 1; pp += 1; pg[p["page"]] += 1
    return dict(unit=np.array(unit, np.int64), role=np.array(role), para=np.array(para), pos=[np.array(x) for x in pos], nu=len(uid))


def blind_units(paras, seed):
    """T423's mdl segmenter on the layout's words (pages in first-seen order, as T351 layout_pages), then back into paragraphs."""
    by = collections.OrderedDict()
    for p in paras: by.setdefault(p["page"], []).extend(w for ln in p["lines"] for w in ln)
    segs = dict(zip(by, H.segment(list(by.values()), "mdl", random.Random(seed))))
    ptr = collections.Counter(); out = []
    for p in paras:
        pl = []
        for ln in p["lines"]:
            wl = []
            for w in ln:
                u = segs[p["page"]][ptr[p["page"]]]; ptr[p["page"]] += 1
                assert "".join(x[1] for x in u) == "".join(w); wl.append(u)
            pl.append(wl)
        out.append(pl)
    return out


class Scorer:
    def __init__(s, S):
        s.U = S["nu"]; s.keys = {}; s.den = {}
        for lv in range(3):
            for n in NS:
                cls = S["pos"][lv] % n; s.keys[lv, n] = (cls * s.U).astype(np.int64)
                c = np.bincount(cls, minlength=n).astype(np.float64); s.den[lv, n] = (c * (c - 1)).sum()

    def ic(s, units):
        out = np.zeros((3, len(NS)))
        for (lv, n), k in s.keys.items():
            c = np.bincount(k + units, minlength=n * s.U).astype(np.float64); out[lv, n - 1] = (c * (c - 1)).sum() / max(s.den[lv, n], 1)
        return out


def guard(ic):
    """D(n) for n = 1..NMAX (valid for 2..26): IC(n) minus the mean IC of n-3..n+3 without n, inside 1..NMAX. ic[..., n-1]."""
    d = np.zeros_like(ic)
    for n in NS:
        nb = [m for m in range(max(1, n - 3), min(NMAX, n + 3) + 1) if m != n]
        d[..., n - 1] = ic[..., n - 1] - ic[..., [m - 1 for m in nb]].mean(-1)
    return d


def zscores(obs, null):
    return (obs - null.mean(0)) / np.maximum(null.std(0, ddof=1), 1e-12)


def evaluate(S, nsh, rnd, plain=False):
    sc = Scorer(S); obs = sc.ic(S["unit"]); rs = np.random.default_rng(rnd.randrange(2 ** 32)); N = len(S["unit"]); res = {}
    for name, grp in (("role", S["para"] * 3 + S["role"]),) + ((("plain", S["para"]),) if plain else ()):
        base = np.argsort(grp, kind="stable"); null = []
        for _ in range(nsh):
            idx = np.lexsort((rs.random(N), grp)); u = np.empty_like(S["unit"]); u[base] = S["unit"][idx]; null.append(sc.ic(u))
        null = np.array(null)
        res[name] = dict(zL=zscores(obs, null).round(2).tolist(), zG=zscores(guard(obs), guard(null)).round(2).tolist())
    res["N"] = N; res["units"] = S["nu"]
    return res


def generate(layout, kind, n, level, rnd):
    """Returns paragraphs of true units (role, string) laid on the layout, and the same words as glyph tuples."""
    paras = ST["layout"][layout]; need = sum(len(ln) for p in paras for ln in p["lines"])
    r0 = rnd.randrange(0, len(ST["words"]) - need); W = iter(ST["words"][r0:r0 + need])
    offs = [(k * 138) // n for k in range(n)]; order = list(range(n)); rnd.shuffle(order); phase = rnd.randrange(138); li_ = {l: i for i, l in enumerate(ST["letters"])}
    lv = LEVELS.index(level); pg = collections.Counter(); tu, gw = [], []
    for p in paras:
        pp = 0; pt, pgw = [], []
        for ln in p["lines"]:
            lp = 0; lt, lg = [], []
            for _ in ln:
                units, letters = next(W); nu = []
                for u, y in zip(units, letters):
                    if kind == "naibbe": nu.append(u)
                    else:
                        pos = (lp, pp, pg[p["page"]])[lv]; k = order[pos % n]
                        nu.append((u[0], ST["strip"][u[0]][(li_[y] + offs[k] + phase) % 138]))
                    lp += 1; pp += 1; pg[p["page"]] += 1
                lt.append(tuple(nu)); lg.append(tuple(G.findall("".join(x[1] for x in nu))))
            pt.append(lt); pgw.append(lg)
        tu.append(pt); gw.append(pgw)
    return tu, [dict(page=p["page"], lines=g) for p, g in zip(paras, gw)]


def control_job(spec):
    kind, n, level, layout, rep = spec; rnd = random.Random(f"472-{kind}-{n}-{level}-{layout}-{rep}")
    true_u, gp = generate(layout, kind, n, level, rnd); paras = ST["layout"][layout]; out = dict(kind=kind, n=n, level=level, layout=layout, rep=rep)
    out["oracle"] = evaluate(slots(paras, true_u), SHUF_CTL, rnd)
    out["blind"] = evaluate(slots(paras, blind_units(gp, f"472c-{kind}-{n}-{level}-{layout}-{rep}")), SHUF_CTL, rnd)
    return out


def voynich_job(spec):
    lang, sseed = spec; paras = ST["layout"][lang]; rnd = random.Random(f"472v-{lang}-{sseed}")
    seed = f"423-seg-{lang}" if sseed == 0 else f"423-seg-{lang}-s{sseed}"
    S = slots(paras, blind_units(paras, seed)); return dict(lang=lang, seg=sseed, **evaluate(S, SHUF_VOY, rnd, plain=True))


def run(fn, specs, key, workers, path):
    done = {key(r) for r in (json.loads(l) for l in open(path)) } if path.exists() else set()
    todo = [s for s in specs if tuple(s) not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS,)) as ex, open(path, "a") as f:
        for r in ex.map(fn, todo):
            f.write(json.dumps(r) + "\n"); f.flush(); print("done", {k: r[k] for k in r if k in ("kind", "n", "level", "layout", "rep", "lang", "seg")}, file=sys.stderr, flush=True)


def load(p): return [json.loads(l) for l in open(p)] if p.exists() else []


def control_specs():
    sp = [("plant", n, lv, ly, r) for n in PLANT_N for lv in LEVELS for ly in "AB" for r in range(REPS)]
    sp += [(k, n, "line", ly, r) for k, n in (("naibbe", 0), ("plant", 1)) for ly in "AB" for r in range(FA_REPS)]
    return sp


def report(od):
    ctl = load(od / "control.jsonl"); vo = load(od / "voynich.jsonl"); md = ["# T472: glyph-group tables used in turn\n"]
    z = lambda r, arm, w, n, lv: r[arm]["role"][w][lv][n - 1]
    md += ["## Positive control: planted n rotated tables, detected = z > 4 at the planted n and the matching restart (8 replicates per cell)\n",
           "| Restart | n | Layout | Blind z_L | Blind z_G | Oracle z_L | Oracle z_G |", "|---|---:|---|---:|---:|---:|---:|"]
    ok = {w: {} for w in ("zL", "zG")}
    for lv in LEVELS:
        for w in ("zL", "zG"): ok[w][lv] = True
        for n in PLANT_N:
            for ly in "AB":
                rs = [r for r in ctl if r["kind"] == "plant" and r["n"] == n and r["level"] == lv and r["layout"] == ly]
                if not rs: continue
                rate = {(a, w): sum(z(r, a, w, n, LEVELS.index(lv)) > ZBAR for r in rs) / len(rs) for a in ("blind", "oracle") for w in ("zL", "zG")}
                for w in ("zL", "zG"): ok[w][lv] &= rate["blind", w] >= .9 and len(rs) == REPS
                md.append(f"| {lv} | {n} | {ly} | {rate['blind', 'zL']:.0%} | {rate['blind', 'zG']:.0%} | {rate['oracle', 'zL']:.0%} | {rate['oracle', 'zG']:.0%} |")
    md += ["\n## Negative control: original Naibbe and one table; false alarm = any z > 4 at any n 2..26 (blind units, 24 runs per kind)\n",
           "| Texts | Restart | z_L false alarms | z_G false alarms | oracle units: z_L / z_G | runs |", "|---|---|---:|---:|---|---:|"]
    fa = {w: {lv: 0.0 for lv in LEVELS} for w in ("zL", "zG")}
    neg = [r for r in ctl if r["kind"] == "naibbe" or (r["kind"] == "plant" and r["n"] == 1)]
    for lv in LEVELS:
        for w in ("zL", "zG"):
            fa[w][lv] = sum(max(r["blind"]["role"][w][LEVELS.index(lv)][n - 1] for n in TEST_N) > ZBAR for r in neg) / max(len(neg), 1)
    for kind in ("naibbe", "plant"):
        rs = [r for r in neg if r["kind"] == kind]
        for lv in LEVELS:
            a = [sum(max(r["blind"]["role"][w][LEVELS.index(lv)][n - 1] for n in TEST_N) > ZBAR for r in rs) for w in ("zL", "zG")]
            o = [sum(max(r["oracle"]["role"][w][LEVELS.index(lv)][n - 1] for n in TEST_N) > ZBAR for r in rs) for w in ("zL", "zG")]
            md.append(f"| {'original Naibbe' if kind == 'naibbe' else 'one table'} | {lv} | {a[0]} | {a[1]} | {o[0]} / {o[1]} | {len(rs)} |")
    usable = {w: {lv: bool(ok[w][lv]) and bool(neg) and fa[w][lv] <= .05 for lv in LEVELS} for w in ok}
    usable["zL"] = {lv: usable["zL"][lv] and usable["zG"][lv] for lv in LEVELS}  # the decision needs the spike statistic: a level is testable only if z_G passes too
    md.append("\n## Control verdict per restart level (usable = 90% detected at n 2, 3, 6, 13 in A and B with blind units, and at most 5% false alarms; a level is testable only if both statistics are usable)\n\n| Restart | z_L testable | z_G usable |\n|---|---|---|")
    md += [f"| {lv} | {'yes' if usable['zL'][lv] else 'no'} | {'yes' if usable['zG'][lv] else 'no'} |" for lv in LEVELS]
    if not any(usable["zL"].values()) or not ctl:
        md.append("\nVerdict: control-failed. The Voynich was not scored.\n"); (od / "t472.md").write_text("\n".join(md)); print("\n".join(md)); return
    if not vo:
        md.append("\nControls pass for the levels above. The Voynich was not scored in this run.\n"); (od / "t472.md").write_text("\n".join(md)); print("\n".join(md)); return
    V = {(r["lang"], r["seg"]): r for r in vo}
    md += ["\n## Voynich (null: units shuffled inside paragraphs, same role; 1000 shuffles; segmenter seed 0 = T423's)\n"]
    hits = {}
    for lv in LEVELS:
        i = LEVELS.index(lv); md += [f"### Restart per {lv}\n", "| Lang | max z_L (n) | n with z_L > 4 | n with z_G > 4 | max z_G (n) |", "|---|---|---|---|---|"]
        for ly in "AB":
            r = V.get((ly, 0))
            if not r: continue
            zl, zg = r["role"]["zL"][i], r["role"]["zG"][i]
            mL, mG = max(TEST_N, key=lambda n: zl[n - 1]), max(TEST_N, key=lambda n: zg[n - 1])
            hl, hg = [n for n in TEST_N if zl[n - 1] > ZBAR], [n for n in TEST_N if zg[n - 1] > ZBAR]
            hits[lv, ly] = (set(hl), set(hg))
            md.append(f"| {ly} | {zl[mL - 1]:.1f} ({mL}) | {len(hl)}: {hl[:12]} | {len(hg)}: {hg[:12]} | {zg[mG - 1]:.1f} ({mG}) |")
    both = {lv: (hits.get((lv, "A"), (set(), set()))[0] & hits.get((lv, "B"), (set(), set()))[0],
                 hits.get((lv, "A"), (set(), set()))[1] & hits.get((lv, "B"), (set(), set()))[1]) for lv in LEVELS}
    stable = lambda lv, n: all(V.get((ly, s)) and V[ly, s]["role"]["zG"][LEVELS.index(lv)][n - 1] > ZBAR for ly in "AB" for s in (1, 2))
    fav = [(lv, n) for lv in LEVELS if usable["zL"][lv] and usable["zG"][lv] for n in sorted(both[lv][0] & both[lv][1])]
    anyG = [(lv, ly, sorted(hits[lv, ly][1])) for lv in LEVELS if usable["zG"][lv] for ly in "AB" if (lv, ly) in hits and hits[lv, ly][1]]
    md += ["\n### Same n in A and B", "", "| Restart | z_L > 4 in both | z_G > 4 in both |", "|---|---|---|"] + [f"| {lv} | {sorted(both[lv][0])} | {sorted(both[lv][1])} |" for lv in LEVELS]
    md += ["", "### Segmenter seeds 1 and 2 (z_G at the seed-0 hits)", ""] + [f"- {lv} n={n}: stable over seeds 1, 2 = {stable(lv, n)}" for lv, n in fav]
    if fav and all(stable(lv, n) for lv, n in fav): verdict = f"favored: z_L and z_G > 4 in A and B at {fav}"
    elif fav or anyG: verdict = f"undecided: z_G > 4 in one language only or not stable over seeds ({fav or anyG})"
    elif any(usable["zG"].values()): verdict = f"refuted at restart levels {[lv for lv in LEVELS if usable['zG'][lv]]}: no spike at any n in both languages (untestable: {[lv for lv in LEVELS if not usable['zG'][lv]]})"
    else: verdict = "undecided: the guard is not usable at any level"
    md.append(f"\nVerdict: {verdict}\n")
    (od / "t472.md").write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    ARGS = (repo, bib, dl); od.mkdir(parents=True, exist_ok=True)
    if phase == "control": run(control_job, control_specs(), lambda r: (r["kind"], r["n"], r["level"], r["layout"], r["rep"]), workers, od / "control.jsonl")
    elif phase == "voynich":
        if not (od / "control.jsonl").exists(): sys.exit("run the controls first")
        run(voynich_job, [(l, s) for s in (0, 1, 2) for l in "AB"], lambda r: (r["lang"], r["seg"]), workers, od / "voynich.jsonl")
    elif phase == "report": report(od)
