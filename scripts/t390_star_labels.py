"""T390: are the star labels star names? An astrologer labeling a star chart around 1400 would use the names engraved on the astrolabes
of his day (al habor, aldebaran, alhaiot, wega ...). If the 76 star labels (`Ls`) spell such names under one homophonic key, many labels
fit names jointly: each glyph stands for one letter across all labels, a letter may have several glyphs.
Names: every complete engraved name on five European astrolabe retes of the 14th century to about 1400 (Oxford History of Science
Museum catalogue, inventory 47674, 41468, 52869, 36338, 47615); abbreviated or truncated forms dropped, words joined, grouped by star.
Fit: a label fits a name of the same length when at most E of its glyph positions break their glyph's majority letter (E 0 and 1).\nHalf the greedy passes take exact fits first, then longer names.
Statistic S = the most name letters assigned jointly under one key (each label once, each star once per page), best of RESTARTS
randomized greedy passes.
Null: the same names against NNULL sets of non-star labels (zodiac, pharma, nymph, circle ...) matched to the star labels' length
histogram and page sizes. p = (1 + null S >= real S) / (NNULL + 1).
Rule, fixed before running. Controls: 25 names enciphered with a random homophonic key among 51 non-star labels must reach p <= .005
in at least 4 of 5 at E 0; 76 non-star labels as fake star labels must reach p <= .005 in at most 1 of 5 at each E. Voynich: supported if
p <= .0025 at some E in ZL and IT2a; refuted if p > .05 in both at both E; otherwise undecided.
Usage: t390_star_labels.py REPO BIBLES WORK DL OUT.md [NNULL]"""
import collections, html, random, re, statistics, sys, unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
import vx  # noqa: E402

RETES, ES, RESTARTS, NNULL, NCTL, SEED = (235, 237, 241, 242, 253), (0, 1), 300, 400, 200, 390
FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?(L\w?)>\s*(.*)")
G = {}


def star_names(dl):
    """(letters, star) for every complete engraved name; marks of abbreviation drop the entry."""
    out = set()
    for i in RETES:
        t = (dl / f"astrolabe/rete_{i}.html").read_text(encoding="utf-8", errors="replace")
        rows = [[re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip() for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, flags=re.S | re.I)]
                for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, flags=re.S | re.I)]
        h = next(i for i, c in enumerate(rows) if c and c[0] == "Star name (on instrument)"); body = []
        for c in rows[h + 1:]:
            if len(c) != len(rows[h]): break
            body.append(c)
        for c in body:
            if c[0] == "" or "no name" in c[0]: continue
            raw = c[0].replace("[", "").replace("]", "")
            if re.search(r"[9‘’':.]", raw) or any(unicodedata.combining(ch) for ch in unicodedata.normalize("NFD", raw)): continue
            s = re.sub(r"[^a-z]", "", raw.lower())
            if len(s) >= 3: out.add((s, c[1].lower() or s))
    return sorted(out)


def labels(path):
    """(glyph units, page, type) per label line; words of one label joined; unreadable labels dropped."""
    out = []
    for raw in open(path, encoding="utf-8"):
        m = LOC.match(raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]); t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        w = re.sub(r"[.,]", "", t)
        if re.fullmatch(r"[a-z]+", w): out.append((tuple(vx.glyphs(w)), m[1], m[3]))
    return out


def fit(u, s, E):
    c = collections.defaultdict(collections.Counter)
    for g, ch in zip(u, s): c[g][ch] += 1
    cost = sum(sum(v.values()) - max(v.values()) for v in c.values())
    return ({g: v.most_common(1)[0][0] for g, v in c.items()}, cost) if cost <= E else None


def search(L, names, E, rnd):
    """L: list of (units, page). Best total letters assigned jointly; returns (S, picks, key)."""
    C = [(li, ni, len(s), K[0], K[1]) for li, (u, _) in enumerate(L) for ni, (s, _) in enumerate(names) if len(s) == len(u)
         for K in [fit(u, s, E)] if K]
    best = (0, [], {})
    for r in range(RESTARTS):
        order = sorted(C, key=lambda x: (x[4], -x[2] - 3 * rnd.random())) if r % 2 else rnd.sample(C, len(C))
        key, ul, us, tot, pick = {}, set(), set(), 0, []
        for li, ni, n, K, _ in order:
            st = (L[li][1], names[ni][1])
            if li in ul or st in us or any(key.get(g, c) != c for g, c in K.items()): continue
            key.update(K); ul.add(li); us.add(st); tot += n; pick.append((li, ni))
        if tot > best[0]: best = (tot, pick, dict(key))
    return best


def null_sets(target, pool, n, rnd):
    """Sets of pool labels with the target's length histogram, laid on pseudo-pages of the target's page sizes."""
    by = collections.defaultdict(list)
    for u, _, _ in pool: by[len(u)].append(u)
    sizes = list(collections.Counter(p for _, p in target).values()); lens = [len(u) for u, _ in target]; out = []
    for _ in range(n):
        us = [rnd.choice(by[k]) if by[k] else rnd.choice(pool)[0] for k in lens]; rnd.shuffle(us); pages = [f"p{i}" for i, s in enumerate(sizes) for _ in range(s)]
        out.append(list(zip(us, pages)))
    return out


def init(names, pool):
    G.update(names=names, pool=pool)


def score(spec):
    L, E, seed = spec
    return search(L, G["names"], E, random.Random(seed))[0]


def judge(L, E, nnull, ex, rnd, tag):
    sets = null_sets(L, G["pool"], nnull, rnd)
    real = search(L, G["names"], E, random.Random(f"{SEED}{tag}{E}"))
    nb = list(ex.map(score, [(s, E, f"{SEED}{tag}{E}{i}") for i, s in enumerate(sets)], chunksize=8))
    return dict(S=real[0], p=(1 + sum(b >= real[0] for b in nb)) / (len(nb) + 1), mean=statistics.mean(nb), mx=max(nb), best=real)


def planted(pool, names, rnd):
    stars = {}
    for s, st in names: stars.setdefault(st, []).append(s)
    pick = [rnd.choice(v) for v in rnd.sample(sorted(stars.values()), 25)]; letters = sorted(set("".join(pick)))
    units = [g for g, _ in collections.Counter(g for u, _, _ in pool for g in u).most_common(len(letters) + 5)]; rnd.shuffle(units)
    glyphs = {c: [units[i]] for i, c in enumerate(letters)}
    for i, g in enumerate(units[len(letters):]): glyphs[rnd.choice(letters)].append(g)
    L = [(tuple(rnd.choice(glyphs[c]) for c in s), "ctl") for s in pick] + [(u, "ctl") for u, _, _ in rnd.sample(pool, 51)]
    rnd.shuffle(L); return L


if __name__ == "__main__":
    repo, dl, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]); nnull = int(sys.argv[6]) if len(sys.argv) > 6 else NNULL
    names = star_names(dl); lab = {k: labels(repo / f) for k, f in FILES.items()}
    stars = {k: [(u, p) for u, p, t in v if t == "Ls"] for k, v in lab.items()}; pools = {k: [x for x in v if x[2] != "Ls"] for k, v in lab.items()}
    md = [f"## T390: star labels as astrolabe star names under one homophonic key\n",
          f"{len(names)} names for {len({s for _, s in names})} stars: " + ", ".join(s for s, _ in names) + "\n",
          f"Star labels: ZL {len(stars['ZL'])}, IT2a {len(stars['IT'])}; non-star label pool: ZL {len(pools['ZL'])}, IT2a {len(pools['IT'])}.\n",
          "### Controls (ZL pool)\n", "| Control | Replicate | E | S | Null mean | Null max | p | Passes |", "|---|---:|---:|---:|---:|---:|---:|---|"]
    ok, rnd = True, random.Random(SEED)
    with ProcessPoolExecutor(2, initializer=init, initargs=(names, pools["ZL"])) as ex:
        init(names, pools["ZL"])
        for kind in ("planted", "none"):
            for e in ES:
                hits = 0
                for r in range(5):
                    L = planted(pools["ZL"], names, rnd) if kind == "planted" else [(u, "ctl") for u, _, _ in rnd.sample(pools["ZL"], 76)]
                    x = judge(L, e, NCTL, ex, rnd, f"{kind}{r}"); hits += x["p"] <= .005
                    md.append(f"| {kind} | {r} | {e} | {x['S']} | {x['mean']:.1f} | {x['mx']} | {x['p']:.4f} | {'yes' if x['p'] <= .005 else 'no'} |")
                if kind == "planted" and e == 0: ok &= hits >= 4
                if kind == "none": ok &= hits <= 1
    md.append(f"\nControls: {'pass' if ok else 'FAIL'}.\n")
    res = {}
    if ok:
        md += ["### Voynich star labels\n", "| Text | E | S | Null mean | Null max | p |", "|---|---:|---:|---:|---:|---:|"]
        for k in FILES:
            with ProcessPoolExecutor(2, initializer=init, initargs=(names, pools[k])) as ex:
                init(names, pools[k])
                for e in ES:
                    res[(k, e)] = x = judge(stars[k], e, nnull, ex, rnd, k)
                    md.append(f"| {k} | {e} | {x['S']} | {x['mean']:.1f} | {x['mx']} | {x['p']:.4f} |")
        for k in FILES:
            S, pick, key = res[(k, max(ES))]["best"]
            md += [f"\n{k}, E {max(ES)}: forced assignment (mechanical, not a reading): " + "; ".join(f"`{''.join(stars[k][li][0])}` {stars[k][li][1]} = {names[ni][0]}" for li, ni in pick)]
        sup = any(all(res[(k, e)]["p"] <= .0025 for k in FILES) for e in ES); ref = all(res[(k, e)]["p"] > .05 for k in FILES for e in ES)
        verdict = "supported" if sup else "refuted" if ref else "undecided"
    else:
        verdict = "control-failed"
    md.append(f"\nVerdict: {verdict}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
