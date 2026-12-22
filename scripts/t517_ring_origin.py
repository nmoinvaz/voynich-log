"""T517: do all wheel rings start at one pen position? Plan: results/t517/plan.md.
Usage: t517_ring_origin.py REPO BIBLES WORK DL OUT_DIR   (REPO BIBLES WORK unused)"""
import math, random, re, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t459_hands import page_info  # noqa: E402
from t495_decan_arcs import LOC, CLK, HDR, ang, cdist  # noqa: E402

SEED, NCTL, NMC, NMC_CTL, EXACT_MAX, ALPHA = 517, 400, 200000, 4000, 2_000_000, .05
JIT = 15.0


def parse(path, pages):
    """{page: [run]}; run = dict(type, ids, ang). L runs split at '@'; other types run on while the type repeats."""
    out, cur = {}, None
    for raw in open(path, encoding="utf-8", errors="replace"):
        if HDR.match(raw): cur = None; continue
        m = LOC.match(raw)
        if not m or m[1] not in pages: continue
        pg, mk, ty = m[1], m[3], m[4]; c = CLK.match(m[5]); a = ang(*c.groups()) if c else None
        new = cur is None or cur["pg"] != pg or cur["type"] != ty or (ty[0] == "L" and mk == "@")
        if new:
            cur = dict(pg=pg, type=ty, ids=[], ang=[]); out.setdefault(pg, []).append(cur)
        cur["ids"].append(f"{pg}.{m[2]}"); cur["ang"].append(a)
    return out


def testable(r): return len(r["ang"]) >= 4 and None not in r["ang"] and r["type"][0] in "LR"


def sig(runs): return tuple(len(r["ang"]) for r in runs if r["type"][0] == "L")


def build(P, zodiac):
    """clusters: {key: {gi: [ring...]}} where ring = (page, angles); cluster key = layout signature (zodiac) or page."""
    C = {}
    for pg, runs in sorted(P.items()):
        key = ("Z",) + sig(runs) if pg in zodiac else (pg,)
        for gi, r in enumerate(runs):
            if testable(r): C.setdefault(key, {}).setdefault((gi, r["type"], len(r["ang"])), []).append((pg, r["ang"]))
    return C


def uvec(a): t = math.radians(a); return (math.sin(t), math.cos(t))


def contrib(C):
    """Per (cluster, group) list of vector contributions, one per start index; R = |sum of the chosen ones|."""
    nc, ks = len(C), []
    for key, gs in sorted(C.items()):
        nr = sum(len(v) for v in gs.values())
        for g, rs in sorted(gs.items(), key=lambda kv: str(kv[0])):
            M = [[0.0, 0.0] for _ in range(g[2])]
            for _, a in rs:
                for j, x in enumerate(a): u = uvec(x); M[j][0] += u[0] / (nr * nc); M[j][1] += u[1] / (nr * nc)
            ks.append(((key, g), [tuple(m) for m in M]))
    return ks


def observed(C):
    nc, vx, vy = len(C), 0.0, 0.0
    for gs in C.values():
        rs = [r for g in gs.values() for r in g]; us = [uvec(r[1][0]) for r in rs]
        vx += sum(u[0] for u in us) / len(us) / nc; vy += sum(u[1] for u in us) / len(us) / nc
    return (vx, vy)


def null_stats(ks, mu, rnd, nmc):
    tot = math.prod(len(M) for _, M in ks)
    if tot <= EXACT_MAX:
        S = [(0.0, 0.0)]
        for _, M in ks: S = [(x + m[0], y + m[1]) for x, y in S for m in M]
        exact = True
    else:
        S = []
        for _ in range(nmc):
            x = y = 0.0
            for _, M in ks: m = M[rnd.randrange(len(M))]; x += m[0]; y += m[1]
            S.append((x, y))
        exact = False
    R = [math.hypot(x, y) for x, y in S]; V = [x * mu[0] + y * mu[1] for x, y in S] if mu else None
    return R, V, exact


def pval(obs, null, exact):
    k = sum(x >= obs - 1e-9 for x in null)
    return k / len(null) if exact else (1 + k) / (len(null) + 1)


def score(P, zodiac, rnd, mu=None, nmc=NMC):
    C = build(P, zodiac); ks = contrib(C); o = observed(C)
    R, V, ex = null_stats(ks, mu, rnd, nmc); Ro = math.hypot(*o)
    out = dict(C=C, n=len(C), rings=sum(len(r) for g in C.values() for r in g.values()), R=Ro, p=pval(Ro, R, ex), exact=ex,
               mean=math.degrees(math.atan2(o[0], o[1])) % 360, nullR=sum(R) / len(R), combos=len(R) if ex else None)
    if mu is not None: Vo = o[0] * mu[0] + o[1] * mu[1]; out.update(V=Vo, pV=pval(Vo, V, ex), nullV=sum(V) / len(V))
    return out


# ---- synthetic ZL-format files
def clk(a): tm = int(round(a * 2)) % 720; return f"{tm // 60:02d}:{tm % 60:02d}"


def write(P, starts, path):
    ln = []
    for pg, runs in sorted(P.items()):
        ln.append(f"<{pg}>      <! $I=Z>"); n = 0
        for gi, r in enumerate(runs):
            a = r["ang"]
            if (pg, gi) in starts: s = starts[(pg, gi)]; a = a[s:] + a[:s]
            for t, x in enumerate(a):
                n += 1; mk = "&" if (r["type"][0] == "L" and t) else "@"
                ln.append(f"<{pg}.{n},{mk}{r['type']}>   " + (f"<!{clk(x)}>" if x is not None else "") + "ota")
    Path(path).write_text("\n".join(ln) + "\n")


def draw_starts(P, zodiac, mode, rnd):
    """{(page, run index): start index}. Modes: plant (shared origin), null (copied layouts share a draw), indep."""
    origin = rnd.uniform(0, 360); starts, shared = {}, {}
    for pg, runs in P.items():
        key = ("Z",) + sig(runs) if pg in zodiac else (pg,)
        for gi, r in enumerate(runs):
            if not testable(r): continue
            a, n = r["ang"], len(r["ang"])
            if mode == "plant":
                o = origin + rnd.uniform(-JIT, JIT); s = min(range(n), key=lambda j: cdist(a[j], o))
            elif mode == "null": s = shared.setdefault((key, gi), rnd.randrange(n))
            else: s = rnd.randrange(n)
            starts[(pg, gi)] = s
    return starts


def controls(P, zodiac, rnd, tmp, name, md, nmc):
    """Rows: planted, unplanted with copied layouts, unplanted independent. Power = share with p < .05."""
    res, rows = {}, (("plant", "planted shared origin"), ("null", "unplanted (copied layouts share a draw)"), ("indep", "unplanted (independent)"))
    for mode, _ in rows:
        hit = hitV = 0
        for _ in range(NCTL):
            f = Path(tmp) / "syn.txt"; write(P, draw_starts(P, zodiac, mode, rnd), f)
            Q = parse(f, set(P)); s = score(Q, zodiac, rnd, None, nmc); hit += s["p"] < ALPHA
        res[mode] = hit / NCTL
    ok = res["plant"] >= .9 and res["null"] <= .05 and res["indep"] <= .05
    md += [f"### {name}\n", f"{NCTL} files per row; planted origin jitter +-{JIT:g} degrees; start = label nearest the jittered origin.\n",
           "| Files | Share with p < .05 |", "|---|---:|"]
    md += [f"| {nm} | {res[m]:.3f} |" for m, nm in rows]
    md.append(f"\nPass (planted >= .90, unplanted <= .05): {'yes' if ok else 'NO'}\n")
    return ok, res


def fmt(a): return clk(a)


def ring_table(C, md, mu=None):
    md += ["| Cluster | Group (index, type, size) | Page | Start clock | Start angle |", "|---|---|---|---|---:|"]
    for key, gs in sorted(C.items()):
        for g, rs in sorted(gs.items(), key=lambda kv: str(kv[0])):
            for pg, a in rs: md.append(f"| {'+'.join(map(str, key[1:])) if key[0] == 'Z' else key[0]} | {g[0]+1}, {g[1]}, {g[2]} | {pg} | {fmt(a[0])} | {a[0]:g} |")
    md.append("")


def arc(C):
    st = sorted(r[1][0] for gs in C.values() for g in gs.values() for r in g); gaps = [(st[(i + 1) % len(st)] - st[i]) % 360 for i in range(len(st))]
    return len(st), 360 - max(gaps)


def monotone(C, md):
    md += ["| Page | Type | Size | Steps clockwise (of n-1) | Total turn (degrees) |", "|---|---|---:|---:|---:|"]
    for key, gs in sorted(C.items()):
        for g, rs in sorted(gs.items(), key=lambda kv: str(kv[0])):
            for pg, a in rs:
                d = [(a[i + 1] - a[i]) % 360 for i in range(len(a) - 1)]
                md.append(f"| {pg} | {g[1]} | {g[2]} | {sum(0 < x < 180 for x in d)} | {sum(d):g} |")
    md.append("")


if __name__ == "__main__":
    dl, od = Path(sys.argv[4]), Path(sys.argv[5]); od.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(SEED)
    zl = dl / "ivtff/ZL3b-n.txt"; info = page_info(zl)
    zodiac = {p for p, v in info.items() if v["section"] == "Z"}
    P = parse(zl, set(info)); PZ = {p: P[p] for p in P if p in zodiac}; PH = {p: P[p] for p in P if p not in zodiac}
    CZ, CH = build(PZ, zodiac), build(PH, zodiac)
    md = ["# T517 results\n", "## Structure (counted before scoring)\n",
          f"Zodiac pages: {len(zodiac)}. Testable rings (4+ loci of one type, all with clocks): zodiac {sum(len(r) for g in CZ.values() for r in g.values())} rings in {len(CZ)} layout clusters; "
          f"outside the zodiac {sum(len(r) for g in CH.values() for r in g.values())} rings in {len(CH)} clusters.\n",
          "Held-out rings:\n"]
    ring_table(CH, md)
    unt = [(pg, r["type"], len(r["ang"]), sum(a is not None for a in r["ang"])) for pg, rs in sorted(PH.items()) for r in rs if len(r["ang"]) >= 4 and r["type"][0] in "LR" and not testable(r)]
    md += ["Non-zodiac runs of 4+ labels without a full set of clocks (untestable): " + (", ".join(f"{p} {t} x{n} ({c} clocks)" for p, t, n, c in unt) or "none"), ""]
    md += ["## Controls (synthetic ZL-format files read back through the same parser)\n"]
    with tempfile.TemporaryDirectory() as tmp:
        okH, resH = controls(PH, zodiac, rnd, tmp, "Held-out layout (real non-zodiac rings and angles)", md, NMC_CTL)
        okZ, resZ = controls(PZ, zodiac, rnd, tmp, "Zodiac layout (real zodiac rings and angles)", md, NMC_CTL)
    (od / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not okH:
        v = "untestable" if resH["null"] <= .05 and resH["indep"] <= .05 and resH["plant"] < .9 else "control-failed"
        (od / "results.md").write_text("\n".join(md + ["", f"Verdict: {v}. Held-out rings not scored.", ""])); print(v); sys.exit(0)
    md += ["## Manuscript scores\n", "### Discovery set (zodiac; arc seen after scoring in T495, so not used for the verdict)\n"]
    sz = score(PZ, zodiac, rnd); n, w = arc(CZ)
    mu = (math.sin(math.radians(sz["mean"])), math.cos(math.radians(sz["mean"])))
    ring_table(CZ, md)
    md += [f"{n} zodiac ring starts lie in an arc of {w:g} degrees. Cluster-level R {sz['R']:.3f} (null mean {sz['nullR']:.3f}), p {sz['p']:.5f} "
           f"({'exact' if sz['exact'] else str(NMC) + ' draws'}); circular mean start {clk(sz['mean'])} ({sz['mean']:.1f} degrees); {sz['n']} clusters, {sz['rings']} rings.\n"]
    md += ["### Held-out set (non-zodiac rings)\n"]
    sh = score(PH, zodiac, rnd, mu)
    md += ["| Quantity | Value |", "|---|---:|", f"| Clusters / rings | {sh['n']} / {sh['rings']} |", f"| R observed | {sh['R']:.4f} |", f"| R null mean | {sh['nullR']:.4f} |",
           f"| p (primary, circular concentration) | {sh['p']:.5f} |", f"| Null combinations ({'exact' if sh['exact'] else 'Monte Carlo'}) | {sh['combos']} |",
           f"| Circular mean start | {clk(sh['mean'])} ({sh['mean']:.1f} degrees) |", f"| V (mean cosine to zodiac origin {clk(sz['mean'])}) | {sh['V']:.4f} |",
           f"| V null mean | {sh['nullV']:.4f} |", f"| p (secondary, same origin as zodiac) | {sh['pV']:.5f} |", ""]
    if sh["n"] < 3: v = "untestable"
    elif sh["p"] < .01: v = "favored"
    elif sh["p"] > .2: v = "refuted"
    else: v = "undecided"
    md += ["## Exploratory (chosen after seeing the starts; not used for the verdict)\n", "Direction of clock order within each tested ring:\n"]
    monotone(CH, md); monotone(CZ, md)
    allP = {**PZ, **PH}; sa = score(allP, zodiac, rnd)
    md += [f"Pooled zodiac and held-out: {sa['n']} clusters, {sa['rings']} rings, R {sa['R']:.3f}, p {sa['p']:.5f}, mean start {clk(sa['mean'])}.", ""]
    md += [f"Verdict: {v} (held-out p {sh['p']:.5f}; controls held-out layout: planted {resH['plant']:.3f}, unplanted {resH['null']:.3f}/{resH['indep']:.3f}).", ""]
    (od / "results.md").write_text("\n".join(md)); print("\n".join(md[len(md) - 60:]))
