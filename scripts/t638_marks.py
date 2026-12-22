"""T638. Do marked paragraph starts lean on the gallows? See results/t638/plan.md.
Usage: t638_marks.py REPO BIBLES WORK DL STAGE   (facts | controls | score | posthoc)
score and posthoc refuse unless controls.json passed."""
from collections import Counter
from math import comb, exp
import json
from multiprocessing import Pool
from pathlib import Path
import random
import re
import statistics
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vx
from nulls_hapax_confirm import lines_from

GAL = {"k", "t", "p", "f", "ckh", "cth", "cph", "cfh"}
OUT = Path(__file__).resolve().parents[1] / "results/t638"
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
DRAWS, SEED, CUT, MINREF, RUNS = 5000, 638, .8, 3, 20
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(P\w?)>\s*(.*)")


def units(t):
    """Glyphs of a locus text as drawn; '?' is an unreadable glyph and 'X' a rare sign."""
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t).replace("<->", ".")
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\{?c@\d{3};h?\}?", "\x01", t)  # a bench around a rare gallows
    t = re.sub(r"@\d{3};", "\x02", t)
    spaces = len(re.findall(r"[.,]+", t.strip(".,")))
    t = re.sub(r"[{}'\s]", "", t)
    out = []
    for piece in re.findall(r"[a-z]+|\x01|\x02|\?", t.replace(",", ".")):
        out += vx.glyphs(piece) if piece.isalpha() else [{"\x01": "cth", "\x02": "X"}.get(piece, "?")]
    return out, sum(map(len, out)) + spaces


def parse(path):
    """One dict per paragraph locus in file order; kept marks the ones the repo's loader returns."""
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = LOCUS.match(raw)
        if not m:
            continue
        glyphs, width = units(m[5])
        first = glyphs[0] if glyphs else "?"
        out.append(dict(page=m[1], num=int(m[2]), loc=m[3], type=m[4], lang=lang.get(m[1]), n=len(glyphs), width=width,
                        mark="<%>" in m[5], gal=None if first in "?X" else first in GAL, gap="<->" in m[5], kept=False))
        out[-1]["key"] = m[1], int(m[2])
        clean = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]).replace("<->", ".")
        clean = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", clean)).replace(",", ".")
        words = [vx.glyphs(x) for x in clean.split(".") if re.fullmatch(r"[a-z]+", x)]
        out[-1].update(kept=bool(words), words=words, start=out[-1]["mark"] or m[3] == "@")
    mine = [(r["lang"], r["page"], r["words"], r["start"]) for r in out if r["kept"]]
    if mine != [r[:4] for r in lines_from(path)]:
        raise ValueError(f"{path.name}: parse differs from the repo's loader")
    return out


class Text:
    def __init__(self, rows):
        self.rows, n = rows, len(rows)
        ids = {}
        self.page = np.array([ids.setdefault(r["page"], len(ids)) for r in rows])
        self.pages = len(ids)
        self.n = np.array([r["n"] for r in rows])
        self.width = np.array([r["width"] for r in rows])
        self.mark = np.array([r["mark"] for r in rows])
        self.gal = np.array([bool(r["gal"]) for r in rows])
        self.known = np.array([r["gal"] is not None for r in rows])
        self.gap = np.array([r["gap"] for r in rows])
        self.lang = np.array([r["lang"] or "-" for r in rows])
        self.same = np.zeros(n, bool)
        self.same[1:] = self.page[1:] == self.page[:-1]
        self.below = self.same.copy()  # the locus stands on the line under the previous paragraph locus
        for i in np.flatnonzero(self.same):
            a, b = rows[i - 1], rows[i]
            next_num = b["num"] == a["num"] + 1
            self.below[i] = b["loc"] == "*" or (b["loc"] == "+" and next_num) or (b["loc"] == "=" and not next_num)

    def medians(self, mark, skip_last=False):
        above = np.zeros(len(mark), bool)
        above[:-1] = mark[1:] & self.same[1:]
        if skip_last:
            above[:-1] |= ~self.same[1:]
            above[-1] = True
        med = np.full(self.pages, np.nan)
        for p in range(self.pages):
            v = self.n[(self.page == p) & ~above]
            if len(v) >= MINREF:
                med[p] = np.median(v)
        return med

    def short(self, mark, cut=CUT, **kw):
        """Per locus: 1 the line above is short, 0 it is full, -1 there is none or it cannot be judged."""
        out = np.full(len(mark), -1)
        i = np.flatnonzero(self.below)
        med = self.medians(mark, **kw)[self.page[i]]
        out[i] = np.where(np.isnan(med), -1, 100 * self.n[i - 1] < round(100 * cut) * med)
        return out


def cells(t, mark, short, use=None):
    """Per page: starts under a full line, gallows among them, starts under a short line, gallows among them."""
    ok = mark & t.known & (short >= 0)
    if use is not None:
        ok &= use
    full, gal = short == 0, t.gal
    return np.stack([np.bincount(t.page[v], minlength=t.pages) for v in (ok & full, ok & full & gal, ok & ~full, ok & ~full & gal)], 1)


def D(c):
    nf, kf, ns, ks = np.asarray(c).sum(0)
    return kf / nf - ks / ns if nf and ns else float("nan")


def exact_tail(c):
    """P(D* >= D) and mean of D* when the full/short labels are permuted within pages."""
    dist = np.ones(1)
    for nf, kf, ns, ks in np.asarray(c).tolist():
        n, k = nf + ns, kf + ks
        dist = np.convolve(dist, [comb(k, x) * comb(n - k, nf - x) / comb(n, nf) if nf - x <= n - k else 0 for x in range(min(k, nf) + 1)])
    nf, kf, ns, ks = np.asarray(c).sum(0)
    mean = (dist * np.arange(len(dist))).sum()
    return dist[kf:].sum(), mean / nf - (kf + ks - mean) / ns


def permute(c, rng):
    fixed, pages = 0, []
    for nf, kf, ns, ks in np.asarray(c).tolist():
        if min(nf, ns, kf + ks, nf + ns - kf - ks) == 0:
            fixed += kf
        else:
            pages.append(([1] * (kf + ks) + [0] * (nf + ns - kf - ks), nf))
    out = np.empty(DRAWS)
    for d in range(DRAWS):
        k = fixed
        for g, nf in pages:
            rng.shuffle(g)
            k += sum(g[:nf])
        out[d] = k
    nf, kf, ns, ks = np.asarray(c).sum(0)
    return out / nf - (kf + ks - out) / ns, sum(len(g) for g, _ in pages)


def boot(c, rng):
    c = np.asarray(c)
    c = c[c.sum(1) > 0]
    n = len(c)
    pick = np.array([rng.choices(range(n), k=n) for _ in range(DRAWS)])
    s = c[pick].sum(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        v = s[:, 1] / s[:, 0] - s[:, 3] / s[:, 2]
    return np.percentile(v[~np.isnan(v)], [2.5, 97.5])


def judge(c, interval=True):
    nf, kf, ns, ks = (int(x) for x in np.asarray(c).sum(0))
    r = dict(full=nf, full_gal=kf, short=ns, short_gal=ks, D=D(c))
    if not nf or not ns:
        return r | dict(p=1., p_exact=1., center=float("nan"), movable=0, lo=float("nan"), hi=float("nan"), call="undefined")
    null, r["movable"] = permute(c, random.Random(SEED))
    r["p"] = (1 + int((null >= r["D"] - 1e-12).sum())) / (DRAWS + 1)
    r["p_exact"], r["center"] = map(float, exact_tail(c))
    r["lo"], r["hi"] = map(float, boot(c, random.Random(SEED))) if interval else (float("nan"),) * 2
    r["call"] = "leaning" if r["D"] >= .10 and r["p"] < .01 else "not leaning" if r["hi"] < .10 else "undecided"
    return r


# ---------------------------------------------------------------- simulated editors

def editor(t, kind, lean, seed):
    """ZL's lines with the marks of a simulated editor. Block and page tops keep ZL's marks."""
    rng = random.Random(seed)
    i = np.flatnonzero(t.below)
    mark = t.mark.copy()
    if kind == "honest":  # ZL's marks, their gallows openings dealt out again within the page
        base = set(i[t.mark[i]].tolist())
    else:
        mark[i] = False
        size = t.n if kind == "rule" else t.width
        med = np.array([np.median(size[t.page == p]) for p in range(t.pages)])
        r = size[i - 1] / med[t.page[i]]
        if kind == "rule":
            base = {int(j) for j, x in zip(i, r) if x < CUT and rng.random() < .9}
        else:
            r = [x * exp(rng.gauss(0, .05)) for x in r]
            base = {int(i[j]) for j in sorted(range(len(i)), key=r.__getitem__)[:int(t.mark[i].sum())]}
        mark[list(base)] = True
    short = t.short(mark)
    gal = t.gal
    if kind == "honest":
        gal = t.gal.copy()
        for p in range(t.pages):
            j = np.flatnonzero((t.page == p) & t.mark & t.known & (short >= 0))
            v = gal[j].tolist()
            rng.shuffle(v)
            gal[j] = v
    if lean:
        pool = [int(j) for j in i if j not in base and t.gal[j] and short[j] == 0]
        mark[rng.sample(pool, round(lean * len(pool)))] = True
        short = t.short(mark)
    keep, t.gal = t.gal, gal
    try:
        return cells(t, mark, short)
    finally:
        t.gal = keep


def simulated(job):
    kind, lean, seed = job
    return kind, lean, judge(editor(TEXT, kind, lean, seed))


EDITORS = [("rule", 0), ("rule", .2), ("eye", 0), ("eye", .2), ("honest", 0), ("honest", .2), ("honest", .5)]
NAMES = {"rule": "Marks 90% of lines under a short line", "eye": "Judges the width by eye, as many marks as ZL",
         "honest": "ZL's marks, gallows redealt within the page"}


def init(path):
    global TEXT
    vx.setup(sys.argv[1], sys.argv[4])
    TEXT = Text(parse(path))


def controls(paths):
    jobs = [(k, lean, 63800 + 100 * e + s) for e, (k, lean) in enumerate(EDITORS) for s in range(RUNS)]
    with Pool(2, init, (paths["ZL3b"],)) as pool:
        res = pool.map(simulated, jobs, chunksize=5)
    print("# T638 · Simulated editors on ZL's lines\n")
    print("| Editor | Also marks gallows lines under full lines | Starts under full / short | Median D | Leaning | Not leaning | Undecided | No start under a full line |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    calls = {}
    for kind, lean in EDITORS:
        r = [x for k, q, x in res if (k, q) == (kind, lean)]
        n = calls[kind, lean] = Counter(x["call"] for x in r)
        med = lambda f: statistics.median(x[f] for x in r)
        print(f"| {NAMES[kind]} | {lean:.0%} | {med('full'):.0f} / {med('short'):.0f} | {med('D'):+.3f} | {n['leaning']}/{RUNS} | "
              f"{n['not leaning']}/{RUNS} | {n['undecided']}/{RUNS} | {n['undefined']}/{RUNS} |")
        if max(abs(x["p"] - x["p_exact"]) for x in r) > .035:
            raise ValueError("permutation and exact tails disagree")
    gate = calls["rule", 0]["leaning"] <= 1 and calls["rule", .2]["leaning"] >= 18
    eye = dict(false=calls["eye", 0]["leaning"] <= 1, power=calls["eye", .2]["leaning"] >= 18)
    print(f"\nFixed control: **{'pass' if gate else 'FAIL'}**. By eye: false calls {'pass' if eye['false'] else 'FAIL'}, "
          f"power {'pass' if eye['power'] else 'FAIL'}.")
    (OUT / "controls.json").write_text(json.dumps(dict(gate=gate, eye=eye, runs=[dict(editor=k, lean=q, **x) for k, q, x in res]), indent=1) + "\n")


# ---------------------------------------------------------------- the two readings

def facts(texts):
    print("# T638 · What the files hold, before scoring\n")
    print("| Reading | P loci | Marked | Marked, gallows opening | Unmarked | Unmarked, gallows opening | Pairs on a page | Pairs one line apart | Of these marked | First glyph unread | Page has under 3 reference lines |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for name, t in texts.items():
        u, m, b = ~t.mark, t.mark, t.below
        med = np.isnan(t.medians(t.mark))[t.page]
        print(f"| {name} | {len(m)} | {m.sum()} | {(m & t.gal).sum()} | {u.sum()} | {(u & t.gal).sum()} | {t.same.sum()} | {b.sum()} | "
              f"{(b & m).sum()} | {(b & m & ~t.known).sum()} | {(b & m & med).sum()} |")


HEAD = "| {} | Under full: gallows / starts | Under short: gallows / starts | D | 95% interval | p | Mean D when permuted | Call |\n|---|---:|---:|---:|---:|---:|---:|---|"


def row(label, r):
    share = lambda k, n: f"{k}/{n} ({k/n:.1%})" if n else "0/0"
    print(f"| {label} | {share(r['full_gal'], r['full'])} | {share(r['short_gal'], r['short'])} | {r['D']:+.3f} | {r['lo']:+.3f} to {r['hi']:+.3f} | "
          f"{r['p']:.4f} | {r['center']:+.3f} | {r['call']} |")
    return r


def gate():
    state = json.loads((OUT / "controls.json").read_text())
    if not state["gate"]:
        sys.exit("controls failed; the marks are not scored")
    return state


def marks_of(zl, dl, name):
    at = {(m[1], int(m[2])): "<%>" in m[5] for m in map(LOCUS.match, open(dl / "ivtff" / f"{name}-n.txt", encoding="utf-8")) if m}
    return np.array([at.get(r["key"], False) for r in zl.rows])


def posthoc(texts, dl):
    gate()
    print("# T638 · Centered and right-set lines, chosen after seeing the result\n")
    zl = texts["ZL3b"]
    kind = np.array([r["type"] for r in zl.rows])
    set_in = np.isin(kind, ["Pc", "Pr", "Pt"])
    names = ("ZL3b", "IT2a", "GC2a", "FG2a")
    marks = {n: marks_of(zl, dl, n) if n != "ZL3b" else zl.mark for n in names}
    print("Loci by type and the marks each file puts on them, over ZL's loci.\n")
    print("| Type | Loci | " + " | ".join(names) + " |\n|---|---:" + "|---:" * 4 + "|")
    for k in sorted(set(kind)):
        print(f"| {k} | {(kind == k).sum()} | " + " | ".join(str((marks[n] & (kind == k)).sum()) for n in names) + " |")
    print("\nThe fixed test without starts of type Pc, Pr and Pt.\n\n" + HEAD.format("Marks and glyphs"))
    for name, t in texts.items():
        plain = np.array([r["type"] not in ("Pc", "Pr", "Pt") for r in t.rows])
        row(f"{name}, own glyphs", judge(cells(t, t.mark, t.short(t.mark), plain)))
    for name in names[1:]:
        row(f"{name}, ZL's glyphs", judge(cells(zl, marks[name], zl.short(marks[name]), ~set_in)))


def score(texts, dl):
    state = gate()
    print("# T638 · Gallows openings of marked starts by the line above\n\n## Fixed test\n\n" + HEAD.format("Reading"))
    main = {name: row(name, judge(cells(t, t.mark, t.short(t.mark)))) for name, t in texts.items()}
    calls = {r["call"] for r in main.values()}
    verdict = calls.pop() if len(calls) == 1 else "undecided"
    if verdict == "leaning" and not state["eye"]["false"] or verdict == "not leaning" and not state["eye"]["power"]:
        verdict = f"undecided (the rule alone says {verdict}; the editor who judges by eye blocks it)"
    print(f"\n**{verdict[0].upper() + verdict[1:]}.**\n\n## Sensitivity, no bearing on the verdict\n\n" + HEAD.format("Subset"))
    for name, t in texts.items():
        s = t.short(t.mark)
        for lang in "AB":
            row(f"{name}, Currier {lang}", judge(cells(t, t.mark, s, t.lang == lang)))
        for cut in (.7, .9):
            row(f"{name}, short is under {cut}", judge(cells(t, t.mark, t.short(t.mark, cut))))
        row(f"{name}, page-last lines out of the median", judge(cells(t, t.mark, t.short(t.mark, skip_last=True))))
        clear = np.ones(len(s), bool)
        clear[1:] = ~t.gap[:-1]
        row(f"{name}, no drawing gap in the line above", judge(cells(t, t.mark, s, clear)))
    zl = texts["ZL3b"]
    print("\n## Marks other files put on the same lines, read with ZL's glyphs\n\n" + HEAD.format("Marks from"))
    marks = {"ZL3b": zl.mark}
    for name in ("IT2a", "GC2a", "FG2a"):
        marks[name] = marks_of(zl, dl, name)
        row(name, judge(cells(zl, marks[name], zl.short(marks[name]))))
    print("\n| Lines one apart, ZL glyphs | Lines | Gallows opening | Under a full line | Under a full line, gallows opening |\n|---|---:|---:|---:|---:|")
    s = zl.short(zl.mark)
    use = zl.below & zl.known & (s >= 0)
    a, b = zl.mark, marks["IT2a"]
    for label, v in (("Marked in both ZL and IT2a", a & b), ("Marked in one only", a ^ b), ("Marked in neither", ~a & ~b)):
        v = v & use
        print(f"| {label} | {v.sum()} | {(v & zl.gal).sum()} ({(v & zl.gal).sum()/v.sum():.1%}) | {(v & (s == 0)).sum()} | {(v & (s == 0) & zl.gal).sum()} |")
    print("\n| Reading | Line above | Opening | Lines | Marked |\n|---|---|---|---:|---:|")
    for name, t in texts.items():
        s = t.short(t.mark)
        for code, word in ((1, "short"), (0, "full")):
            for g in (True, False):
                v = t.known & (s == code) & (t.gal == g)
                print(f"| {name} | {word} | {'gallows' if g else 'other'} | {v.sum()} | {(v & t.mark).sum()} ({(v & t.mark).sum()/v.sum():.1%}) |")


if __name__ == "__main__":
    repo, dl, stage = Path(sys.argv[1]), Path(sys.argv[4]), sys.argv[5]
    vx.setup(repo, dl)
    paths = {k: repo / "voynich_20261028/data" / f for k, f in FILES.items()}
    if stage == "controls":
        controls(paths)
    else:
        texts = {k: Text(parse(p)) for k, p in paths.items()}
        {"facts": lambda: facts(texts), "score": lambda: score(texts, dl), "posthoc": lambda: posthoc(texts, dl)}[stage]()
