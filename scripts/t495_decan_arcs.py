"""T495: do ten-label zodiac rings start at 0/120/240 degrees from the sign's first label? Plan: results/t495/plan.md.
Usage: t495_decan_arcs.py REPO BIBLES WORK DL OUT_DIR   (REPO BIBLES WORK unused)"""
import itertools, random, re, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t459_hands import page_info  # noqa: E402

LOC = re.compile(r"<(f\w+?)\.(\d+),([@+=*&~]?)([A-Z]\w*)>\s*(.*)")
CLK = re.compile(r"<!(\d\d):(\d\d)>")
HDR = re.compile(r"<(f\w+)>\s+<!")
TOL, SENS, NSIM, SEED, ALPHA = 12.0, (7.5, 36.0), 200, 495, .05
MERGE = {(19, 10): (20, 10), (5, 16, 10): (4, 16, 10)}


def ang(h, m): return (int(h) % 12) * 30 + int(m) * .5


def cdist(a, b): d = abs(a - b) % 360; return min(d, 360 - d)


def hit(d, tol): return min(cdist(d, b) for b in (0, 120, 240)) <= tol


def parse(path, pages, clocks=None):
    """{page: [group = [(locus id, angle or None)]]}. clocks: {locus id: angle} overrides (for IT2a)."""
    out, prev_l = {}, False
    for raw in open(path, encoding="utf-8", errors="replace"):
        if HDR.match(raw): prev_l = False; continue
        m = LOC.match(raw)
        if not m or m[1] not in pages: continue
        if m[4][0] != "L": prev_l = False; continue
        lid = f"{m[1]}.{m[2]}"; c = CLK.match(m[5])
        a = ang(*c.groups()) if c else None
        if clocks is not None: a = clocks.get(lid)
        g = out.setdefault(m[1], [])
        if m[3] == "@" or not prev_l or not g: g.append([])
        g[-1].append((lid, a)); prev_l = True
    return out


def rings(P):
    """Tested rings: [(page, size signature, [angles], reference angle)]; second list: untestable ten-groups."""
    T, U = [], []
    for pg, gs in sorted(P.items()):
        sig = tuple(len(g) for g in gs); ref = gs[0][0][1]
        for i, g in enumerate(gs):
            if len(g) != 10: continue
            a = [x[1] for x in g]
            if i == 0 or ref is None or None in a: U.append((pg, sig, i)); continue
            T.append((pg, sig, a, ref))
    return T, U


def rot_hits(a, ref, tol): return [hit((a[j] - ref) % 360, tol) for j in range(len(a))]


def cluster_key(sig, merge):
    if not merge: return sig
    n = tuple(x for x in sig if x > 1)
    return MERGE.get(n, n)


def clusters(T, merge):
    c = {}
    for r in T: c.setdefault(cluster_key(r[1], merge), []).append(r)
    return c


def cluster_null(rs, tol):
    """P(more than half of the rings hit) under independent rotation of each ring, exact."""
    hs = [rot_hits(a, ref, tol) for _, _, a, ref in rs]; n = len(rs); tot = k = 0
    for js in itertools.product(*[range(len(h)) for h in hs]):
        tot += 1; k += sum(h[j] for h, j in zip(hs, js)) * 2 > n
    return k / tot


def pb_tail(ps, h):
    d = [1.0]
    for p in ps:
        n = [0.0] * (len(d) + 1)
        for i, v in enumerate(d): n[i] += v * (1 - p); n[i + 1] += v * p
        d = n
    return sum(d[h:])


def score(T, tol=TOL, merge=False):
    C = clusters(T, merge); ps, H, rows = [], 0, []
    for k, rs in sorted(C.items()):
        obs = [hit((a[0] - ref) % 360, tol) for _, _, a, ref in rs]
        ch = sum(obs) * 2 > len(rs); q = cluster_null(rs, tol); ps.append(q); H += ch
        rows.append((k, [r[0] for r in rs], obs, q, ch))
    ring_p = pb_tail([sum(rot_hits(a, ref, tol)) / len(a) for _, _, a, ref in T], sum(hit((a[0] - ref) % 360, tol) for _, _, a, ref in T))
    return dict(H=H, n=len(C), p=pb_tail(ps, H) if C else 1.0, ring_p=ring_p, ring_hits=sum(hit((a[0] - ref) % 360, tol) for _, _, a, ref in T),
                n_rings=len(T), rows=rows, ps=ps)


# ---- synthetic ZL-format files
def jit(a, rnd): return (round((a + rnd.uniform(-7.5, 7.5)) / 7.5) * 7.5) % 360


def clk(a):
    a = round(a / 7.5) * 7.5 % 360; h = int(a // 30) or 12; m = int(round((a % 30) * 2))
    return f"{h % 12 or 12:02d}:{m:02d}" if m < 60 else f"{h:02d}:00"


def synth(layout, rnd, mode):
    """layout: {page: group sizes}. mode: 'null', 'plant', 'half'. One offset per cluster, copied by its pages."""
    sigs = sorted({tuple(v) for v in layout.values()}); pick = {}
    for i, s in enumerate(sigs):
        planted = mode == "plant" or (mode == "half" and i % 2 == 0)
        pick[s] = rnd.choice((0, 120, 240)) if planted else rnd.uniform(0, 360)
    ln = []
    for pg, sizes in sorted(layout.items()):
        ln.append(f"<{pg}>      <! $Q=Z $I=Z $H=4>"); ref = rnd.uniform(0, 360); n = 0
        for gi, s in enumerate(sizes):
            if gi == 0: st = ref
            elif s == 10: st = ref + pick[tuple(sizes)]
            else: st = ref + rnd.uniform(0, 360)
            for t in range(s):
                n += 1; a = jit(st + t * 360 / s, rnd) if (gi or t) else ref
                ln.append(f"<{pg}.{n},{'@' if t == 0 else '&'}Lz>   <!{clk(a)}>ota")
            n += 1; ln.append(f"<{pg}.{n},@Cc>   <!09:00>ota.dar")
    return "\n".join(ln) + "\n"


def controls(layout, rnd, tmp, tol, md):
    res = {}
    for mode in ("null", "plant", "half"):
        c = [0, 0, 0]
        for _ in range(NSIM):
            f = Path(tmp) / "syn.txt"; f.write_text(synth(layout, rnd, mode))
            T, _ = rings(parse(f, set(layout)))
            s = score(T, tol); c[0] += s["p"] < ALPHA; c[1] += s["ring_p"] < ALPHA; c[2] += s["n"]
        res[mode] = (c[0] / NSIM, c[1] / NSIM, c[2] / NSIM)
    ok = res["plant"][0] >= .9 and res["null"][0] <= .05
    md += [f"### TOL = {tol} degrees\n", "| Files | Cluster test p<.05 | Per-ring test p<.05 | Mean clusters |", "|---|---:|---:|---:|"]
    for mode, nm in (("null", "unplanted (correlated copies)"), ("plant", "planted decan layout"), ("half", "half the clusters planted")):
        r = res[mode]; md.append(f"| {nm} | {r[0]:.3f} | {r[1]:.3f} | {r[2]:.1f} |")
    md.append(f"\nPass (planted >= .90, unplanted <= .05): {'yes' if ok else 'NO'}\n")
    return ok


def report(name, P, md):
    T, U = rings(P)
    md += [f"### {name}\n", "Clock coverage per page (labels with a clock / labels), group sizes:\n", "| Page | Groups | Clock |", "|---|---|---|"]
    for pg, gs in sorted(P.items()):
        md.append(f"| {pg} | {'+'.join(str(len(g)) for g in gs)} | {sum(x[1] is not None for g in gs for x in g)}/{sum(map(len, gs))} |")
    md += ["", "Ten-groups not tested (first group of its page, or no clock): " + (", ".join(f"{p} group {i + 1}" for p, _, i in U) or "none"), ""]
    return T


def table(name, T, md):
    md += [f"#### {name}\n", "| Variant | Tol | Clusters | Hit | p (cluster) | Rings | Hit | p (per ring, anti-conservative) |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    out = {}
    for tol, merge, lab in ((TOL, False, "primary"), (TOL, True, "merged clusters"), (SENS[0], False, "sens tol"), (SENS[1], False, "sens tol")):
        s = score(T, tol, merge); out[(tol, merge)] = s
        md.append(f"| {lab} | {tol} | {s['n']} | {s['H']} | {s['p']:.4f} | {s['n_rings']} | {s['ring_hits']} | {s['ring_p']:.4f} |")
    s = out[(TOL, False)]
    md += ["", "Primary, per cluster:\n", "| Cluster (group sizes) | Pages | Ring hit | Null P(cluster hit) | Cluster hit |", "|---|---|---|---:|---|"]
    for k, pgs, obs, q, ch in s["rows"]:
        md.append(f"| {'+'.join(map(str, k))} | {', '.join(pgs)} | {', '.join('y' if o else 'n' for o in obs)} | {q:.3f} | {'y' if ch else 'n'} |")
    md.append("")
    return s


def offsets(T, md, name):
    md += [f"Observed start offsets, {name} (degrees from the sign's first label):\n", "| Page | Group sizes | Offset |", "|---|---|---:|"]
    for pg, sig, a, ref in T: md.append(f"| {pg} | {'+'.join(map(str, sig))} | {(a[0] - ref) % 360:g} |")
    md.append("")


def explore(P, T, md):
    md += ["## Exploratory (chosen after seeing the offsets; not used for the verdict)\n"]
    md += ["Start clock of every group of 4 or more labels, ZL3b ('first' = first group of the page):\n", "| Page | Group | Size | Start clock | Start angle |", "|---|---:|---:|---|---:|"]
    st = []
    for pg, gs in sorted(P.items()):
        for i, g in enumerate(gs):
            if len(g) >= 4 and g[0][1] is not None:
                md.append(f"| {pg} | {i + 1} | {len(g)} | {clk(g[0][1])} | {g[0][1]:g} |"); st.append(g[0][1])
    ang_ = sorted(st); gaps = [(ang_[(i + 1) % len(ang_)] - ang_[i]) % 360 for i in range(len(ang_))]
    md += ["", f"{len(st)} group starts fall inside an arc of {360 - max(gaps):g} degrees (a uniform draw would span about {360 * (1 - 1 / len(st)):.0f}).", ""]
    for tol in (12.0, 7.5):
        n = sum(min(cdist((a[0] - ref) % 360, b) for b in (120, 240)) <= tol for _, _, a, ref in T)
        md.append(f"Rings starting within {tol:g} degrees of 120 or 240 (offset 0 excluded): {n} of {len(T)}.")
    s = score(T, TOL, True); md += [f"Merged clusters (singleton groups dropped, 19 ~ 20): {s['n']} clusters, {s['H']} hit, p {s['p']:.4f}.", ""]


if __name__ == "__main__":
    dl, od = Path(sys.argv[4]), Path(sys.argv[5]); od.mkdir(parents=True, exist_ok=True); rnd = random.Random(SEED)
    zl, it = dl / "ivtff/ZL3b-n.txt", dl / "ivtff/IT2a-n.txt"
    info = page_info(zl); pages = {p for p, v in info.items() if v["section"] == "Z"}
    PZ = parse(zl, pages)
    clocks = {lid: a for g in PZ.values() for gr in g for lid, a in gr}
    PI = parse(it, pages, clocks)
    layout = {pg: [len(g) for g in gs] for pg, gs in PZ.items()}
    md = ["# T495 results\n", f"Zodiac pages ($I=Z): {len(pages)}; with label loci: ZL3b {len(PZ)}, IT2a {len(PI)}.\n",
          "## Structure (counted before scoring)\n"]
    TZ = report("ZL3b", PZ, md); TI = report("IT2a (grouping), ZL3b clocks", PI, md)
    md += ["## Controls (synthetic ZL-format files read back through the same parser; 200 files per row)\n"]
    with tempfile.TemporaryDirectory() as tmp:
        ok = controls(layout, rnd, tmp, TOL, md)
        for s in SENS: controls(layout, rnd, tmp, s, md)
    (od / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not ok:
        (od / "results.md").write_text("\n".join(md + ["", "Verdict: control-failed. Manuscript not scored.", ""])); print("control-failed"); sys.exit(0)
    md += ["## Manuscript scores\n"]
    sz = table("ZL3b", TZ, md); si = table("IT2a grouping", TI, md)
    offsets(TZ, md, "ZL3b")
    explore(PZ, TZ, md)
    ncl = min(sz["n"], si["n"])
    if ncl < 3: v = "untestable"
    elif sz["p"] < ALPHA and si["p"] < ALPHA: v = "favored"
    elif sz["p"] > .2 and si["p"] > .2: v = "refuted"
    else: v = "undecided"
    md += [f"Verdict: {v} (ZL3b p {sz['p']:.4f}, IT2a p {si['p']:.4f}).", ""]
    (od / "results.md").write_text("\n".join(md)); print("\n".join(md[-60:]))
