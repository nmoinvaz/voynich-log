"""T482: do diagram labels group in 1-2-3-4 (tetractys)? Plan: results/t482/plan.md, fixed before scoring.
Tests: A decad groups (size 10), B diagrams whose group sizes hold 1,2,3,4, C 4-label windows with word counts 1,2,3,4 / 4,3,2,1.
Controls (planted and unplanted synthetic ZL-format files, power at half effect) run first; the manuscript is scored only if they pass.
Usage: t482_tetractys.py REPO BIBLES WORK DL OUT.md   (REPO BIBLES WORK unused; the rest of the output goes beside OUT.md)"""
import itertools, random, re, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t459_hands import page_info  # noqa: E402

LOC = re.compile(r"<(f\w+?)\.(\d+),([@+=*&~]?)([A-Z]\w*)>\s*(.*)")
ALPHA, NNULL, NSIM, SEED = .05 / 3, 10000, 200, 482
STAIR = {(1, 2, 3, 4), (4, 3, 2, 1)}


def wcount(s):
    s = re.sub(r"<!.*?>", "", s); s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", s); s = re.sub(r"@\d+;", "", s)
    s = s.replace("<->", ".").replace("{", "").replace("}", ""); s = re.sub(r"<[^>]*>", "", s)
    return sum(bool(re.search(r"[a-z?]", w)) for w in re.split(r"[.,]", s))


def parse(path, pages):
    """{page: [group = [word counts of its label loci]]} for pages in `pages`."""
    out, prev_l, page = {}, False, None
    for raw in open(path, encoding="utf-8", errors="replace"):
        h = re.match(r"<(f\w+)>\s+<!", raw)
        if h: page, prev_l = h[1], False; continue
        m = LOC.match(raw)
        if not m or m[1] not in pages: continue
        if m[4][0] != "L": prev_l = False; continue
        g = out.setdefault(m[1], [])
        if m[3] == "@" or not prev_l or not g: g.append([])
        g[-1].append(wcount(m[5])); prev_l = True
    return out


def stats(D):
    """D: list of diagrams, each a list of groups (lists of word counts)."""
    sizes = [[len(g) for g in d] for d in D]
    a = sum(s == 10 for z in sizes for s in z)
    b = sum({1, 2, 3, 4} <= set(z) for z in sizes)
    c = sum(tuple(g[i:i + 4]) in STAIR for d in D for g in d for i in range(len(g) - 3))
    return a, b, c


def composition(n, k, rnd):
    if k == 1: return [n]
    cuts = sorted(rnd.sample(range(1, n), k - 1)) if n >= k else None
    if cuts is None: return None
    return [b - a for a, b in zip([0] + cuts, cuts + [n])]


def null_ab(D, ndraw, rnd):
    tot = [(sum(len(g) for g in d), len(d)) for d in D]; out = []
    for _ in range(ndraw):
        a = b = 0
        for n, k in tot:
            z = composition(n, k, rnd)
            if z is None: continue
            a += z.count(10); b += {1, 2, 3, 4} <= set(z)
        out.append((a, b))
    return out


def null_c(D, ndraw, rnd):
    gs = [g for d in D for g in d if len(g) >= 4]; out = []
    for _ in range(ndraw):
        w = 0
        for g in gs:
            x = g[:]; rnd.shuffle(x); w += sum(tuple(x[i:i + 4]) in STAIR for i in range(len(x) - 3))
        out.append(w)
    return out


def score(D, ndraw, rnd):
    obs = stats(D); nab = null_ab(D, ndraw, rnd); nc = null_c(D, ndraw, rnd)
    p = lambda o, null: (1 + sum(x >= o for x in null)) / (1 + len(null))
    return obs, (p(obs[0], [x[0] for x in nab]), p(obs[1], [x[1] for x in nab]), p(obs[2], nc)), \
        [sum(null) / len(null) for null in ([x[0] for x in nab], [x[1] for x in nab], nc)]


def synth(rnd, plant, nd=30):
    """Synthetic diagrams; sizes geometric, so a diagram's split given (N, k) is uniform over compositions."""
    D = []
    for _ in range(nd):
        k = rnd.randint(2, 5); sizes = []
        for _ in range(k):
            s = 1
            while rnd.random() > .125: s += 1
            sizes.append(s)
        if plant and rnd.random() < .4: sizes[0] = 10
        if plant and rnd.random() < .4 and k >= 4: sizes[:4] = [1, 2, 3, 4]
        D.append([[rnd.choices((1, 2, 3, 4), (.6, .3, .08, .02))[0] for _ in range(s)] for s in sizes])
    if plant:
        for d in D:
            for g in d:
                if len(g) >= 4 and rnd.random() < .4:
                    i = rnd.randrange(len(g) - 3); g[i:i + 4] = rnd.choice(sorted(STAIR))
    return D


def write_zl(D, path):
    """ZL-format text: one page per diagram, groups as @ runs, a text locus between groups."""
    ln = []
    for i, d in enumerate(D):
        ln.append(f"<f{i + 1}r>     <! $Q=A $I=Z $H=4>"); n = 0
        for j, g in enumerate(d):
            for t, w in enumerate(g):
                n += 1; ln.append(f"<f{i + 1}r.{n},{'@' if t == 0 else '&'}Lz>   <!10:30>" + ".".join(["ota"] * w))
            n += 1; ln.append(f"<f{i + 1}r.{n},@Cc>   <!09:00>ota.dar")
    Path(path).write_text("\n".join(ln) + "\n")


def plant_real(D, test, rnd):
    """Plant `test` (0 A, 1 B, 2 C) in half of the eligible units of the real structure."""
    pool = [w for d in D for g in d for w in g]; D = [[g[:] for g in d] for d in D]
    fresh = lambda s: [rnd.choice(pool) for _ in range(s)]
    if test == 0:
        el = [d for d in D if sum(map(len, d)) - 10 >= len(d) - 1 and (len(d) > 1 or sum(map(len, d)) == 10)]
        for d in rnd.sample(el, len(el) // 2):
            z = composition(sum(map(len, d)) - 10, len(d) - 1, rnd) if len(d) > 1 else []
            d[:] = [fresh(s) for s in [10] + z]
    elif test == 1:
        el = [d for d in D if len(d) >= 4 and sum(map(len, d)) >= 10 + (len(d) - 4)]
        for d in rnd.sample(el, len(el) // 2):
            d[:] = [fresh(s) for s in [1, 2, 3, 4] + composition(sum(map(len, d)) - 10, len(d) - 4, rnd)] if len(d) > 4 else \
                [fresh(s) for s in [1, 2, 3, 4]]
    else:
        el = [g for d in D for g in d if len(g) >= 4]
        for g in rnd.sample(el, len(el) // 2):
            i = rnd.randrange(len(g) - 3); g[i:i + 4] = rnd.choice(sorted(STAIR))
    return D, len(el)


def controls(real, rnd, tmp, md):
    ok = True; hit = {True: [0, 0, 0], False: [0, 0, 0]}
    for plant in (True, False):
        for r in range(NSIM):
            f = Path(tmp) / "syn.txt"; write_zl(synth(rnd, plant), f)
            D = [v for _, v in sorted(parse(f, {f"f{i + 1}r" for i in range(30)}).items())]
            _, p, _ = score(D, 500, rnd)
            for t in range(3): hit[plant][t] += p[t] < ALPHA
    md += ["## Controls (synthetic ZL-format files, parsed back through the same parser)\n",
           f"{NSIM} files each; 500 null draws per file. Pass: planted found >= 90%; unplanted false positive <= 5%.\n",
           "| Test | Planted found | Unplanted false positive | Pass |", "|---|---:|---:|---|"]
    for t, nm in enumerate(("A decad groups", "B 1-2-3-4 diagrams", "C staircase windows")):
        f, fp = hit[True][t] / NSIM, hit[False][t] / NSIM; good = f >= .9 and fp <= .05; ok &= good
        md.append(f"| {nm} | {f:.2f} | {fp:.3f} | {'yes' if good else 'NO'} |")
    md += ["", "## Power at half effect (plant in half the eligible units of the real structure)\n",
           "| Test | Eligible units | Fraction with p < alpha | Power >= .8 |", "|---|---:|---:|---|"]
    power = []
    for t, nm in enumerate(("A decad groups", "B 1-2-3-4 diagrams", "C staircase windows")):
        c = 0; el = 0
        for _ in range(NSIM):
            D, el = plant_real(real, t, rnd); c += score(D, 500, rnd)[1][t] < ALPHA
        power.append(c / NSIM)
        md.append(f"| {nm} | {el} | {c / NSIM:.2f} | {'yes' if c / NSIM >= .8 else 'no'} |")
    return ok, power


if __name__ == "__main__":
    dl, outp = Path(sys.argv[4]), Path(sys.argv[5]); rnd = random.Random(SEED)
    outp.parent.mkdir(parents=True, exist_ok=True)
    zl, it = dl / "ivtff/ZL3b-n.txt", dl / "ivtff/IT2a-n.txt"
    info = page_info(zl); pages = {p for p, v in info.items() if v["section"] in ("Z", "C")}
    real = {n: [v for _, v in sorted(parse(f, pages).items())] for n, f in (("ZL3b", zl), ("IT2a", it))}
    md = ["# T482 results\n", f"Diagram pages in ZL3b header: {len(pages)}; with label loci: ZL3b {len(real['ZL3b'])}, IT2a {len(real['IT2a'])}.\n"]
    with tempfile.TemporaryDirectory() as tmp:
        ok, power = controls(real["ZL3b"], rnd, tmp, md)
    (outp.parent / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not ok:
        outp.write_text("\n".join(md + ["", "Verdict: control-failed. Manuscript not scored.", ""])); print("control-failed"); sys.exit(0)
    md += ["", "## Manuscript scores (10,000 null draws)\n", "| Transcription | Test | Observed | Null mean | p | Pass |", "|---|---|---:|---:|---:|---|"]
    res = {}
    for n, D in real.items():
        obs, p, mean = score(D, NNULL, rnd); res[n] = p
        for t, nm in enumerate(("A decad groups", "B 1-2-3-4 diagrams", "C staircase windows")):
            lim = ALPHA if n == "ZL3b" else .05
            md.append(f"| {n} | {nm} | {obs[t]} | {mean[t]:.3f} | {p[t]:.4f} | {'yes' if p[t] < lim else 'no'} |")
    sz = sorted(len(g) for d in real["ZL3b"] for g in d)
    md += ["", "Group sizes, ZL3b (descriptive): " + ", ".join(f"{s}x{sz.count(s)}" for s in sorted(set(sz))),
           "Triangular-number sizes (3, 6, 10, 15, 21), ZL3b groups: " + str(sum(s in (3, 6, 10, 15, 21) for s in sz)) + f" of {len(sz)}", ""]
    fav = any(res["ZL3b"][t] < ALPHA and res["IT2a"][t] < .05 for t in range(3))
    zl_pass = [res["ZL3b"][t] < ALPHA for t in range(3)]; it_pass = [res["IT2a"][t] < .05 for t in range(3)]
    if fav: v = "favored"
    elif zl_pass != it_pass and (any(zl_pass) or any(it_pass)): v = "undecided (ZL3b and IT2a disagree)"
    elif all(x >= .8 for x in power): v = "refuted"
    else: v = "undecided (power under .8 for some test)"
    md += [f"Verdict (grouping half): {v}. Letter-value half: untestable (no key).", ""]
    outp.write_text("\n".join(md)); print("\n".join(md[-14:]))
