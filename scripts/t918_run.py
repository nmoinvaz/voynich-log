"""T918: do Voynich word types keep their own clumping habit from page to page? Plan: results/t918/plan.md.
Usage: t918_run.py DL REPO OUTDIR STEP
STEP: reader | stylevar | gate | score | beside
reader, stylevar and gate only see each group's words shuffled among its pages. score and beside refuse unless plan.sha256
matches plan.md and every gate row passed."""
import csv, hashlib, random, re, sys
from collections import Counter, defaultdict
from math import lgamma
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t859_surprisal as B
from t884_reader import bible_tokens

SEED = 918
READINGS = ("ZL3b", "IT2a")
MIN_HALF, TOP_PAIRS, MIN_GLYPH = 3, 40, 10
NDRAW, NCOPY, BAR, REF, PBAR = 2000, 200, .16, .08, .0025
NEED_REF, FALSE_MAX, NEED_PLANT, STYLE_MAX = 160, 4, 170, 10
SHARE, SHAPE, PLANT_MIN = .3, 1.0, 6
B_VARIATION, RHO, NVAR = 5.8, .9, 20
NAMED = [r"ee", r"^ch|^sh", r"sh", r"k", r"t", r"edy$", r"dy$", r"^qo", r"^o", r"ii", r"ain$|aiin$", r"ol$|or$", r"^d", r"al$|ar$"]
UNNAMED = [r"eed", r"^qok", r"^cho", r"eey$", r"^o[kt]e", r"da?iin", r"^[cs]h.*dy$", r"lk", r"ched", r"qokee"]
STYLES = {"style_named": (NAMED, 0.0), "style_named_drift": (NAMED, RHO), "style_unnamed": (UNNAMED, 0.0),
          "style_unnamed_drift": (UNNAMED, RHO)}


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def parse(text):
    """Pages with P-locus words in file order, each with its header variables."""
    meta, pages, drop, gaps, commas = {}, {}, 0, 0, 0
    for raw in text.split("\n"):
        h = re.match(r"<(f\w+)>\s*<!(.*)>", raw)
        if h: meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); continue
        m = re.match(r"<(f\w+)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m or not m[4].startswith("P") or meta.get(m[1], {}).get("L") not in ("A", "B"): continue
        t = m[5]; gaps += len(re.findall(r"<[-~]>", t)); t = re.sub(r"<[-~]>", ".", t)
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t)
        commas += t.count(","); raw_words = [x for x in t.replace(",", ".").split(".") if x]
        ws = [x for x in raw_words if re.fullmatch(r"[a-z]+", x)]; drop += len(raw_words) - len(ws)
        if ws: pages.setdefault(m[1], []).extend(ws)
    return meta, pages, drop, gaps, commas


class Cell:
    """One reading and language. The words are pooled by group and shuffled on loading, so the real page order stays out
    of everything except real()."""
    def __init__(self, dl, reading, lang):
        meta, pages, self.drop, self.gaps, self.commas = parse((Path(dl) / f"ivtff/{reading}-n.txt").read_text(encoding="utf-8"))
        ids = [p for p in pages if meta[p]["L"] == lang]
        self.name, self.ids = f"{reading}-{lang}", ids
        self.group = [f"{meta[p].get('I')}{meta[p].get('H')}" for p in ids]
        self.quire = [meta[p].get("Q") for p in ids]
        self._real = [pages[p] for p in ids]
        rng = prand(f"margins:{self.name}")
        pool = defaultdict(list)
        for g, w in zip(self.group, self._real): pool[g] += sorted(w)
        for v in pool.values(): rng.shuffle(v)
        self.pages, at = [], Counter()
        for g, w in zip(self.group, self._real):
            self.pages.append((g, pool[g][at[g]:at[g] + len(w)])); at[g] += len(w)

    def real(self): return list(zip(self.group, self._real))


def pour(words, pages):
    out, a = [], 0
    for g, w in pages: out.append((g, words[a:a + len(w)])); a += len(w)
    assert a <= len(words)
    return out


def alternate_pages(pages):
    seen, out = Counter(), ([], [])
    for g, w in pages: out[seen[g] % 2].append((g, w)); seen[g] += 1
    return out


def alternate_quires(pages, quires):
    rank = {q: i for i, q in enumerate(dict.fromkeys(quires))}
    out = ([], [])
    for pg, q in zip(pages, quires): out[rank[q] % 2].append(pg)
    return out


def dispersion(half, types):
    """Pages holding each type over pages expected if its tokens in a group fell at random among the group's slots."""
    groups = defaultdict(list)
    for g, w in half: groups[g].append(Counter(w))
    idx = {t: i for i, t in enumerate(types)}
    obs, exp, n_t = np.zeros(len(types)), np.zeros(len(types)), np.zeros(len(types))
    for pages in groups.values():
        sizes = [sum(c.values()) for c in pages]; N = sum(sizes)
        tot = Counter()
        for c in pages:
            for t, n in c.items():
                if t in idx: tot[t] += n; obs[idx[t]] += 1
        cache = {}
        for t, n in tot.items():
            if n not in cache:
                cache[n] = sum(1.0 if N - s < n else 1 - np.exp(lgamma(N - s + 1) - lgamma(N - s - n + 1) - lgamma(N + 1) + lgamma(N - n + 1)) for s in sizes)
            exp[idx[t]] += cache[n]; n_t[idx[t]] += n
    return obs / exp, n_t


def spelled(types):
    """Spelling columns, the same for both halves."""
    tok = [["^"] + B.TOK.findall(w) + ["$"] for w in types]
    uni = Counter(g for t in tok for g in t[1:-1]); bi = Counter((a, b) for t in tok for a, b in zip(t, t[1:]))
    U = sorted(g for g, c in uni.items() if c >= MIN_GLYPH)
    Bi = sorted(bi, key=lambda p: (-bi[p], p))[:TOP_PAIRS]
    X = []
    for t in tok:
        cu, cb = Counter(t[1:-1]), Counter(zip(t, t[1:]))
        X.append([len(t) - 2] + [cu[g] for g in U] + [cb[p] for p in Bi])
    return np.array(X, float)


def resid(d, n, S, w):
    X = np.column_stack([np.ones(len(n)), np.log(n), np.log(n) ** 2, 1 / n, S])
    pen = np.full(X.shape[1], 1.0); pen[:4] = 0
    beta = np.linalg.solve((X * w[:, None]).T @ X + np.diag(pen), (X * w[:, None]).T @ d)
    return d - X @ beta


def measure(halves):
    """(r, types, residuals of the two halves)."""
    a, b = halves
    ca, cb = Counter(x for _, w in a for x in w), Counter(x for _, w in b for x in w)
    types = sorted(t for t in ca if ca[t] >= MIN_HALF and cb[t] >= MIN_HALF)
    (da, na), (db, nb) = dispersion(a, types), dispersion(b, types)
    w = np.sqrt(np.minimum(na, nb)); S = spelled(types)
    ra, rb = resid(da, na, S, w), resid(db, nb, S, w)
    x, y = ra - np.average(ra, weights=w), rb - np.average(rb, weights=w)
    return float((w * x * y).sum() / np.sqrt((w * x * x).sum() * (w * y * y).sum())), types, ra, rb


def stat(pages): return measure(alternate_pages(pages))[0]


def by_group(pages):
    groups = defaultdict(list)
    for i, (g, _) in enumerate(pages): groups[g].append(i)
    return groups


def shuffled(pages, rng):
    out = [None] * len(pages)
    for ids in by_group(pages).values():
        words = [x for i in ids for x in pages[i][1]]; rng.shuffle(words); a = 0
        for i in ids: out[i] = (pages[i][0], words[a:a + len(pages[i][1])]); a += len(pages[i][1])
    return out


def plant_content(pages, rng):
    """A share of the types with PLANT_MIN tokens or more get their own favored pages within each group."""
    cnt = Counter(x for _, w in pages for x in w)
    types = sorted(t for t, n in cnt.items() if n >= PLANT_MIN)
    chosen = set(rng.sample(types, int(SHARE * len(types))))
    nr = np.random.default_rng(rng.getrandbits(64))
    out = [None] * len(pages)
    for ids in by_group(pages).values():
        words = [x for i in ids for x in pages[i][1]]
        room = np.array([len(pages[i][1]) for i in ids], float)
        placed = [[] for _ in ids]
        rest = [x for x in words if x not in chosen]; rng.shuffle(rest)
        for t in sorted({x for x in words if x in chosen}):
            fav = nr.gamma(SHAPE, size=len(ids))
            for _ in range(words.count(t)):
                p = fav * room; k = nr.choice(len(ids), p=p / p.sum()); placed[k].append(t); room[k] -= 1
        a = 0
        for k, i in enumerate(ids):
            need = len(pages[i][1]) - len(placed[k])
            w = placed[k] + rest[a:a + need]; a += need; rng.shuffle(w); out[i] = (pages[i][0], w)
    return out


def family_table(words, fams): return {t: np.array([bool(re.search(f, t)) for f in fams], float) for t in set(words)}


def plant_style(pages, fams, sd, rho, rng):
    """Each page favors or shuns whole spelling families; the preference follows an AR(1) walk in page order when rho > 0.
    Words stay in their group."""
    nr = np.random.default_rng(rng.getrandbits(64))
    walk = np.zeros((len(pages), len(fams))); walk[0] = nr.normal(0, sd, len(fams))
    for i in range(1, len(pages)): walk[i] = rho * walk[i - 1] + np.sqrt(1 - rho * rho) * nr.normal(0, sd, len(fams))
    out = [None] * len(pages)
    for ids in by_group(pages).values():
        words = [x for i in ids for x in pages[i][1]]; rng.shuffle(words)
        F = family_table(words, fams)
        room = np.array([len(pages[i][1]) for i in ids], float); placed = [[] for _ in ids]
        for x in words:
            p = room * np.exp(walk[ids] @ F[x]); k = nr.choice(len(ids), p=p / p.sum()); placed[k].append(x); room[k] -= 1
        for i, w in zip(ids, placed): out[i] = (pages[i][0], w)
    return out


def variation(pages, fams):
    """Median over families of the between-page variance of the family's share within groups, over its binomial value."""
    words = [x for _, w in pages for x in w]; F = family_table(words, fams)
    K = np.array([sum((F[x] for x in w), np.zeros(len(fams))) for _, w in pages]); n = np.array([len(w) for _, w in pages], float)
    num, den = np.zeros(len(fams)), np.zeros(len(fams))
    for ids in by_group(pages).values():
        if len(ids) < 2: continue
        p = K[ids].sum(0) / n[ids].sum(); ok = (p > 0) & (p < 1)
        num[ok] += (((K[ids][:, ok] - np.outer(n[ids], p[ok])) ** 2) / (np.outer(n[ids], p[ok] * (1 - p[ok])))).sum(0)
        den[ok] += len(ids) - 1
    return float(np.median(num[den > 0] / den[den > 0]))


def write(path, rows):
    with path.open("w", newline="") as f: csv.writer(f, lineterminator="\n").writerows(rows)


def read(path): return list(csv.DictReader(path.open()))
def cells(dl, lang="B"): return [Cell(dl, r, lang) for r in READINGS]


def cmd_reader(dl, out):
    rows = [["cell", "pages", "tokens", "types", "types_in_both_halves_of_shuffled", "fRos_tokens", "dropped_words_file", "gap_marks_file", "doubtful_commas_file", "groups"]]
    for lang in ("B", "A"):
        for c in cells(dl, lang):
            words = [x for _, w in c.pages for x in w]
            ros = sum(len(w) for p, (_, w) in zip(c.ids, c.pages) if p == "fRos")
            groups = " ".join(f"{g}:{len(ids)}" for g, ids in by_group(c.pages).items())
            rows.append([c.name, len(c.pages), len(words), len(set(words)), len(measure(alternate_pages(c.pages))[1]), ros, c.drop, c.gaps, c.commas, groups])
            print(*rows[-1], sep=",")
    write(out / "reader.csv", rows)


def cmd_stylevar(dl, out):
    """Raise each style plant's sd from .6 in steps of .05 until its page variation reaches B's."""
    rows = [["cell", "plant", "sd", "variation", "chosen"]]
    for c in cells(dl):
        for name, (fams, rho) in STYLES.items():
            for step in range(12, 41):
                sd = step / 20
                v = float(np.mean([variation(plant_style(c.pages, fams, sd, rho, prand(f"var:{c.name}:{name}:{sd}:{i}")), fams) for i in range(NVAR)]))
                rows.append([c.name, name, f"{sd:.2f}", f"{v:.2f}", int(v >= B_VARIATION)]); print(*rows[-1], sep=",", flush=True)
                if v >= B_VARIATION: break
    write(out / "stylevar.csv", rows)


def null_draws(c, label):
    """r under shuffles of the words among pages within group."""
    return np.array([stat(shuffled(c.pages, prand(f"{label}:{c.name}:{i}"))) for i in range(NDRAW)])


def pvalue(nl, r): return float((nl >= r).mean())


def cmd_gate(dl, out):
    sds = {(r["cell"], r["plant"]): float(r["sd"]) for r in read(out / "stylevar.csv") if r["chosen"] == "1"}
    rows = [["cell", "plant", "sd", "copies", "mean_r", "sd_r", "min_r", "max_r", "supported", "refuted", "need", "passed"]]
    nullrows = [["cell", "draws", "mean", "sd", "q9975", "max"]]
    for c in cells(dl):
        nl = null_draws(c, "null")
        nullrows.append([c.name, NDRAW, f"{nl.mean():.4f}", f"{nl.std(ddof=1):.4f}", f"{np.quantile(nl, .9975):.4f}", f"{nl.max():.4f}"])
        print(*nullrows[-1], sep=",", flush=True)
        plants = {"shuffled": lambda g: shuffled(c.pages, g), "content": lambda g: plant_content(c.pages, g)}
        for name, (fams, rho) in STYLES.items():
            plants[name] = lambda g, fams=fams, rho=rho, sd=sds[c.name, name]: plant_style(c.pages, fams, sd, rho, g)
        for name, make in plants.items():
            rs = np.array([stat(make(prand(f"gate:{c.name}:{name}:{i}"))) for i in range(NCOPY)])
            sup = sum(r >= BAR and pvalue(nl, r) <= PBAR for r in rs); ref = sum(r <= REF for r in rs)
            if name == "shuffled": need, ok = f"supported<={FALSE_MAX} refuted>={NEED_REF}", sup <= FALSE_MAX and ref >= NEED_REF
            elif name == "content": need, ok = f"supported>={NEED_PLANT}", sup >= NEED_PLANT
            else: need, ok = f"supported<={STYLE_MAX}", sup <= STYLE_MAX
            rows.append([c.name, name, sds.get((c.name, name), ""), NCOPY, f"{rs.mean():.4f}", f"{rs.std(ddof=1):.4f}", f"{rs.min():.4f}", f"{rs.max():.4f}", sup, ref, need, int(ok)])
            print(*rows[-1], sep=",", flush=True)
    write(out / "null.csv", nullrows); write(out / "gate.csv", rows)


def locked(out):
    want = (out / "plan.sha256").read_text().split()[0]
    assert hashlib.sha256((out / "plan.md").read_bytes()).hexdigest() == want, "plan.md changed"


def cmd_score(dl, out):
    locked(out)
    failed = [f"{r['cell']} {r['plant']}" for r in read(out / "gate.csv") if r["passed"] != "1"]
    if failed:
        (out / "verdict.txt").write_text("control-failed: " + "; ".join(failed) + "\n"); print("control-failed", failed); return
    rows = [["cell", "types", "r", "null_draws_at_or_above", "p", "call"]]; calls = []
    for c in cells(dl):
        nl = null_draws(c, "null"); r, types, _, _ = measure(alternate_pages(c.real())); p = pvalue(nl, r)
        call = "supported" if r >= BAR and p <= PBAR else "refuted" if r <= REF else "undecided"
        calls.append(call); rows.append([c.name, len(types), f"{r:.4f}", int((nl >= r).sum()), f"{p:.4f}", call]); print(*rows[-1], sep=",")
    write(out / "results.csv", rows)
    verdict = calls[0] if len(set(calls)) == 1 and calls[0] != "undecided" else "undecided"
    (out / "verdict.txt").write_text(verdict + "\n"); print("verdict", verdict)


def cmd_beside(dl, repo, out):
    locked(out)
    assert (out / "results.csv").exists() or (out / "verdict.txt").exists(), "score first"
    rows = [["cell", "row", "types", "r", "p"]]
    for c in cells(dl, "A"):
        nl = null_draws(c, "nullA"); r, types, _, _ = measure(alternate_pages(c.real()))
        rows.append([c.name, "Currier A", len(types), f"{r:.4f}", f"{pvalue(nl, r):.4f}"]); print(*rows[-1], sep=",", flush=True)
    typerows = [["cell", "end", "rank", "type", "resid_half1", "resid_half2", "mean"]]
    for c in cells(dl):
        r, types, _, _ = measure(alternate_quires(c.real(), c.quire))
        rows.append([c.name, "halves by alternate quires", len(types), f"{r:.4f}", ""]); print(*rows[-1], sep=",", flush=True)
        _, types, ra, rb = measure(alternate_pages(c.real())); m = (ra + rb) / 2
        order = sorted(range(len(types)), key=lambda i: (m[i], types[i]))
        for end, pick in (("most clumped", order[:10]), ("least clumped", order[::-1][:10])):
            typerows += [[c.name, end, k + 1, types[i], f"{ra[i]:.4f}", f"{rb[i]:.4f}", f"{m[i]:.4f}"] for k, i in enumerate(pick)]
    write(out / "types.csv", typerows)
    nat = {lang: bible_tokens(dl, lang)[0] for lang in B.NAT}
    timm = [[x for line in t for x in line] for t in B.timm()]
    naib = [x for line in B.naibbe(repo) for x in line]
    ctl = [["cell", "text", "source", "offset", "types", "r"]]
    for c in cells(dl):
        N = sum(len(w) for _, w in c.pages)
        src = [("Bible", lang, int(f * len(w)), w) for lang, w in nat.items() for f in (0, .4) if int(f * len(w)) + N <= len(w)]
        src += [("Timm", i, 0, w) for i, w in enumerate(timm) if len(w) >= N]
        src += [("Naibbe", "naibbe", a, naib) for a in range(0, len(naib) - N + 1, max(1, (len(naib) - N) // 8))]
        for text, name, a, w in src:
            r, types, _, _ = measure(alternate_pages(pour(w[a:], c.pages)))
            ctl.append([c.name, text, name, a, len(types), f"{r:.4f}"])
        for text in ("Bible", "Timm", "Naibbe"):
            v = [float(x[5]) for x in ctl[1:] if x[0] == c.name and x[1] == text]
            rows.append([c.name, f"{text} n={len(v)} mean (min..max {min(v):.4f}..{max(v):.4f})", "", f"{np.mean(v):.4f}", ""]); print(*rows[-1], sep=",", flush=True)
    write(out / "controls.csv", ctl); write(out / "beside.csv", rows)


if __name__ == "__main__":
    dl, repo, out, step = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    out.mkdir(parents=True, exist_ok=True)
    if step == "beside": cmd_beside(dl, repo, out)
    else: {"reader": cmd_reader, "stylevar": cmd_stylevar, "gate": cmd_gate, "score": cmd_score}[step](dl, out)
