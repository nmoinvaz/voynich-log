"""A copying scribe whose first glyph after a space follows the previous word's last glyph.

The scribe is T286's near-the-pen fabriquer (L 60, v 0.8) with T287's settings. After its copy, edit and agreement
steps, a word that is not first in its line gets its first glyph drawn as in T213 (gamma 0): from the first glyphs the
section writes before the word's stem, weighted by the section's last-to-first glyph ratio to the power beta.
Same-page copying (haut, gauche, page, suite) is scaled by c."""
import collections, random, statistics, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
REPO, DL = Path.home() / "Source/voynich-research", HERE.parent / "dl"
if len(sys.argv) < 5: sys.argv = [sys.argv[0], str(REPO), str(DL / "bible"), "", str(DL)]  # read at import below
import mx, vx  # noqa: E402,E401
import scorecard as SC  # noqa: E402
import t1774_stat as U  # noqa: E402
import t1789_lib as M  # noqa: E402
import t286_near_pen  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402

NEAR, PREV = 60, 0.8
T287 = {"haut": 0.013301853025000561, "gauche": 0.058541988311086486, "page": 0.32892691907481036,
        "tel_quel": 0.5366996019084022, "deux_retouches": 0.21820374076429747, "marque_debut": 0.98,
        "marque_fin": 0.3466925582439685, "accord": 0.626016378321292, "suite": 0.3169532607899566,
        "coupure": 0.23628795930373034, "reserve": 147}
COPY_KEYS = ("haut", "gauche", "page", "suite")
BETAS, COPIES = (0, .5, 1, 1.5, 2, 2.5, 3), (0, .5, 1)
FIT_SEEDS, TEST_SEEDS = (1, 2, 3), (11, 12, 13, 14, 15)
INT = __import__("json").loads((REPO / "research/2026-12-19-fabrication/INTERVALLES2.json").read_text())
FAMILIES = {"s79": [f"s79:{k}" for k in INT["B"]], "sc": [f"sc:{k}" for k in SC.CORE], "merge": ["G", "removed"],
            "space": ["S", "U_space"]}
TUNE_N = {"s79": 7, "sc": 4, "merge": 1, "space": 1}


def split(seed=1792):
    """Half of each trait family to tune on, the rest to test on."""
    rng, tune, test = random.Random(seed), [], []
    for fam, keys in FAMILIES.items():
        keys = list(keys); rng.shuffle(keys)
        tune += keys[:TUNE_N[fam]]; test += keys[TUNE_N[fam]:]
    return tune, test


TUNE, TEST = split()


def setup():
    """mx and the S79 modules, loaded as t287_retune.py loads them."""
    mx.setup(str(REPO), str(DL))
    fab = REPO / "research/2026-12-19-fabrication"
    sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; local = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E401
    F1.retoucher = local; sys.argv = argv; F3.B.N_MEL = 8
    return F1, F2, F3


class Junction:
    def __init__(self, V):
        toks = SC.words(V)
        self.pre, self.start = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
        for w, c in collections.Counter(toks).items(): self.pre[w[1:]][w[0]] += c
        for w in toks: self.start[w[1] if len(w) > 1 else "$"][w[0]] += 1
        self.ratio = edge_ratio(V)

    def first(self, w, prev, beta, rnd):
        s = tuple(vx.glyphs(w))[1:]
        c = self.pre.get(s) or self.start.get(s[0] if s else "$") or self.start["$"]
        last, gs = vx.glyphs(prev)[-1], sorted(c)
        return rnd.choices(gs, [c[g] * self.ratio(last, g) ** beta for g in gs])[0] + "".join(s)


def fabriquer(F1, mise_en_page, reserve, R, graine, v, L=None, J=None, beta=0):
    """t286_near_pen.fabriquer with one added step, marked below; with beta 0 it draws the same numbers."""
    r = random.Random(graine); mots_r = [w for w, _ in reserve]; poids = [n for _, n in reserve]; pages = []; prev = []
    for lignes in mise_en_page:
        page = []; ecrits = []; fil = None
        for n in lignes:
            ligne = []
            while len(ligne) < n:
                j = len(ligne)
                u = r.random(); src = None; variante = False
                if fil is not None and fil + 1 < len(ecrits) - 1 and r.random() < R.get("suite", 0.0):
                    fil += 1; src = ecrits[fil]
                elif page and u < R["haut"]:
                    h = page[-1]; k = min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1)))); src = h[k]
                elif ligne and u < R["haut"] + R["gauche"]:
                    src = ligne[-r.choice((1, 1, 2, 3)) if len(ligne) >= 3 else -1]; variante = True
                elif ecrits and u < R["haut"] + R["gauche"] + R["page"]:
                    fil = r.randrange(len(ecrits)) if L is None else max(0, len(ecrits) - 1 - int(r.expovariate(1 / L))); src = ecrits[fil]
                if src is None:
                    src = r.choice(prev) if prev and r.random() < v else r.choices(mots_r, poids)[0]
                w = src
                if variante or r.random() > R["tel_quel"]:
                    w = F1.retoucher(w, r)
                    if r.random() < R["deux_retouches"]: w = F1.retoucher(w, r)
                if ligne and r.random() < R.get("accord", 0.0):
                    p = ligne[-1]
                    if p.endswith("y") and w.startswith("o"): w = "q" + w
                    elif p[-1] in "rlns" and w.startswith("qo"): w = w[1:]
                    elif p[-1] in "rl" and w.startswith("d") and len(w) > 2: w = w[1:]
                if ligne and beta:  # the added step
                    w = J.first(w, ligne[-1], beta, r)
                if j == 0 and r.random() < R["marque_debut"]:
                    w = r.choice(F1.INITIALES) + (w[1:] if r.random() < 0.5 and len(w) > 2 else w)
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(F1.FINALES, len(F1.FINALES)):
                        if w.endswith(a) and len(w) > len(a): w = w[:len(w) - len(a)] + b; break
                if j < n - 1 and len(w) >= 4 and r.random() < R.get("coupure", 0.0):
                    for g in r.sample(F1.COUPES, len(F1.COUPES)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w):
                            ligne.append(w[:k]); ecrits.append(w[:k]); w = g; break
                ligne.append(w); ecrits.append(w)
            page.append(ligne)
        pages.append(page); prev = ecrits
    return pages


class Section:
    def __init__(self, mods, sec):
        self.F1, self.F2, self.F3 = mods
        self.sec, self.V = sec, SC.structure(sec)
        self.mep, self.res, self.VOC = self.F2.section(sec, T287["reserve"])
        self.J = Junction(self.V)

    def write(self, beta, c, seed):
        R = dict(T287)
        for k in COPY_KEYS: R[k] = T287[k] * c
        return fabriquer(self.F1, self.mep, self.res, R, seed, PREV, NEAR, self.J, beta)

    def traits(self, pages):
        return {**self.s79(pages), **test_traits(glyph_pages(pages))}

    def s79(self, pages):
        m = self.F3.B.mesurer(pages); fl = [w for pg in pages for l in pg for w in l]
        m["mots_existants"] = round(sum(w in self.VOC for w in fl) / len(fl), 4)
        m["formes_existantes"] = round(sum(w in self.VOC for w in set(fl)) / len(set(fl)), 4)
        return {f"s79:{k}": v for k, v in m.items()}


def glyph_pages(pages):
    """Pages of EVA strings as scorecard structure, one paragraph per page."""
    return [[[[tuple(vx.glyphs(w)) for w in l if w] for l in pg]] for pg in pages]


def test_traits(T):
    """Scorecard core, merge gain and removed share, space memory: T is pages -> paragraphs -> lines -> glyph tuples."""
    out = {f"sc:{k}": v for k, v in SC.traits(T, layout=False).items()}
    lines = [l for pg in T for para in pg for l in para if l]
    g = M.score(lines)
    u = [U.measure(lines, s) for s in U.STAT_SEEDS]
    out.update(G=g["G"], removed=g["removed"], S=statistics.median(x["S"] for x in u),
               U_space=statistics.median(x["u_space"] for x in u))
    return out


def band(k, t, sec, planted):
    """S79 band: the section's interval, or for a planted target the same width around its value."""
    a, b = INT[sec][k[4:]]
    return (t - (b - a) / 2, t + (b - a) / 2) if planted else (a, b)


def match(k, v, t, sec, planted):
    if k.startswith("s79:"):
        a, b = band(k, t, sec, planted); return a <= v <= b
    if k.startswith("sc:"): return SC.match(k[3:], v, t)
    if k == "G": return v is not None and abs(v - t) <= .25 * t
    if k == "removed": return abs(v - t) <= .10
    if k == "S": return v is not None and v >= .25
    if k == "U_space": return v is not None and t / 2 <= v <= 2 * t
    raise KeyError(k)


def self_test(sec):
    s = sec.write(0, 1, 1)
    R = dict(T287)
    assert s == t286_near_pen.fabriquer(sec.F1, sec.mep, sec.res, R, 1, PREV, NEAR)
    assert sec.write(2, 1, 1) != s and sec.write(2, 1, 1) == sec.write(2, 1, 1)
