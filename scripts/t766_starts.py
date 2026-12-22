"""T766. Do ring and circle starts carry the line-start glyph shares (y, t, ch)? Plan: results/t766/plan.md.

Usage: t766_starts.py REPO BIBLES SCRIPTS DL OUTDIR fixture|count|gate|score|report|plot [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. Locus parsing is T726's and T737's. Hits are T685's: a word opening on y, t or ch.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from random import Random

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t726_labels as L  # noqa: E402
import vx  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, TRIALS, BOOT, LEVEL = 766, 20, 2000, .05
HITS = 15 if MUTATE == "cut" else 16
READINGS = ("ZL3b", "IT2a")
GLYPHS = ("y", "t", "ch")
RING = ("R", "C")


def words_of(text):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
    return [x for x in t.split(".") if x]


def load(src):
    """Per locus: (page, kind, subtype, marker, paragraph start, first glyph or None, mid-line glyphs).
    The first token must be plain a-z, else the locus has no first glyph (T737). Later plain a-z tokens are mid-line words."""
    out = []
    for raw in src:
        m = L.LOCUS.match(raw)
        if not m:
            continue
        toks = words_of(m[6])
        plain = [bool(re.fullmatch(r"[a-z]+", x)) for x in toks]
        first = vx.glyphs(toks[0])[0] if toks and plain[0] else None
        mids = [vx.glyphs(x)[0] for x, ok in zip(toks[1:], plain[1:]) if ok]
        start = "<%>" in m[6] or m[3] == "@"
        out.append((m[1], m[4], m[5], m[3], start, first, mids))
    return out


def read(dl, name):
    with open(dl / "ivtff" / f"{name}-n.txt", encoding="utf-8") as f:
        return load(f)


def pages_of(loci, mid_kinds=("P", "R", "C"), ring_starts_only=False):
    """page -> dict of glyph lists: ring (first words of R and C loci), line (first words of continuing paragraph lines),
    mid (later words of mid_kinds loci), label (first words of L loci)."""
    out = defaultdict(lambda: dict(ring=[], line=[], mid=[], label=[]))
    for page, kind, _, mark, start, first, mids in loci:
        d = out[page]
        if kind in mid_kinds:
            d["mid"] += mids if MUTATE != "mid" else ([first] if first else []) + mids
        if first is None:
            continue
        if kind in RING and not (ring_starts_only and mark == "+"):
            d["ring"].append(first)
        elif kind == "P" and (not start or MUTATE == "cont"):
            d["line"].append(first)
        elif kind == "L":
            d["label"].append(first)
    return dict(out)


def counts(pg):
    return {p: {k: len(v) for k, v in d.items()} for p, d in pg.items()}


def hitset(glyph):
    return {glyph} if glyph else ({"y"} if MUTATE == "union" else set(GLYPHS))


def rows(pg, a, b, glyph=None):
    """Per page with both kinds: (hits a, n a, hits b, n b)."""
    hs = hitset(glyph)
    out = {}
    for p, d in sorted(pg.items()):
        if d[a] and d[b]:
            out[p] = (sum(g in hs for g in d[a]), len(d[a]), sum(g in hs for g in d[b]), len(d[b]))
    return out


def terms(r):
    """Mantel-Haenszel numerator and denominator per page."""
    num, den = [], []
    for ha, na, hb, nb in r.values():
        n = na + nb
        num.append(ha * (nb - hb) / n)
        den.append((na - ha) * hb / n)
    return np.array(num), np.array(den)


def mh(r):
    num, den = terms(r)
    return float(num.sum() / den.sum()) if den.sum() > 0 else None


def interval(r, seed=SEED, rng=None):
    num, den = terms(r)
    rng = rng or np.random.default_rng(seed)
    idx = rng.integers(0, len(num), (BOOT, len(num)))
    n, d = num[idx].sum(1), den[idx].sum(1)
    ok = d > 0
    if not ok.any():
        return None, None
    v = n[ok] / d[ok]
    return float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))


def stat(r, seed=SEED):
    if not r:
        return None
    lo, hi = interval(r, seed)
    ha, na, hb, nb = (sum(v[i] for v in r.values()) for i in range(4))
    return dict(pages=len(r), hits_a=ha, n_a=na, share_a=ha / na, hits_b=hb, n_b=nb, share_b=hb / nb, odds=mh(r), lo=lo, hi=hi)


def verdict(testable, mid, line):
    """mid and line are (lo, hi) intervals of the ring odds against mid-line words and against line starts."""
    if not testable:
        return "untestable"
    if mid[0] is None or mid[0] <= 1:
        return "margin-only"
    if line[0] is not None and line[0] <= 1 <= line[1]:
        return "any-start"
    return "mixed"


def plant_hits(r, ratio, rng):
    """Redraw each page's ring hits binomially at the page's mid-line share with its odds multiplied by ratio."""
    out = {}
    for p, (ha, na, hb, nb) in r.items():
        m = hb / nb
        odds = m / (1 - m) * ratio if m < 1 else None
        q = 1.0 if odds is None else odds / (1 + odds)
        out[p] = (sum(rng.random() < q for _ in range(na)), na, hb, nb)
    return out


def enough(h):
    return h >= HITS


def fixture():
    txt = """<f1r>      <! $L=A>
<f1r.1,@P0>       <%>yokal.dar.chol.qo
<f1r.2,+P0>       ydar.chol.tol
<f1r.3,+P0>       ?ody.shey.t?x.cho
<f1r.4,=P0>       chy.ol.@12;a
<f1r.5,@Lz>       [d:o]ar,sho
<f1r.6,@Ri>       yo.ky.dar<->chy
<f1r.7,@Ro>       ?ar.shol
<f1r.8,+Cc>       tol.y
<f1v>      <! $L=A>
<f1v.1,@P0>       dal.ol
<f1v.2,+P0>       chal
<f1v.3,@Cc>       ol.ol.ytal
<f1v.4,*P0>       so.y
<f2r>      <! $L=A>
<f2r.1,@Ro>       chy.o
"""
    loci = load(txt.splitlines())
    if [x[5] for x in loci] != ["y", "y", None, "ch", "d", "y", None, "t", "d", "ch", "o", "s", "ch"]:
        raise ValueError(f"first glyphs differ: {[x[5] for x in loci]}")
    pg = pages_of(loci)
    want = dict(f1r=dict(ring=["y", "t"], line=["y", "ch"], mid=list("d") + ["ch", "q", "ch", "t", "sh", "ch", "o", "k", "d", "ch", "sh", "y"], label=["d"]),
                f1v=dict(ring=["o"], line=["ch", "s"], mid=["o", "o", "y", "y"], label=[]),
                f2r=dict(ring=["ch"], line=[], mid=["o"], label=[]))
    if pg != want:
        raise ValueError(f"units differ: {pg}")
    if pages_of(loci, mid_kinds=("P",))["f1r"]["mid"] != ["d", "ch", "q", "ch", "t", "sh", "ch", "o"]:
        raise ValueError("paragraph-only mid-line words differ")
    if pages_of(loci, ring_starts_only=True)["f1r"]["ring"] != ["y"]:
        raise ValueError("starts-only ring units differ")
    r = rows(pg, "ring", "mid")
    if r != dict(f1r=(2, 2, 6, 13), f1v=(0, 1, 2, 4), f2r=(1, 1, 0, 1)):
        raise ValueError(f"ring against mid rows differ: {r}")
    if rows(pg, "ring", "line") != dict(f1r=(2, 2, 2, 2), f1v=(0, 1, 1, 2)):
        raise ValueError("ring against line rows differ")
    if rows(pg, "ring", "mid", "ch") != dict(f1r=(0, 2, 4, 13), f1v=(0, 1, 0, 4), f2r=(1, 1, 0, 1)):
        raise ValueError("single-glyph rows differ")
    if abs(mh(r) - (14 / 15 + .5) / .4) > 1e-12 or mh(rows(pg, "ring", "line")) != 0:
        raise ValueError("MH differs from hand count")
    if mh({"p": (3, 6, 3, 6)}) != 1 or mh({"p": (6, 6, 0, 6)}) is not None:
        raise ValueError("MH edge cases differ")
    r1 = {f"p{i}": (i % 4, 6, (i + 1) % 4, 9) for i in range(12)}
    a = interval(r1, 7)
    if a != interval(r1, 7) or not a[0] < mh(r1) < a[1]:
        raise ValueError(f"bootstrap interval differs: {a} {mh(r1)}")
    cases = [(False, (1.5, 3), (.8, 1.4), "untestable"), (True, (1.2, 3), (.8, 1.4), "any-start"), (True, (.9, 3), (.8, 1.4), "margin-only"), (True, (1.2, 3), (.4, .9), "mixed"),
             (True, (1.2, 3), (1.1, 1.9), "mixed"), (True, (1.0, 3), (.8, 1.4), "margin-only"), (True, (1.01, 3), (1.0, 1.4), "any-start"), (True, (1.2, 3), (.7, 1.0), "any-start"),
             (True, (None, None), (.8, 1.4), "margin-only")]
    got = [verdict(*c[:3]) for c in cases]
    if got != [c[3] for c in cases]:
        raise ValueError(f"verdict fixture differs: {got}")
    if enough(15) or not enough(16):
        raise ValueError("gate threshold differs")
    if hitset(None) != set(GLYPHS) or hitset("t") != {"t"}:
        raise ValueError("hit set differs")
    ps = [plant_hits(dict(p=(0, 400, 100, 400)), 4.0, Random(2))["p"][0] for _ in range(20)]
    if not 200 < sum(ps) / 20 < 260:
        raise ValueError(f"plant mean differs: {sum(ps) / 20}")
    if any(plant_hits(dict(p=(0, 50, 0, 40)), 9.0, Random(3))["p"][0] for _ in range(5)):
        raise ValueError("plant should keep a zero share at zero")


def run_count(dl, out):
    fixture()
    prior = json.loads((HERE.parent / "results/t737/count.json").read_text())
    res = {}
    for name in READINGS:
        loci = read(dl, name)
        ring = [x for x in loci if x[1] in RING]
        pg = pages_of(loci)
        c = counts(pg)
        tot = {k: sum(v[k] for v in c.values()) for k in ("ring", "line", "mid", "label")}
        both = {k: sum(1 for v in c.values() if v["ring"] and v[k]) for k in ("line", "mid", "label")}
        res[name] = dict(loci=len(loci), ring_loci=len(ring), ring_unreadable=sum(x[5] is None for x in ring), ring_pages=len({x[0] for x in ring}),
                         ring_types=dict(sorted(Counter(f"{x[1]}{x[2]}" for x in ring).items())), ring_plus=sum(x[3] == "+" for x in ring),
                         p_loci=sum(x[1] == "P" for x in loci), p_starts=sum(x[1] == "P" and x[4] for x in loci), p_unreadable_first=sum(x[1] == "P" and x[5] is None for x in loci),
                         units=tot, ring_pages_with=both, per_page={p: v for p, v in sorted(c.items()) if v["ring"]},
                         same_as_t737=None)
        t = prior[name]
        ok = (res[name]["ring_loci"], res[name]["ring_unreadable"], res[name]["ring_pages"], res[name]["ring_types"]) == (t["ring_loci"], t["unreadable"], t["ring_pages"], t["types"])
        res[name]["same_as_t737"] = ok
        print(name, {k: v for k, v in res[name].items() if k != "per_page"}, flush=True)
        if not ok:
            raise ValueError(f"ring counts differ from T737 in {name}: {t}")
    (out / "count.json").write_text(json.dumps(res, indent=1))


def line_odds(pg):
    return mh(rows(pg, "line", "mid"))


def run_gate(dl, out, names):
    fixture()
    glyph = next((a.split("=")[1] for a in ARGS if a.startswith("--glyph=")), None)
    tag = f"gate_{glyph}" if glyph else "gate"
    for name in names:
        pg = pages_of(read(dl, name))
        ring_pages = {p: d for p, d in pg.items() if d["ring"] and d["mid"]}
        base = rows(ring_pages, "ring", "mid", glyph)
        ratio = mh(rows(pg, "line", "mid", glyph))
        lo, hi = interval(rows(pg, "line", "mid", glyph), SEED)
        down = ratio < 1
        rng, nrng = Random(SEED), np.random.default_rng(SEED)

        def detect(r):
            lo_, hi_ = interval(r, rng=nrng)
            return hi_ is not None and hi_ < 1 if down else lo_ is not None and lo_ > 1

        plain = [detect(plant_hits(base, 1.0, rng)) for _ in range(TRIALS)]
        planted = []
        for _ in range(TRIALS):
            r = plant_hits(base, ratio, rng)
            lo_, hi_ = interval(r, rng=nrng)
            planted.append(dict(odds=mh(r), lo=lo_, hi=hi_, detected=bool(hi_ is not None and hi_ < 1 if down else lo_ is not None and lo_ > 1)))
        found = sum(t["detected"] for t in planted)
        res = dict(reading=name, glyph=glyph or "y, t or ch", ring_pages=len(base), ring_units=sum(v[1] for v in base.values()), mid_words=sum(v[3] for v in base.values()),
                   plant_odds=ratio, plant_lo=lo, plant_hi=hi, line_units=sum(len(d["line"]) for d in pg.values()), false_positives=sum(plain),
                   detected=found, testable=enough(found), trials=planted)
        (out / f"{tag}_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, {k: v for k, v in res.items() if k != "trials"}, flush=True)


VARIANTS = [("primary", dict(), None), ("mid_p_only", dict(mid_kinds=("P",)), None), ("starts_only", dict(ring_starts_only=True), None)]


def score_pg(pg):
    ring_pg = {p: d for p, d in pg.items() if d["ring"]}
    res = {}
    for key, glyph in [("any", None)] + [(g, g) for g in GLYPHS]:
        res[key] = dict(ring_mid=stat(rows(pg, "ring", "mid", glyph)), ring_line=stat(rows(pg, "ring", "line", glyph)),
                        line_mid_ring_pages=stat(rows(ring_pg, "line", "mid", glyph)), line_mid_all=stat(rows(pg, "line", "mid", glyph)),
                        label_mid=stat(rows(pg, "label", "mid", glyph)), label_line=stat(rows(pg, "label", "line", glyph)),
                        ring_label=stat(rows(pg, "ring", "label", glyph)))
    return res


def run_score(dl, out, names):
    for name in names:
        loci = read(dl, name)
        res = dict(reading=name)
        for key, kw, _ in VARIANTS:
            res[key] = score_pg(pages_of(loci, **kw))
        gate = json.loads((out / f"gate_{name}.json").read_text())
        p = res["primary"]["any"]
        mid, line = (p["ring_mid"]["lo"], p["ring_mid"]["hi"]), ((p["ring_line"]["lo"], p["ring_line"]["hi"]) if p["ring_line"] else (None, None))
        res["verdict"] = verdict(gate["testable"], mid, line)
        (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))
        a = p["ring_mid"]
        print(name, res["verdict"], f"ring {a['hits_a']}/{a['n_a']} mid {a['hits_b']}/{a['n_b']} odds {a['odds']:.2f} ({a['lo']:.2f} to {a['hi']:.2f})", flush=True)


def table(head, rows_):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows_]


COMP = [("ring_mid", "Ring starts against mid-line words"), ("ring_line", "Ring starts against continuing line starts"),
        ("line_mid_ring_pages", "Line starts against mid-line words, ring pages (premise)"), ("line_mid_all", "Line starts against mid-line words, all pages (plant)"),
        ("label_mid", "Label starts against mid-line words"), ("label_line", "Label starts against line starts"), ("ring_label", "Ring starts against label starts")]
HEAD = ["Comparison", "Pages", "Hits A", "Share A", "Hits B", "Share B", "MH odds", "Interval"]


def row(name, s):
    if not s:
        return [name, 0, "-", "-", "-", "-", "-", "-"]
    iv = f"{s['lo']:.2f} to {s['hi']:.2f}" if s["lo"] is not None else "-"
    return [name, s["pages"], f"{s['hits_a']}/{s['n_a']}", f"{s['share_a']:.1%}", f"{s['hits_b']}/{s['n_b']}", f"{s['share_b']:.1%}", f"{s['odds']:.2f}" if s["odds"] is not None else "-", iv]


def run_report(out):
    md = ["# T766: do ring and circle starts carry the line-start glyph shares?\n"]
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in READINGS}
    sc = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS}
    md.append("Verdict (ZL3b primary, gate first): **" + sc["ZL3b"]["verdict"] + "**. IT2a, scored the same way: " + sc["IT2a"]["verdict"] + ".\n")
    md.append("## Power gate: line-start odds planted in ring starts (mid-line words and counts only)\n")
    md += table(["Reading", "Ring pages", "Ring units", "Mid-line words", "Line starts", "Planted odds (interval)", "Detected of 20", "False positives of 20", "Gate"],
                [(n, g["ring_pages"], g["ring_units"], g["mid_words"], g["line_units"], f"{g['plant_odds']:.2f} ({g['plant_lo']:.2f} to {g['plant_hi']:.2f})", g["detected"], g["false_positives"],
                  "testable" if g["testable"] else "untestable") for n, g in gates.items()]) + [""]
    post = [json.loads((out / f"gate_{g}_{n}.json").read_text()) for g in GLYPHS for n in READINGS if (out / f"gate_{g}_{n}.json").exists()]
    if post:
        md.append("## Beside, post hoc: the same gate for each glyph alone (planted odds are that glyph's line-start odds; ch is detected when the interval lies below 1)\n")
        md += table(["Reading", "Glyph", "Planted odds (interval)", "Detected of 20", "False positives of 20", "Gate"],
                    [(g["reading"], g["glyph"], f"{g['plant_odds']:.2f} ({g['plant_lo']:.2f} to {g['plant_hi']:.2f})", g["detected"], g["false_positives"], "testable" if g["testable"] else "untestable") for g in post]) + [""]
    cnt = out / "count.json"
    if cnt.exists():
        c = json.loads(cnt.read_text())
        md.append("## Inventory\n")
        md += table(["Reading", "Ring loci", "Unreadable first", "Ring pages", "Ring units", "Line starts", "Mid-line words", "Label starts", "Ring pages with line starts", "Same as T737"],
                    [(n, v["ring_loci"], v["ring_unreadable"], v["ring_pages"], v["units"]["ring"], v["units"]["line"], v["units"]["mid"], v["units"]["label"], v["ring_pages_with"]["line"], v["same_as_t737"])
                     for n, v in c.items()]) + [""]
    for n in READINGS:
        for key, title in (("primary", "primary units"), ("mid_p_only", "beside: mid-line words from paragraph lines only"), ("starts_only", "beside: ring starts without + continuation loci")):
            for g in ("any",) + GLYPHS:
                md.append(f"## {n}: {title}, {'y, t or ch' if g == 'any' else g}\n")
                md += table(HEAD, [row(t, sc[n][key][g][k]) for k, t in COMP]) + [""]
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t766.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:12]))


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase, rest = ARGS[6], [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    if phase == "fixture":
        fixture()
        print("fixture ok")
    elif phase == "count":
        run_count(dl, out)
    elif phase == "gate":
        run_gate(dl, out, names)
    elif phase == "score":
        run_score(dl, out, names)
    else:
        run_report(out)
