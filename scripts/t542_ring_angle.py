"""T542: do ring labels lengthen with clock angle, or only with locus order? Plan: results/t542/plan.md.
Usage: t542_ring_angle.py REPO BIBLES WORK DL OUT_DIR"""
import math, os, random, re, sys, tempfile
from pathlib import Path
from multiprocessing import Pool
from operator import mul
sys.path.insert(0, str(Path(__file__).parent))
from t459_hands import page_info  # noqa: E402
import t517_ring_origin as t517  # noqa: E402
import t527_ring_label_order as t527  # noqa: E402
from t495_decan_arcs import LOC, CLK, HDR, ang  # noqa: E402
import vx  # noqa: E402

SEED, NCTL, NMC, NMC_CTL = 542, int(os.environ.get("T542_NCTL", 400)), int(os.environ.get("T542_NMC", 200000)), 2000
T527_RHO = 0.1649
CLKP = re.compile(r"<!(\d\d):(\d\d)>")


ORIGIN = 301.5


def gap_positions(angles, tie="origin"):
    """Degrees clockwise from the middle of the largest gap. Gaps within 1 degree of the largest are tied; the tie goes
    to the gap whose middle is nearest the T517 ring origin (10:03), or to the first or last in sorted angle."""
    s = sorted(angles); k = len(s); gaps = [(s[(j + 1) % k] - s[j]) % 360 for j in range(k)]
    cand = [j for j in range(k) if gaps[j] >= max(gaps) - 1]
    mids = {j: (s[j] + gaps[j] / 2) % 360 for j in cand}
    if tie == "first": i = cand[0]
    elif tie == "last": i = cand[-1]
    else: i = min(cand, key=lambda j: (min(abs(mids[j] - ORIGIN), 360 - abs(mids[j] - ORIGIN)), j))
    return [(a - mids[i]) % 360 for a in angles]


def mk_run(pg, ty, ls):
    """Run dict from (id, raw text) loci. Positions: locus index, and angle from the gap when clocks exist."""
    W = [t527.clean(tx) for _, tx in ls]
    cl = [CLKP.match(tx) for _, tx in ls]
    r = dict(pg=pg, type=ty, ids=[i for i, _ in ls], raw=[tx for _, tx in ls], W=W, n=len(W), loc=list(range(len(W))))
    if all(cl):
        r["clk"] = [m[0] for m in cl]; a = [ang(m[1], m[2]) for m in cl]; r["ang"] = a; r["pos"] = gap_positions(a); r["pos_first"] = gap_positions(a, "first"); r["pos_last"] = gap_positions(a, "last")
    return r


def label_runs(path, info):
    """Consecutive loci of one L-type on H and P pages, one page at a time; the '@' marker does not split."""
    out, cur = [], None
    for raw in open(path, encoding="utf-8", errors="replace"):
        if HDR.match(raw): cur = None; continue
        m = LOC.match(raw)
        if not m or m[1] not in info: continue
        pg, ty = m[1], m[4]
        if info[pg]["section"] not in ("H", "P") or ty[0] != "L": cur = None; continue
        if cur is None or cur[0] != pg or cur[1] != ty: cur = (pg, ty, []); out.append(cur)
        cur[2].append((f"{pg}.{m[2]}", m[5].rstrip("\n")))
    return out


def read_file(path):
    """(rings, runs of 4+, counts) from one ZL-format file by the same code for real and synthetic files."""
    info = page_info(path); pages = set(info)
    rings = [mk_run(pg, ty, ls) for pg, ty, ls in t527.get_rings(path, pages)]
    allr = label_runs(path, info)
    runs = [mk_run(pg, ty, ls) for pg, ty, ls in allr if len(ls) >= 4]
    return rings, runs, allr, info


# ---- statistic
def centred(r, key):
    ix = [i for i, w in enumerate(r["W"]) if w is not None]
    if len(ix) < 3: return None
    pos = r[key]; lr = t527.midrank([t527.glen(r["W"][i]) for i in ix]); p = t527.midrank([pos[i] for i in ix])
    ma, mb = sum(lr) / len(lr), sum(p) / len(p); a, b = [x - ma for x in lr], [x - mb for x in p]
    sa, sb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return a, b, sa, sb, len(ix)


def stat(runs, key):
    num = den = 0.0; det = []
    for r in runs:
        c = centred(r, key)
        if c is None: det.append(0.0); continue
        a, b, sa, sb, n = c; rho = sum(map(mul, a, b)) / (sa * sb) if sa > 0 and sb > 0 else 0.0
        det.append(rho); num += rho * n; den += n
    return (num / den if den else 0.0), det


def perm_null(runs, key, rnd, nmc):
    cs = [c for c in (centred(r, key) for r in runs) if c is not None]; den = sum(c[4] for c in cs)
    cs = [(list(c[0]), c[1], c[4] / (c[2] * c[3]) if c[2] > 0 and c[3] > 0 else 0.0) for c in cs]; out = []
    for _ in range(nmc):
        t = 0.0
        for a, b, w in cs:
            if w: rnd.shuffle(a); t += w * sum(map(mul, a, b))
        out.append(t / den)
    return out


def test(runs, key, rnd, nmc):
    rho, det = stat(runs, key); null = perm_null(runs, key, rnd, nmc)
    return dict(rho=rho, det=det, p=t527.pval2(rho, null), null=null)


# ---- synthetic files
def plant(r, key, amount, rnd, W):
    """Lengthening with position: early labels lose floor(c)+Bernoulli(frac) glyphs, c = amount*(1-s), s = rank/(n-1)."""
    n = r["n"]; pos = r[key]; order = sorted(range(n), key=lambda i: (pos[i], i)); rank = {i: q for q, i in enumerate(order)}
    for i, w in enumerate(W):
        if w is None: continue
        c = amount * (1 - rank[i] / (n - 1)); cut = int(c) + (rnd.random() < c - int(c))
        while cut > 0 and sum(len(x) for x in w) > 1:
            if len(w[-1]) > 1: w[-1].pop()
            else: w.pop()
            cut -= 1


def synth_runs(runs, key, amount, rnd):
    """Real labels permuted within each run's readable slots, then optional planted lengthening by position key."""
    out = []
    for r in runs:
        ix = [i for i, w in enumerate(r["W"]) if w is not None]; ws = [r["W"][i] for i in ix]; rnd.shuffle(ws)
        W = list(r["W"])
        for i, w in zip(ix, ws): W[i] = [list(x) for x in w]
        if amount and key: plant(r, key, amount, rnd, W)
        txt = []
        for j in range(r["n"]):
            pre = r["clk"][j] if "clk" in r else ""
            txt.append((r["ids"][j], r["raw"][j] if W[j] is None else pre + ".".join("".join(x) for x in W[j])))
        out.append((r["pg"], r["type"], txt))
    return out


def write_syn(runs, secs, path):
    ln, last = [], None
    for pg, ty, labs in runs:
        if pg != last: ln.append(f"<{pg}>      <! $I={secs[pg]}>"); last = pg
        for j, (i, tx) in enumerate(labs):
            ln.append(f"<{i},{'@' if j == 0 or ty == 'Lf' else '&'}{ty}>   {tx}")
        ln.append(f"<{pg}.{9000 + len(ln)},@Pz>   zzz")
    Path(path).write_text("\n".join(ln) + "\n")


def one_file(job):
    i, arm, row = job; rnd = random.Random(f"{SEED}-{i}-{arm}-{row}"); d = f"{TMP}/p{os.getpid()}"; os.makedirs(d, exist_ok=True)
    base = RINGS if arm == "ring" else RUNS
    key, amount = None, 0
    if row in ("ang", "loc", "1", "0.5"):
        key = {"ang": "pos", "loc": "loc", "1": "loc", "0.5": "loc"}[row]; amount = .5 if row == "0.5" else 1
    S = synth_runs(base, key, amount, rnd); f = Path(d) / "syn.txt"; write_syn(S, SECS, f)
    rings, runs, _, _ = read_file(f)
    if arm == "ring":
        assert [r["n"] for r in rings] == [r["n"] for r in RINGS], "layout changed on readback"
        return arm, row, test(rings, "pos", rnd, NMC_CTL)["p"], test(rings, "loc", rnd, NMC_CTL)["p"]
    assert [r["n"] for r in runs] == [r["n"] for r in RUNS], "layout changed on readback"
    return arm, row, test(runs, "loc", rnd, NMC_CTL)["p"], None


def controls(real_rings, real_runs, secs, md):
    global RINGS, RUNS, TMP, SECS
    RINGS, RUNS, SECS = real_rings, real_runs, secs
    res = {}
    with tempfile.TemporaryDirectory() as TMP, Pool(4) as pl:
        jobs = [(i, "ring", r) for r in ("none", "ang", "loc") for i in range(NCTL)] + [(i, "non", r) for r in ("none", "1", "0.5") for i in range(NCTL)]
        for arm, row, pa, pl_ in pl.imap_unordered(one_file, jobs, chunksize=8): res.setdefault((arm, row), []).append((pa, pl_))
    sh = lambda v, a: sum(x < a for x in v) / len(v)
    g = lambda arm, row, k: [x[k] for x in res[(arm, row)]]
    R1, R2 = sh(g("ring", "ang", 0), .01), sh(g("ring", "none", 0), .01)
    R3a, R3b, R3c = sh(g("ring", "loc", 0), .01), sh(g("ring", "ang", 1), .01), sh(g("ring", "loc", 1), .01)
    N1, N1h, N2 = sh(g("non", "1", 0), .01), sh(g("non", "0.5", 0), .01), sh(g("non", "none", 0), .01)
    N2hi = sum(x > .2 for x in g("non", "none", 0)) / NCTL
    ok_r, ok_n = R1 >= .9 and R2 <= .02, N1 >= .9 and N2 <= .02
    md += ["## Controls (synthetic ZL-format files, real layout and clocks, real labels permuted within each run, read back through the same parser)\n",
           f"{NCTL} files per row; {NMC_CTL} permutation draws per file; p two-sided.\n", "| Row | Test scored | Share with p < .01 | Required |", "|---|---|---:|---|",
           f"| R1 planted lengthening by angle (+1 glyph over the ring) | angle | {R1:.3f} | >= .90 |",
           f"| R2 unplanted rings | angle | {R2:.3f} | <= .02 |",
           f"| R3 planted by locus order | angle | {R3a:.3f} | descriptive |",
           f"| R3 planted by angle | locus order | {R3b:.3f} | descriptive |",
           f"| R3 planted by locus order | locus order | {R3c:.3f} | descriptive |",
           f"| N1 planted lengthening (+1 glyph over the run) | locus order | {N1:.3f} | >= .90 |",
           f"| N1 planted (+0.5 glyph) | locus order | {N1h:.3f} | descriptive |",
           f"| N2 unplanted non-ring runs | locus order | {N2:.3f} | <= .02 |",
           f"| N2 unplanted non-ring runs, share with p > .2 | locus order | {N2hi:.3f} | descriptive |", "",
           f"Pass ring arm (R1, R2): {'yes' if ok_r else 'NO'}. Pass non-ring arm (N1, N2): {'yes' if ok_n else 'NO'}.", ""]
    return ok_r, ok_n, N1


def run_table(runs, key, det, md):
    md += ["| Page | Type | n | rho |", "|---|---|---:|---:|"]
    md += [f"| {r['pg']} | {r['type']} | {r['n']} | {d:+.2f} |" for r, d in zip(runs, det)]
    md.append("")


if __name__ == "__main__":
    dl, od = Path(sys.argv[4]), Path(sys.argv[5]); od.mkdir(parents=True, exist_ok=True)
    vx.setup(sys.argv[1], dl); rnd = random.Random(SEED)
    zl = dl / "ivtff/ZL3b-n.txt"; rings, runs, allr, info = read_file(zl)
    secs = {r["pg"]: info[r["pg"]]["section"] for r in rings + runs}
    nl = lambda L: sum(r["n"] for r in L); nu = lambda L: sum(w is None for r in L for w in r["W"])
    herb = [x for x in allr if info[x[0]]["section"] == "H"]; pharm = [x for x in allr if info[x[0]]["section"] == "P"]
    same = sum(sorted(range(r["n"]), key=lambda i: (r["pos"][i], i)) == r["loc"] for r in rings)
    ties = sum(sum(x >= max(g) - 1 for x in g) > 1 for g in ([(sorted(r["ang"])[(j + 1) % r["n"]] - sorted(r["ang"])[j]) % 360 for j in range(r["n"])] for r in rings))
    md = ["# T542 results\n", "## Structure (counted before scoring)\n",
          f"Rings: {len(rings)}; labels {nl(rings)}; unreadable {nu(rings)}. Rings whose angle order from the gap equals locus order: {same} of {len(rings)}. Rings with a tied largest gap (within 1 degree): {ties}.",
          f"Label runs (consecutive loci of one L type, one page): herbal {len(herb)} runs, longest {max(len(x[2]) for x in herb)}, of 4+: {sum(len(x[2]) >= 4 for x in herb)}; "
          f"pharmaceutical {len(pharm)} runs, of 4+: {sum(len(x[2]) >= 4 for x in pharm)}.",
          f"Non-ring runs of 4+: {len(runs)} (types {sorted({r['type'] for r in runs})}); labels {nl(runs)}; unreadable {nu(runs)}; pages {len({r['pg'] for r in runs})}.\n"]
    # descriptive link between the two positions (no length involved)
    ws = []
    for r in rings:
        a, b = t527.midrank(r["loc"]), t527.midrank(r["pos"]); ma, mb = sum(a) / len(a), sum(b) / len(b)
        sa, sb = math.sqrt(sum((x - ma) ** 2 for x in a)), math.sqrt(sum((x - mb) ** 2 for x in b))
        ws.append((sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb), r["n"]))
    md += [f"Weighted mean Spearman of angle position with locus position over rings: {sum(c * n for c, n in ws) / sum(n for _, n in ws):.3f} (min {min(c for c, _ in ws):.3f}).\n"]
    rho0, _ = stat(rings, "loc")
    md += [f"C0 code check: locus-order statistic on the real rings {rho0:+.4f}; T527 reported {T527_RHO:+.4f}: {'pass' if abs(rho0 - T527_RHO) < .0005 else 'FAIL'}.\n"]
    c0 = abs(rho0 - T527_RHO) < .0005
    ok_r, ok_n, N1 = controls(rings, runs, secs, md)
    (od / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not (c0 and ok_r and ok_n):
        v = "untestable" if c0 and ok_r and not ok_n and N1 < .9 else "control-failed"
        (od / "results.md").write_text("\n".join(md + [f"Verdict: {v}. Manuscript not scored.", ""])); print(v); sys.exit(0)
    sR = test(rings, "pos", rnd, NMC); sN = test(runs, "loc", rnd, NMC); sL = test(rings, "loc", rnd, NMC)
    sd = lambda s: math.sqrt(sum(x * x for x in s["null"]) / len(s["null"]))
    md += ["## Manuscript scores\n", "| Test | Statistic | Null sd | p (two-sided) | Bar |", "|---|---:|---:|---:|---|",
           f"| Ring: length vs angle from the gap | {sR['rho']:+.4f} | {sd(sR):.4f} | {sR['p']:.5f} | < .01 |",
           f"| Non-ring runs: length vs locus order | {sN['rho']:+.4f} | {sd(sN):.4f} | {sN['p']:.5f} | > .2 for favored, < .01 for refuted |", ""]
    md += ["### Per ring (angle)\n"]; run_table(rings, "pos", sR["det"], md)
    md += ["### Per non-ring run (locus order)\n"]; run_table(runs, "loc", sN["det"], md)
    if sR["rho"] > 0 and sR["p"] < .01 and sN["p"] > .2: v = "favored"
    elif sR["rho"] > 0 and sR["p"] < .01 and sN["rho"] > 0 and sN["p"] < .01: v = "refuted"
    else: v = "undecided"
    md += ["## Exploratory (chosen after seeing the scores; not used for the verdict)\n",
           f"- Ring length vs locus order (T527, same code): rho {sL['rho']:+.4f}, p {sL['p']:.5f}."]
    A = [r for r in rings if sorted(range(r["n"]), key=lambda i: (r["pos"][i], i)) == r["loc"]]; B = [r for r in rings if r not in A]
    for nm, sub in (("rings where angle order = locus order", A), ("rings where they differ", B)):
        if sub: t = test(sub, "pos", rnd, 100000); md.append(f"- Angle test, {nm} ({len(sub)} rings, {nl(sub)} labels): rho {t['rho']:+.4f}, p {t['p']:.4f}")
    for k_ in ("pos_first", "pos_last"):
        t = test(rings, k_, rnd, 100000); md.append(f"- Angle test, tie to {k_[4:]} in sorted angle instead of nearest the origin: rho {t['rho']:+.4f}, p {t['p']:.4f}")
    zs = {p for p, v_ in info.items() if v_["section"] == "Z"}
    for nm, sub in (("zodiac rings", [r for r in rings if r["pg"] in zs]), ("other rings", [r for r in rings if r["pg"] not in zs])):
        t = test(sub, "pos", rnd, 100000); md.append(f"- Angle test, {nm} ({len(sub)} rings): rho {t['rho']:+.4f}, p {t['p']:.4f}")
    for nm, sub in (("pages f88-f89", [r for r in runs if r["pg"].startswith(("f88", "f89"))]), ("pages f99-f102", [r for r in runs if r["pg"].startswith(("f99", "f10"))])):
        if sub: t = test(sub, "loc", rnd, 100000); md.append(f"- Non-ring, {nm} ({len(sub)} runs, {nl(sub)} labels): rho {t['rho']:+.4f}, p {t['p']:.4f}")
    hb = {}
    for pg, ty, ls in herb: hb.setdefault((pg, ty), []).extend(ls)
    HR = [mk_run(pg, ty, ls) for (pg, ty), ls in hb.items() if len(ls) >= 4]
    if HR: t = test(HR, "loc", rnd, 100000); md.append(f"- Herbal, relaxed (all labels of one L type on a page, interruptions ignored; {len(HR)} page-types, {nl(HR)} labels): rho {t['rho']:+.4f}, p {t['p']:.4f}")
    md += ["", f"Verdict: {v} (ring angle rho {sR['rho']:+.4f} p {sR['p']:.5f}; non-ring rho {sN['rho']:+.4f} p {sN['p']:.5f}; controls pass).", ""]
    (od / "results.md").write_text("\n".join(md)); print("\n".join(md[-20:]))
