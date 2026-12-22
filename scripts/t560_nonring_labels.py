"""T560: do non-ring labels lengthen with the transcriber's locus order? Plan: results/t560/plan.md.
Usage: t560_nonring_labels.py REPO BIBLES WORK DL OUT_DIR STAGE
STAGE: counts | screen | full | confirm | score (each reads the previous stage's json from OUT_DIR)"""
import json, math, os, random, sys
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, str(Path(__file__).parent))
import site  # noqa: E402
sys.path.append(site.getusersitepackages())  # -I hides the user site where numpy lives
import numpy as np  # noqa: E402
import t542_ring_angle as t542  # noqa: E402
import t527_ring_label_order as t527  # noqa: E402
from t495_decan_arcs import LOC, HDR  # noqa: E402
from t459_hands import page_info  # noqa: E402
import vx  # noqa: E402

SEED = "560"
RULES = {
    "R1": "strict: one L type, any other locus breaks the run (T542 baseline)",
    "R2": "other locus types ignored; a change of L type breaks the run",
    "R3": "other locus types ignored; all L types on a page form one run",
    "R4": "other locus types ignored; one run per (page, L type), other L types ignored",
    "R5": "as R2, and the '@' paragraph marker starts a new run",
    "R6": "as R3, and the '@' paragraph marker starts a new run",
}
SETS = {"ALL": None, "noP": {"A", "B", "C", "H", "T", "Z"}, "A": {"A"}, "B": {"B"}, "C": {"C"}, "H": {"H"}, "P": {"P"}, "T": {"T"}, "Z": {"Z"}}
MINLAB = 150  # arms with fewer labels in runs of 4+ are not power-tested (structural bar, fixed in the plan)


def records(path):
    """All loci in file order: dict(pg, sec, ty, id, mk, raw, ring). Header lines yield a None break."""
    info = page_info(path); rings = t527.get_rings(path, set(info))
    rid = {i for pg, ty, ls in rings if ty[0] == "L" for i, _ in ls}
    out = []
    for raw in open(path, encoding="utf-8", errors="replace"):
        if HDR.match(raw): out.append(None); continue
        m = LOC.match(raw)
        if not m or m[1] not in info: continue
        i = f"{m[1]}.{m[2]}"
        out.append(dict(pg=m[1], sec=info[m[1]]["section"], ty=m[4], id=i, mk=m[3], raw=m[5].rstrip("\n"), ring=i in rid))
    return out, info, rings


def runs_of(recs, rule, secs):
    """Runs of 4+ non-ring label loci. Each run is a list of records; positions are the order in the list."""
    pages = {}
    for r in recs:
        if r is None or (secs is not None and r["sec"] not in secs): continue
        pages.setdefault(r["pg"], []).append(r)
    runs = []
    lab = lambda r: r["ty"][0] == "L" and not r["ring"]
    for pg, seq in pages.items():
        cur = None
        if rule == "R1":
            for r in seq:
                if not lab(r): cur = None; continue
                if cur is None or cur[-1]["ty"] != r["ty"]: cur = []; runs.append(cur)
                cur.append(r)
        elif rule in ("R2", "R5"):
            for r in seq:
                if not lab(r): continue
                if cur is None or cur[-1]["ty"] != r["ty"] or (rule == "R5" and r["mk"] == "@"): cur = []; runs.append(cur)
                cur.append(r)
        elif rule in ("R3", "R6"):
            for r in seq:
                if not lab(r): continue
                if cur is None or (rule == "R6" and r["mk"] == "@"): cur = []; runs.append(cur)
                cur.append(r)
        elif rule == "R4":
            d = {}
            for r in seq:
                if lab(r): d.setdefault(r["ty"], []).append(r)
            runs += list(d.values())
    return [r for r in runs if len(r) >= 4]


def to_runs(rs_):
    out = []
    for run in rs_:
        W = [t527.clean(r["raw"]) for r in run]
        out.append(dict(pg=run[0]["pg"], type="/".join(sorted({r["ty"] for r in run})), ids=[r["id"] for r in run], raw=[r["raw"] for r in run], W=W, n=len(W), loc=list(range(len(W)))))
    return out


def counts_row(runs):
    return dict(runs=len(runs), labels=sum(r["n"] for r in runs), unreadable=sum(w is None for r in runs for w in r["W"]), pages=len({r["pg"] for r in runs}),
                longest=max((r["n"] for r in runs), default=0))


# ---- fast scorer: same statistic as t542.stat, numpy permutation null
def usable(runs): return [r for r in runs if sum(w is not None for w in r["W"]) >= 3]


def prep(runs):
    P = []
    for r in usable(runs):
        ix = [i for i, w in enumerate(r["W"]) if w is not None]
        b = t527.midrank([r["loc"][i] for i in ix]); mb = sum(b) / len(b); b = np.array([x - mb for x in b]); P.append((ix, b, math.sqrt((b * b).sum())))
    return P


def fast_p(P, W, rn, D):
    """(rho, two-sided p). W: label glyph lists per usable run."""
    tot = den = 0.0; terms = []
    for (ix, b, sb), w in zip(P, W):
        lr = t527.midrank([t527.glen(w[i]) for i in ix]); ma = sum(lr) / len(lr); a = np.array([x - ma for x in lr]); sa = math.sqrt((a * a).sum()); den += len(ix)
        if sa > 0 and sb > 0: k = len(ix) / (sa * sb); tot += k * float(a @ b); terms.append((a, b, k))
    obs = tot / den if den else 0.0
    null = np.zeros(D)
    for a, b, k in terms:
        A = a[np.argsort(rn.random((D, len(a))), axis=1)]; null += k * (A @ b)
    null /= den
    return obs, (1 + int((np.abs(null) >= abs(obs) - 1e-12).sum())) / (D + 1)


def synth_W(runs, amount, rnd):
    """Real labels permuted within each run's readable slots, then planted lengthening by locus order."""
    out = []
    for r in runs:
        ix = [i for i, w in enumerate(r["W"]) if w is not None]; ws = [r["W"][i] for i in ix]; rnd.shuffle(ws)
        W = list(r["W"])
        for i, w in zip(ix, ws): W[i] = [list(x) for x in w]
        a = amount(r) if callable(amount) else amount
        if a: t542.plant(r, "loc", a, rnd, W)
        out.append(W)
    return out


ROWS = {"none": 0, "0.5": .5, "1": 1, "step": lambda r: .5 * (r["n"] - 1)}  # step = +0.5 glyph per position step (descriptive)


def ctl_job(job):
    arm, row, i = job; runs = usable(ARMS[arm])
    rnd = random.Random(f"{SEED}-{arm}-{row}-{i}"); rn = np.random.default_rng(rnd.getrandbits(32))
    return arm, row, fast_p(PREPS[arm], synth_W(runs, ROWS[row], rnd), rn, ND)[1]


def power(arms, rows, nfiles, nd, seedtag=""):
    global ARMS, PREPS, ND, SEED
    ARMS = dict(arms); PREPS = {k: prep(v) for k, v in arms.items()}; ND = nd; old = SEED; SEED = f"{old}{seedtag}"; res = {}
    jobs = [(a, rw, i) for a in arms for rw in rows for i in range(nfiles)]
    with Pool(4) as pl:
        for a, rw, p in pl.imap_unordered(ctl_job, jobs, chunksize=16): res.setdefault((a, rw), []).append(p)
    SEED = old
    sh = lambda v: sum(x < .01 for x in v) / len(v)
    return {a: {rw: sh(res[(a, rw)]) for rw in rows} | ({"none_p>.2": sum(x > .2 for x in res[(a, "none")]) / nfiles} if "none" in rows else {}) for a in arms}


def build_arms(recs):
    arms, cnt = {}, {}
    for rule in RULES:
        for sn, secs in SETS.items():
            runs = to_runs(runs_of(recs, rule, secs)); k = f"{rule}-{sn}"; cnt[k] = counts_row(runs); arms[k] = runs
    return arms, cnt


def arm_md(cnt):
    md = ["| Arm | Runs of 4+ | Labels | Unreadable | Pages | Longest run |", "|---|---:|---:|---:|---:|---:|"]
    md += [f"| {k} | {c['runs']} | {c['labels']} | {c['unreadable']} | {c['pages']} | {c['longest']} |" for k, c in cnt.items()]
    return md


if __name__ == "__main__":
    dl, od = Path(sys.argv[4]), Path(sys.argv[5]); od.mkdir(parents=True, exist_ok=True); stage = sys.argv[6]
    vx.setup(sys.argv[1], dl); zl = dl / "ivtff/ZL3b-n.txt"
    recs, info, rings = records(zl); arms, cnt = build_arms(recs); cand = [k for k, c in cnt.items() if c["labels"] >= MINLAB]
    sel = {k: arms[k] for k in cand}
    if stage == "counts":
        nl = sum(r is not None and r["ty"][0] == "L" for r in recs); nr = sum(r is not None and r["ring"] for r in recs)
        md = ["# T560 counts (no length computed)\n", f"Label loci (type starts with L): {nl}; in rings (T517/T527 rings): {nr}; non-ring label loci: {nl - nr}.",
              f"Rings: {len(rings)} (section, type): {sorted({(info[pg]['section'], ty) for pg, ty, _ in rings})}.\n", "Rules (arm = rule-sections; sections are $I values):\n"]
        md += [f"- {k}: {v}" for k, v in RULES.items()] + ["", "Section sets: ALL = every section; noP = all but pharmaceutical; or one section.", ""] + arm_md(cnt)
        c = cnt["R1-P"]; t1 = arms["R1-P"]
        md += ["", f"Code check against T542's arm (R1, section P): {c['runs']} runs, {c['labels']} labels; T542 reported 22 runs, 161 labels: {'pass' if (c['runs'], c['labels']) == (22, 161) else 'FAIL'}."]
        rho, _ = t542.stat(t1, "loc"); r0, _p = fast_p(prep(t1), [r["W"] for r in usable(t1)], np.random.default_rng(1), 200)
        md += [f"Code check, fast scorer vs t542.stat on that arm (real labels; value not interpreted): agree to 1e-9: {'pass' if abs(r0 - rho) < 1e-9 else 'FAIL'}."]
        s = t542.perm_null(t1, "loc", random.Random(1), 4000); sd1 = math.sqrt(sum(x * x for x in s) / len(s))
        W = [r["W"] for r in usable(t1)]; P = prep(t1); rn = np.random.default_rng(2); a = []
        for _ in range(1):
            terms = []
            for (ix, b, sb), w in zip(P, W):
                lr = t527.midrank([t527.glen(w[i]) for i in ix]); ma = sum(lr) / len(lr); aa = np.array([x - ma for x in lr]); sa = math.sqrt((aa * aa).sum())
                if sa > 0 and sb > 0: terms.append((aa, b, len(ix) / (sa * sb)))
            den = sum(len(ix) for ix, _, _ in P); nl_ = np.zeros(4000)
            for aa, b, k in terms: nl_ += k * (aa[np.argsort(rn.random((4000, len(aa))), axis=1)] @ b)
            sd2 = float(np.sqrt((nl_ / den) ** 2 @ np.ones(4000) / 4000))
        md += [f"Code check, null sd (pure python {sd1:.4f} vs numpy {sd2:.4f}, 4000 draws): {'pass' if abs(sd1 - sd2) / sd1 < .05 else 'FAIL'}.", "",
               f"Arms with >= {MINLAB} labels (power-tested): {len(cand)} of {len(cnt)}: {', '.join(cand)}"]
        (od / "counts.md").write_text("\n".join(md) + "\n"); print("\n".join(md)); sys.exit(0)
    if stage == "screen":
        res = power(sel, ["none", "0.5"], int(os.environ.get("T560_NS", 150)), 1000)
        json.dump(res, open(od / "screen.json", "w"), indent=1)
        md = ["# T560 power screen (150 files, 1000 draws; +0.5 glyph total over the run, by locus order)\n", "| Arm | Labels | Power +0.5 | False alarm | p>.2 share |", "|---|---:|---:|---:|---:|"]
        md += [f"| {k} | {cnt[k]['labels']} | {res[k]['0.5']:.3f} | {res[k]['none']:.3f} | {res[k]['none_p>.2']:.3f} |" for k in sorted(res, key=lambda k: -res[k]["0.5"])]
        (od / "screen.md").write_text("\n".join(md) + "\n"); print("\n".join(md)); sys.exit(0)
    if stage == "full":
        scr = json.load(open(od / "screen.json")); top = sorted(scr, key=lambda k: -scr[k]["0.5"])[:6]
        res = power({k: arms[k] for k in top}, ["none", "0.5", "1", "step"], 400, 2000, "full")
        json.dump(res, open(od / "full.json", "w"), indent=1)
        md = ["# T560 full power (top 6 of the screen by +0.5 power; 400 files, 2000 draws)\n", "| Arm | Labels | Power +0.5 total | +1 total | +0.5 per step (descriptive) | False alarm | p>.2 share |", "|---|---:|---:|---:|---:|---:|---:|"]
        md += [f"| {k} | {cnt[k]['labels']} | {res[k]['0.5']:.3f} | {res[k]['1']:.3f} | {res[k]['step']:.3f} | {res[k]['none']:.3f} | {res[k]['none_p>.2']:.3f} |" for k in sorted(res, key=lambda k: -res[k]["0.5"])]
        (od / "full.md").write_text("\n".join(md) + "\n"); print("\n".join(md)); sys.exit(0)
    if stage == "confirm":
        full = json.load(open(od / "full.json")); ok = [k for k in full if full[k]["none"] <= .02]
        best = max(ok, key=lambda k: (full[k]["0.5"], cnt[k]["labels"])) if ok else None
        md = ["# T560 confirmation\n", f"Arm chosen by full-run +0.5 power alone (false alarm <= .02; ties to more labels): {best}."]; out = dict(best=best, passed=False)
        if best:
            c = power({best: arms[best]}, ["none", "0.5", "1", "step"], 400, 2000, "confirm")[best]; out.update(conf=c, passed=c["0.5"] >= .9 and c["none"] <= .02)
            md += ["", "Fresh seeds, 400 files, 2000 draws:", "", "| Row | Share p < .01 | Required |", "|---|---:|---|", f"| planted +0.5 total | {c['0.5']:.3f} | >= .90 |", f"| planted +1 total | {c['1']:.3f} | descriptive |",
                   f"| planted +0.5 per step | {c['step']:.3f} | descriptive |", f"| unplanted | {c['none']:.3f} | <= .02 |", f"| unplanted p > .2 | {c['none_p>.2']:.3f} | descriptive |", "", f"Control pass: {'yes' if out['passed'] else 'NO'}."]
        json.dump(out, open(od / "confirm.json", "w")); (od / "confirm.md").write_text("\n".join(md) + "\n"); print("\n".join(md)); sys.exit(0)
    if stage == "score":
        cf = json.load(open(od / "confirm.json"))
        if not cf["passed"]: print("controls not passed: untestable; not scoring"); sys.exit(0)
        best = cf["best"]; runs = arms[best]; s = t542.test(runs, "loc", random.Random(560), t542.NMC); sd = math.sqrt(sum(x * x for x in s["null"]) / len(s["null"]))
        v = "favored" if s["rho"] > 0 and s["p"] < .01 else "refuted" if s["p"] > .2 else "undecided"
        md = ["# T560 manuscript score\n", f"Arm {best}: {len(runs)} runs, {sum(r['n'] for r in runs)} labels.\n", "| Statistic | Null sd | p (two-sided) | Bar |", "|---:|---:|---:|---|",
              f"| {s['rho']:+.4f} | {sd:.4f} | {s['p']:.5f} | favored: rho>0, p<.01; refuted: p>.2 |", "", f"Verdict: {v}.", "", "### Per run\n"]
        t542.run_table(runs, "loc", s["det"], md); (od / "results.md").write_text("\n".join(md) + "\n"); print("\n".join(md[:8]))
