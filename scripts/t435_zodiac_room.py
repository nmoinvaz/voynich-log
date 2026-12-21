"""T435 (exploratory, after T432): is the zodiac labels' rise along the ring room on the page, or order?
Scribe's process: (room) the figures are drawn first and each label is fitted into the space beside its figure, so a label is
longer where its neighbours stand farther apart; (order) the label depends on its place in the scribe's sequence round the ring,
as a count or a numbered list would. Every ring in ZL starts at 8:45-11:30, so ring order and clock angle are nearly the same;
the space to the neighbours is the measure that separates them.
Room = mean clock minutes to the previous and next label in the ring (ZL's <!HH:MM>, "clock position is that of nymph (approx)").
Measures, mean over rings of within-ring Spearman rho: length vs room; length vs order with room held fixed (both residualised on
room); length vs room with order held fixed. Null: label texts shuffled over their ring's positions, 5,000x; p one-sided.
IT2a: its readings of the same loci with ZL's clock positions. Also the hour profile of within-ring z and of room.
Caveat: if the transcriber set clock positions from the labels' extent rather than the figures', room is partly a measure of length.
Check against that: S71's two readers (research/2026-12-11-zodiaque-anneaux/lecteur_*.json) marked each figure's clock position
from images alone, with no transcription. Rings where both readers' figure counts equal the label count are paired in clock order
as S71 did; room = half the clockwise gap between a figure's neighbours (cyclic), averaged over the readers; null: lengths
shuffled within ring, 10,000x.
Which part grows: label word count and first-word length vs room (ZL), and length vs room in one-word labels only.
Usage: t435_zodiac_room.py REPO BIBLES WORK DL OUT.md"""
import collections, json, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t432_zodiac_count import G, rho  # noqa: E402

NNULL, MINR, SEED = 5000, 8, 435


def labels(path):
    """{(page, locus): (glyphs, clock minutes or None, ring start flag)} for Lz loci, in file order."""
    out = {}
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)Lz>\s*(.*)", raw)
        if not m: continue
        clock = re.search(r"<!(\d\d):(\d\d)>", m[4]); t = re.sub(r"<[^>]*>", "", m[4])
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t); t = re.sub(r"\{([^}]*)\}", r"\1", t)
        out[(m[1], int(m[2]))] = (G.findall(re.sub(r"[^a-z]", "", t)), (int(clock[1]) % 12) * 60 + int(clock[2]) if clock else None, m[3] == "@")
    return out


def rings(zl, other=None):
    """Rings of (glyphs, clock): ring structure and clocks from ZL, glyphs from `other` (same loci) when given."""
    R, cur = [], None
    for (pg, loc), (g, c, start) in zl.items():
        if start or cur is None or cur[0] != pg: cur = (pg, []); R.append(cur)
        gg = other[(pg, loc)][0] if other is not None and (pg, loc) in other else (None if other is not None else g)
        if gg and c is not None: cur[1].append((gg, c))
    return [ls for _, ls in R if len(ls) >= MINR]


def room(ls):
    c = [x for _, x in ls]; n = len(c); out = []
    for i in range(n):
        g = [x for x in ((c[i] - c[i - 1]) % 720 if i else None, (c[i + 1] - c[i]) % 720 if i < n - 1 else None) if x is not None]
        out.append(sum(g) / len(g))
    return out


def resid(y, x):
    mx, my = statistics.mean(x), statistics.mean(y); sxx = sum((a - mx) ** 2 for a in x) or 1
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx
    return [c - my - b * (a - mx) for a, c in zip(x, y)]


def measures(R):
    L = [[len(g) for g, _ in ls] for ls in R]; M = [room(ls) for ls in R]; O = [list(range(len(ls))) for ls in R]
    return (statistics.mean(rho(l, m) for l, m in zip(L, M)),
            statistics.mean(rho(resid(l, m), resid(o, m)) for l, m, o in zip(L, M, O)),
            statistics.mean(rho(resid(l, o), resid(m, o)) for l, m, o in zip(L, M, O)))


def shuffled(R, rnd):
    out = []
    for ls in R:
        gs = [g for g, _ in ls]; rnd.shuffle(gs); out.append([(g, c) for g, (_, c) in zip(gs, ls)])
    return out


def words(path):
    out = {}
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)Lz>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"<[^>]*>", "", m[4]); t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t); t = re.sub(r"\{([^}]*)\}", r"\1", t)
        out[(m[1], int(m[2]))] = [w for w in re.split(r"[.,]", t) if re.fullmatch(r"[a-z]+", w)]
    return out


def parts(zl, W, rnd):
    R, cur = [], None
    for (pg, loc), (g, c, start) in zl.items():
        if start or cur is None or cur[0] != pg: cur = (pg, []); R.append(cur)
        if g and c is not None and W.get((pg, loc)): cur[1].append(((pg, loc), g, c))
    R = [ls for _, ls in R if len(ls) >= MINR]
    meas = lambda R, f: statistics.mean(rho([f(k) for k, _, _ in ls], room([(g, c) for _, g, c in ls])) for ls in R)
    md = ["### Which part grows with room (ZL)\n", "| Measure vs room | Mean within-ring rho | p |", "|---|---:|---:|"]
    for name, f in (("words in the label", lambda k: len(W[k])), ("first word's glyphs", lambda k: len(G.findall(W[k][0])))):
        obs = meas(R, f); hits = 0
        for _ in range(NNULL):
            S = []
            for ls in R:
                ks = [k for k, _, _ in ls]; rnd.shuffle(ks); S.append([(k2, g, c) for k2, (_, g, c) in zip(ks, ls)])
            hits += meas(S, f) >= obs
        md.append(f"| {name} | {obs:+.3f} | {(1 + hits) / (1 + NNULL):.4f} |")
    one = [ls1 for ls1 in ([x for x in ls if len(W[x[0]]) == 1] for ls in R) if len(ls1) >= MINR]
    md.append(f"| glyphs, one-word labels only ({len(one)} rings) | {meas(one, lambda k: len(G.findall(W[k][0]))):+.3f} | |")
    later = collections.Counter(w for ls in R for k, _, _ in ls for w in W[k][1:])
    md.append(f"\nLabels with 2+ words: {sum(len(W[k]) > 1 for ls in R for k, _, _ in ls)} of {sum(map(len, R))}; commonest added words: "
              + ", ".join(f"`{w}` {n}" for w, n in later.most_common(8)) + "\n")
    one = [len(G.findall(W[k][0])) for ls in R for k, _, _ in ls if len(W[k]) == 1]; two = [W[k] for ls in R for k, _, _ in ls if len(W[k]) == 2]
    f2, s2 = [len(G.findall(a)) for a, _ in two], [len(G.findall(b)) for _, b in two]
    md += ["| Label kind | Labels | First word glyphs | Second word glyphs | All glyphs |", "|---|---:|---:|---:|---:|",
           f"| one word | {len(one)} | {statistics.mean(one):.2f} | | {statistics.mean(one):.2f} |",
           f"| two words | {len(two)} | {statistics.mean(f2):.2f} | {statistics.mean(s2):.2f} | {statistics.mean(a + b for a, b in zip(f2, s2)):.2f} |", ""]
    return md


def cyc_room(c):
    o = sorted(range(len(c)), key=lambda i: c[i]); n = len(c); r = [0.0] * n
    for k, i in enumerate(o): r[i] = ((c[o[(k + 1) % n]] - c[o[k - 1]]) % 720) / 2
    return r


def readers(repo, zl, rnd):
    a = repo / "research/2026-12-11-zodiaque-anneaux"; rd = [json.load(open(a / f)) for f in ("lecteur_1.json", "lecteur_2.json")]
    pages = dict(poissons="f70v2", belier_sombre="f70v1", belier_clair="f71r", taureau_clair="f71v", taureau_sombre="f72r1")
    by, cur = {}, None
    for (pg, loc), (g, c, start) in zl.items():
        if start or cur is None or cur[0] != pg: cur = (pg, []); by.setdefault(pg, []).append(cur[1])
        if g and c is not None: cur[1].append((g, c))
    mins = lambda h: (int(h[:2]) % 12) * 60 + int(h[3:]); used = []
    for name, pg in pages.items():
        for ri, key in enumerate(("exterieur", "interieur")):
            if ri >= len(by.get(pg, [])): continue
            ls = by[pg][ri]; figs = [[mins(f["heure"]) for f in r[name].get(key, [])] for r in rd]
            if len(ls) < MINR or any(len(f) != len(ls) for f in figs): continue
            order = sorted(range(len(ls)), key=lambda i: ls[i][1]); rr = [cyc_room(sorted(f)) for f in figs]; room = [0.0] * len(ls)
            for k, i in enumerate(order): room[i] = (rr[0][k] + rr[1][k]) / 2
            used.append((pg, key, [len(g) for g, _ in ls], room, cyc_room([c for _, c in ls])))
    obs = statistics.mean(rho(u[2], u[3]) for u in used)
    null = [statistics.mean(rho(rnd.sample(u[2], len(u[2])), u[3]) for u in used) for _ in range(10000)]
    p = (1 + sum(x >= obs for x in null)) / 10001
    return ["### Check: room from the S71 readers' figure positions (images only)\n",
            f"Rings: {', '.join(f'{u[0]} {u[1]} ({len(u[2])})' for u in used)}; {sum(len(u[2]) for u in used)} labels.\n",
            "| Measure | Mean within-ring rho |", "|---|---:|",
            f"| Length vs readers' room | {obs:+.3f} (p {p:.4f}) |",
            f"| Length vs ZL room, same rings (cyclic) | {statistics.mean(rho(u[2], u[4]) for u in used):+.3f} |",
            f"| Readers' room vs ZL room | {statistics.mean(rho(u[3], u[4]) for u in used):+.3f} |", ""]


if __name__ == "__main__":
    repo, out = Path(sys.argv[1]), Path(sys.argv[5]); rnd = random.Random(SEED); d = repo / "voynich_20261028/data"
    zl = labels(d / "ZL3b-n.txt"); it = labels(d / "IT2a-n.txt")
    md = ["## T435 (exploratory): zodiac label length, room on the ring vs order\n",
          "| Lengths from | Rings | Labels | Length vs room | p | Length vs order, room fixed | p | Length vs room, order fixed | p |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, R in (("ZL", rings(zl)), ("IT2a", rings(zl, it))):
        obs = measures(R); null = [measures(shuffled(R, rnd)) for _ in range(NNULL)]
        ps = [(1 + sum(n[k] >= obs[k] for n in null)) / (1 + NNULL) for k in range(3)]
        md.append(f"| {name} | {len(R)} | {sum(map(len, R))} | {obs[0]:+.3f} | {ps[0]:.4f} | {obs[1]:+.3f} | {ps[1]:.4f} | {obs[2]:+.3f} | {ps[2]:.4f} |")
        print(name, obs, ps, file=sys.stderr, flush=True)
    R = rings(zl); zb, rb = {}, {}
    for ls in R:
        x = [len(g) for g, _ in ls]; m, s = statistics.mean(x), statistics.pstdev(x) or 1
        for (g, c), r in zip(ls, room(ls)): zb.setdefault((c // 60) % 12, []).append((len(g) - m) / s); rb.setdefault((c // 60) % 12, []).append(r)
    hours = [9, 10, 11, 0, 1, 2, 3, 4, 5, 6, 7, 8]
    md += ["\n### Hour profile (ZL)\n", "| Clock hour | " + " | ".join(f"{h or 12}" for h in hours) + " |", "|---|" + "---:|" * 12,
           "| Length z | " + " | ".join(f"{statistics.mean(zb[h]):+.2f}" for h in hours) + " |",
           "| Room (min) | " + " | ".join(f"{statistics.mean(rb[h]):.0f}" for h in hours) + " |",
           "| Labels | " + " | ".join(str(len(zb[h])) for h in hours) + " |", ""]
    md += readers(repo, zl, rnd) + parts(zl, words(d / "ZL3b-n.txt"), rnd)
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text("\n".join(md)); print("\n".join(md))
