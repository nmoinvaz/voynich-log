"""T726. Do labels listed one after another carry the opening pairs? Plan: results/t726/plan.md.

Usage: t726_labels.py REPO BIBLES SCRIPTS DL OUTDIR fixture|repro|count|gate|score|report|plot [READING,...]
READING is ZL3b or IT2a. Statistic, exchange null, plant and gate are T721's, called through t721_post.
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
import t705_break as B  # noqa: E402
import t721_post as P  # noqa: E402
import vx  # noqa: E402
from t658_screen import classify  # noqa: E402
sys.argv = ARGS

SEED = 726
P.SEED = SEED
READINGS = P.READINGS
SEVEN_NAMES = B.SEVEN_NAMES
CODES = P.CODES
PAGE = r"f\d+[rv]\d?"
HEAD = re.compile(rf"<({PAGE})>")
LOCUS = re.compile(rf"<({PAGE})\.(\d+[a-z]?),([@+*=~&]?)([A-Z])(\w)>\s*(.*)")


def first_class(text):
    """Class of the first glyph of the first word, or None if the first token is not plain a-z."""
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
    toks = [x for x in t.split(".") if x]
    if not toks or not re.fullmatch(r"[a-z]+", toks[0]):
        return None
    return classify(vx.glyphs(toks[0])[0])


def load_loci(src):
    """Every locus in file order: (page, id, marker, kind, subtype, first class or None)."""
    out = []
    for raw in src:
        m = LOCUS.match(raw)
        if m:
            out.append((m[1], m[2], m[3], m[4], m[5], first_class(m[6])))
    return out


def label_pairs(loci, skip=False, same_type=True):
    """(page, upper class, lower class, type) for label loci adjacent in the locus list with the same type.
    skip: non-label loci between them are ignored. A label without a first class breaks the chain."""
    out, prev = [], None
    for page, _, _, kind, sub, cls in loci:
        if kind != "L":
            if not skip:
                prev = None
            continue
        if cls is None:
            prev = None
            continue
        if prev and prev[0] == page and (prev[2] == sub or not same_type):
            out.append((page, prev[1], cls, f"L{sub}" if prev[2] == sub else "L*"))
        prev = (page, cls, sub)
    return out


def label_above(loci):
    """(page, class of the nearest earlier paragraph line's first word, label class) for each label with a readable first word."""
    out, para, page_of = [], None, None
    for page, _, _, kind, sub, cls in loci:
        if page != page_of:
            para, page_of = None, page
        if kind == "P":
            para = cls
        elif kind == "L" and cls is not None and para is not None:
            out.append((page, para, cls))
    return out


def label_counts(loci):
    lab = [x for x in loci if x[3] == "L"]
    return dict(loci=len(loci), labels=len(lab), label_pages=len({x[0] for x in lab}), unreadable=sum(x[5] is None for x in lab),
                types=dict(sorted(Counter(f"L{x[4]}" for x in lab).items())))


def read_loci(dl, name):
    with open(dl / "ivtff" / f"{name}-n.txt", encoding="utf-8") as f:
        return load_loci(f)


def to_rows(pairs):
    return [(p[0], p[1], p[2]) for p in pairs]


def verdict(testable, p, hi, ref):
    if not testable:
        return "untestable"
    if p < P.LEVEL:
        return "labels carry it"
    if hi < ref:
        return "labels do not"
    return "mixed"


def fixture():
    P.fixture()
    c = classify
    txt = """<f1r>      <! $L=A>
<f1r.1,@P0>       <%>qokal.dar
<f1r.2,+P0>       ydar.chol
<f1r.3,@Lz>       [d:o]ar,sho
<f1r.4,&Lz>       ?ody
<f1r.5,&Lz>       yo.ky
<f1r.6,&Lz>       oka<->l
<f1r.7,&Ls>       qol
<f1r.8,@Ro>       odaiin
<f1r.9,&Ls>       cthy
<f1r.10,&Ls>      soey
<f1r.11,@Ls>      @130;ar
<f1r.12,&Ls>      dar
<f1v>      <! $L=A>
<f1v.1,&Ls>       dal
<f1v.2,&Ls>       ol
<f1v.3,@Pb>       chol.dar
<f1v.4,&Lx>       <!x>y
"""
    L = load_loci(txt.splitlines())
    if [x[5] for x in L if x[3] == "L"] != [c("d"), None, c("y"), c("o"), c("q"), c("t"), c("s"), None, c("d"), c("d"), c("o"), c("y")]:
        raise ValueError("first classes differ")
    got = label_pairs(L)
    if got != [("f1r", c("y"), c("o"), "Lz"), ("f1r", c("t"), c("s"), "Ls"), ("f1v", c("d"), c("o"), "Ls")]:
        raise ValueError(f"label pair fixture differs: {got}")
    skipped = label_pairs(L, skip=True)
    if skipped != [("f1r", c("y"), c("o"), "Lz"), ("f1r", c("q"), c("t"), "Ls"), ("f1r", c("t"), c("s"), "Ls"), ("f1v", c("d"), c("o"), "Ls")]:
        raise ValueError(f"skip fixture differs: {skipped}")
    anyt = label_pairs(L, same_type=False)
    if anyt != [("f1r", c("y"), c("o"), "Lz"), ("f1r", c("o"), c("q"), "L*"), ("f1r", c("t"), c("s"), "Ls"), ("f1v", c("d"), c("o"), "Ls")]:
        raise ValueError(f"any-type fixture differs: {anyt}")
    ab = label_above(L)
    if ab[:2] != [("f1r", c("y"), c("d")), ("f1r", c("y"), c("y"))] or ab[-1] != ("f1v", c("ch"), c("y")) or sum(p[0] == "f1v" for p in ab) != 1:
        raise ValueError(f"label-above fixture differs: {ab}")
    cases = [(False, .001, 1, 1), (True, .01, 3, 1), (True, .5, .9, 1), (True, .5, 1, 1), (True, .5, 1.2, 1), (True, .05, .9, 1), (True, .049, 1.5, 1)]
    got = [verdict(*x) for x in cases]
    if got != ["untestable", "labels carry it", "labels do not", "mixed", "mixed", "labels do not", "labels carry it"]:
        raise ValueError(f"verdict fixture differs: {got}")
    if P.enough(15) or not P.enough(16):
        raise ValueError("gate threshold differs")


def reference(dl, name, pages):
    """T343's line-opener pairs on the pages that have label pairs, and on every page."""
    L = P.lines(dl / "ivtff" / f"{name}-n.txt")
    _, _, margin = P.rows_of(L)
    return [r for r in margin if r[0] in pages], margin


def rows_for(dl, name, **kw):
    return to_rows(label_pairs(read_loci(dl, name), **kw))


def stat(rows, seed=SEED):
    by = B.strata(rows)
    null = B.null_of(by, Random(seed))
    o, e = B.total(by), sum(B.expected(by))
    lo, hi = P.bootstrap(by, seed)
    tab = P.pair_tab(by, B.SEVEN)
    same = P.pair_tab(by, [(c, c) for c in CODES])
    return dict(n=sum(len(a) for a, _ in by.values()), pages=len(by), total=o, expected=e, oe=o / e if e else None, p=B.T.tail(null, o), lo=lo, hi=hi,
                counts=[t[0] for t in tab], exp_by_pair=[t[1] for t in tab], same=[(c, *t) for c, t in zip(CODES, same)])


def run_repro(dl, out):
    fixture()
    L = P.lines(dl / "ivtff" / "ZL3b-n.txt")
    post, _, _ = P.rows_of(L)
    by = B.strata(post)
    o, e = B.total(by), sum(B.expected(by))
    prior = json.loads((HERE.parent / "results/t721/score_ZL3b.json").read_text())["post"]
    ok = (o, round(e, 1), len(post)) == (49, 31.4, 452) and o == prior["total"] and abs(e - prior["expected"]) < 1e-9
    (out / "repro.log").write_text(f"T721 ZL3b post-stem through t726 code: total {o}, expected {e:.4f}, pairs {len(post)}; prior {prior['total']} / {prior['expected']:.4f}; "
                                   f"{'identical' if ok else 'DIFFERS'}\n")
    print((out / "repro.log").read_text())
    if not ok:
        raise SystemExit("reproduction differs")


def run_count(dl, out, names):
    res = {}
    for name in names:
        loci = read_loci(dl, name)
        c = label_counts(loci)
        pr = label_pairs(loci)
        pages = {p[0] for p in pr}
        c.update(pairs=len(pr), pair_pages=len(pages), pairs_by_type=dict(sorted(Counter(p[3] for p in pr).items())),
                 pages_by_type={t: len({p[0] for p in pr if p[3] == t}) for t in sorted({p[3] for p in pr})},
                 skip_pairs=len(label_pairs(loci, skip=True)), any_pairs=len(label_pairs(loci, same_type=False)), above=len(label_above(loci)),
                 above_pages=len({x[0] for x in label_above(loci)}),
                 markers=dict(sorted(Counter(x[2] for x in loci if x[3] == "L").items())))
        ref, allm = reference(dl, name, pages)
        c.update(ref_pairs=len(ref), ref_pages=len({r[0] for r in ref}), all_opener_pairs=len(allm))
        res[name] = c
        print(name, json.dumps(c))
    (out / "count.json").write_text(json.dumps(res, indent=1))


def run_gate(dl, out, names):
    P.reading_rows = lambda d, n: (rows_for(d, n), None, reference(d, n, {r[0] for r in rows_for(d, n)})[0], None)
    P.run_gate(dl, out, names)


def run_score(dl, out, names):
    for name in names:
        gate = json.loads((out / f"gate_{name}.json").read_text())
        loci = read_loci(dl, name)
        prim = to_rows(label_pairs(loci))
        if len(prim) != gate["pairs"]:
            raise ValueError("label pairs differ from the gate's")
        ref, allm = reference(dl, name, {r[0] for r in prim})
        res = dict(reading=name, gate_testable=gate["testable"], label=stat(prim), ref=stat(ref), ref_all=stat(allm),
                   post=stat(P.rows_of(P.lines(dl / "ivtff" / f"{name}-n.txt"))[0]), above=stat(to_rows(label_above(loci))),
                   skip=stat(to_rows(label_pairs(loci, skip=True))), anytype=stat(to_rows(label_pairs(loci, same_type=False))))
        bt = [((p[0], p[3]), p[1], p[2]) for p in label_pairs(loci)]
        res["bytype"] = stat(bt)
        use_all = res["ref"]["n"] < 100 or res["ref"]["expected"] < 10
        res["ref_used"] = "all pages" if use_all else "label pages"
        refoe = (res["ref_all"] if use_all else res["ref"])["oe"]
        res["verdict"] = verdict(gate["testable"], res["label"]["p"], res["label"]["hi"], refoe)
        (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))
        s = res["label"]
        print(name, res["verdict"], s["total"], round(s["expected"], 1), s["p"], flush=True)


def chain_null(loci, rng, draws=P.DRAWS):
    """Exploratory: permute the label classes inside each page's chains of adjacent same-type labels, then recount the seven-pair total."""
    chains, prev = [], None
    for page, _, _, kind, sub, cls in loci:
        ok = kind == "L" and cls is not None
        if ok and prev and prev[0] == page and prev[1] == sub:
            chains[-1][2].append(cls)
        elif ok:
            chains.append((page, sub, [cls]))
        prev = (page, sub) if ok else None
    chains = [c for c in chains if len(c[2]) > 1]
    pages = defaultdict(list)
    for i, c in enumerate(chains):
        pages[c[0]].append(i)

    def tot(ch):
        return sum((a, b) in B.SEVEN_SET for c in ch for a, b in zip(c, c[1:]))

    obs = tot([c[2] for c in chains])
    null = []
    for _ in range(draws):
        new = [None] * len(chains)
        for idx in pages.values():
            flat = [x for i in idx for x in chains[i][2]]
            rng.shuffle(flat)
            k = 0
            for i in idx:
                n = len(chains[i][2])
                new[i] = flat[k:k + n]
                k += n
        null.append(tot(new))
    return obs, sum(null) / draws, B.T.tail(null, obs)


def run_explore(dl, out, names):
    for name in names:
        loci = read_loci(dl, name)
        obs, mean, p = chain_null(loci, Random(SEED))
        by_type = {}
        pr = label_pairs(loci)
        for t in sorted({x[3] for x in pr}):
            rows = [(x[0], x[1], x[2]) for x in pr if x[3] == t]
            if len(rows) >= 20:
                s = stat(rows)
                by_type[t] = {k: s[k] for k in ("n", "pages", "total", "expected", "oe", "lo", "hi", "p")}
        res = dict(reading=name, chain=dict(total=obs, null_mean=mean, p=p), by_type=by_type)
        (out / f"explore_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, json.dumps(res), flush=True)


def chain_rows(loci, rng):
    """Pair rows after permuting the label classes inside each page's chains (the same permutation as chain_null)."""
    chains, prev = [], None
    for page, _, _, kind, sub, cls in loci:
        ok = kind == "L" and cls is not None
        if ok and prev and prev[0] == page and prev[1] == sub:
            chains[-1][2].append(cls)
        elif ok:
            chains.append((page, sub, [cls]))
        prev = (page, sub) if ok else None
    chains = [c for c in chains if len(c[2]) > 1]
    pages = defaultdict(list)
    for i, c in enumerate(chains):
        pages[c[0]].append(i)
    rows = []
    for page, idx in pages.items():
        flat = [x for i in idx for x in chains[i][2]]
        rng.shuffle(flat)
        k = 0
        for i in idx:
            n = len(chains[i][2])
            seq = flat[k:k + n]
            k += n
            rows += [(page, a, b) for a, b in zip(seq, seq[1:])]
    return rows


def run_calib(dl, out, names, sets=200, draws=1000):
    """Exploratory: how often the exchange test at p < .05 fires when the label order inside chains is random."""
    B.DRAWS = draws
    for name in names:
        loci = read_loci(dl, name)
        rng = Random(SEED)
        hits, ratios = 0, []
        for _ in range(sets):
            by = B.strata(chain_rows(loci, rng))
            null = B.null_of(by, rng)
            o, e = B.total(by), sum(B.expected(by))
            hits += B.T.tail(null, o) < P.LEVEL
            ratios.append(o / e)
        res = dict(reading=name, sets=sets, draws=draws, fired=hits, mean_oe=sum(ratios) / sets)
        (out / f"calib_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, res, flush=True)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def fmt(s):
    oe = f"{s['oe']:.2f}" if s["oe"] is not None else "-"
    return [s["n"], s["pages"], s["total"], f"{s['expected']:.1f}", oe, f"{s['lo']:.2f} to {s['hi']:.2f}", f"{s['p']:.4f}"]


def run_report(out):
    md = ["# T726: do labels listed one after another carry the opening pairs?\n",
          "ZL's locus order is the transcriber's order, not a measured position on the page. A pair is two labels listed one after another; "
          "the tables make no claim that one label stands above another.\n"]
    names = [n for n in READINGS if (out / f"gate_{n}.json").exists()]
    sc = {n: json.loads((out / f"score_{n}.json").read_text()) for n in names if (out / f"score_{n}.json").exists()}
    if (out / "repro.log").exists():
        md += ["Reproduction: " + (out / "repro.log").read_text().strip() + "\n"]
    cnt = json.loads((out / "count.json").read_text()) if (out / "count.json").exists() else {}
    if cnt:
        md.append("## Units (before the gate)\n")
        md += table(["Reading", "Loci", "Label loci", "Label pages", "Unreadable first word", "Pairs (same type, adjacent)", "Pages with pairs", "Opener pairs on those pages",
                     "Label-above units", "Pages"],
                    [(n, c["loci"], c["labels"], c["label_pages"], c["unreadable"], c["pairs"], c["pair_pages"], c["ref_pairs"], c["above"], c["above_pages"])
                     for n, c in cnt.items()]) + [""]
        for n, c in cnt.items():
            md.append(f"{n} pairs by type: " + ", ".join(f"{t} {k} ({c['pages_by_type'][t]} pages)" for t, k in c["pairs_by_type"].items())
                      + f". Label loci by type: " + ", ".join(f"{t} {k}" for t, k in c["types"].items()) + f". Markers: {c['markers']}.\n")
    if "ZL3b" in sc:
        s = sc["ZL3b"]
        p = s["label"]
        md.append(f"ZL3b verdict: **{s['verdict']}**. Label pairs: {p['total']} of the seven pairs in {p['n']} pairs on {p['pages']} pages against {p['expected']:.1f} expected "
                  f"(O/E {p['oe']:.2f}, interval {p['lo']:.2f} to {p['hi']:.2f}, p {p['p']:.4f}). Reference used: openers on {s['ref_used']} "
                  f"(O/E {(s['ref_all'] if s['ref_used'] == 'all pages' else s['ref'])['oe']:.2f}).\n")
    md.append("## Power gate (exchanged data only)\n")
    md += table(["Reading", "Pairs", "Pages", "Exact E", "Null sd", "Cut (p < .05)", "Planted total", "Completed", "Detected of 20", "False of 20", "Gate"],
                [(n, g["pairs"], g["pages"], f"{g['expected']:.2f}", f"{g['null_sd']:.2f}", g["cut"], g["target"], g["completed"], g["detected"], g["false"],
                  "testable" if g["testable"] else "untestable") for n in names for g in [json.loads((out / f"gate_{n}.json").read_text())]])
    md.append("")
    names7 = [f"{a}>{b}" for a, b in SEVEN_NAMES]
    heads = ["Units", "Pairs", "Pages", "Total O", "Total E", "O/E", "Interval", "p"]
    for n, s in sc.items():
        md.append(f"## {n}: observed (verdict **{s['verdict']}**)\n")
        rows = [("Consecutive same-type labels (primary)", "label"), ("Paragraph openers, pages with label pairs (reference)", "ref"),
                ("Paragraph openers, all pages", "ref_all"), ("Post-stem words, T721 (reference)", "post"),
                ("Label under nearest paragraph line above (beside)", "above")]
        md += table(heads, [(lab, *fmt(s[k])) for lab, k in rows]) + [""]
        md.append(f"### {n}: exploratory variants of the label units\n")
        md += table(heads, [(lab, *fmt(s[k])) for lab, k in (("Strata of page and type", "bytype"), ("Same type, other loci skipped", "skip"),
                                                             ("Any two adjacent labels", "anytype"))]) + [""]
        md.append(f"### {n}: O/E per pair (descriptive)\n")
        md += table(["Units", *names7], [(lab, *((f"{o}/{e:.1f} = {o / e:.2f}" if e else f"{o}/0") for o, e in zip(s[k]["counts"], s[k]["exp_by_pair"])))
                                          for lab, k in (("Labels", "label"), ("Openers, label pages", "ref"), ("Post-stem", "post"), ("Label under paragraph line", "above"))]) + [""]
        md.append(f"### {n}: same-glyph pairs\n")
        md += table(["Class", "Label O", "Label E", "Label O/E", "Opener O", "Opener E", "Opener O/E (label pages)", "Opener O/E (all pages)"],
                    [(c, o, f"{e:.1f}", f"{o / e:.2f}" if e >= 1 else "-", o2, f"{e2:.1f}", f"{o2 / e2:.2f}" if e2 >= 1 else "-", f"{o3 / e3:.2f}" if e3 >= 1 else "-")
                     for (c, o, e), (_, o2, e2), (_, o3, e3) in zip(s["label"]["same"], s["ref"]["same"], s["ref_all"]["same"])]) + [""]
    for n in names:
        if (out / f"explore_{n}.json").exists():
            e = json.loads((out / f"explore_{n}.json").read_text())
            c = e["chain"]
            md.append(f"## {n}: exploratory, chains and types\n")
            md.append(f"Label classes permuted inside each page's chains of adjacent same-type labels (10,000 draws, Random(726)): total {c['total']} against mean {c['null_mean']:.1f}, p {c['p']:.4f}.\n")
            md += table(["Type", "Pairs", "Pages", "Total O", "Total E", "O/E", "Interval", "p"],
                        [(t, *fmt(v)) for t, v in e["by_type"].items()]) + [""]
    for n in names:
        if (out / f"calib_{n}.json").exists():
            c = json.loads((out / f"calib_{n}.json").read_text())
            md.append(f"{n} calibration (exploratory): with the label order inside chains made random, the exchange test at p < .05 fired in {c['fired']} of {c['sets']} "
                      f"permuted sets ({c['draws']}-draw nulls); mean O/E {c['mean_oe']:.2f} (a calibrated test fires about {c['sets'] // 20}, mean O/E near 1).\n")
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t726.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def run_plot(out, svg_path):
    from data_graphs import GRID, INK, INK_SOFT, SERIES, Svg, axes, caption, footnote, host_specs, marker  # noqa: E402
    s = json.loads((out / "score_ZL3b.json").read_text())
    items = [("Labels, same type, consecutive", s["label"], SERIES[0]), ("Labels under nearest paragraph line", s["above"], SERIES[3]),
             ("Post-stem words (T721)", s["post"], SERIES[1]), ("Paragraph openers, label pages", s["ref"], SERIES[2]),
             ("Paragraph openers, all pages", s["ref_all"], SERIES[-1])]
    svg = Svg(900)
    top = caption(svg, 16, 22, "Consecutive labels against the opening pairs: observed over expected, ZL3b",
                  "Seven-pair total over expectation under within-page exchange of the lower word. Bars: 95% page-bootstrap interval. 1 = no pairing.")
    x0, y0, pw, ph = 390, top + 20, 470, 40 * len(items) + 20
    xm, _ = axes(svg, x0, y0, pw, ph, (0, 2.5), (0, 1), "observed / expected seven-pair total", "unit sets", xfmt=lambda v: f"{v:g}", yfmt=lambda v: "")
    svg.line(xm(1), y0, xm(1), y0 + ph, INK_SOFT, 2)
    for i, (lab, d, col) in enumerate(items):
        y = y0 + 30 + 40 * i
        svg.text(x0 - 32, y + 4, f"{lab} ({d['total']}/{d['expected']:.0f}, n {d['n']})", size=11, fill=INK, anchor="end")
        if d["oe"] is None:
            continue
        svg.line(xm(d["lo"]), y, xm(d["hi"]), y, col, 3)
        for e in (d["lo"], d["hi"]):
            svg.line(xm(e), y - 5, xm(e), y + 5, col, 2)
        marker(svg, "circle", xm(d["oe"]), y, col, f"{lab}: O/E {d['oe']:.2f}, interval {d['lo']:.2f} to {d['hi']:.2f}, p {d['p']:.4f}")
        svg.text(xm(d["hi"]) + 8, y + 4, f"{d['oe']:.2f}", size=11, fill=INK)
    height = footnote(svg, ["ZL3b-n.txt", "t726_labels.py", "t721_post.py"], host_specs(), [], y0 + ph + 50)
    Path(svg_path).write_text(svg.finish(height))
    print(svg_path)


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase, rest = ARGS[6], [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    if phase == "fixture":
        fixture()
        print("fixture ok")
    elif phase == "repro":
        run_repro(dl, out)
    elif phase == "count":
        run_count(dl, out, names)
    elif phase == "gate":
        run_gate(dl, out, names)
    elif phase == "score":
        run_score(dl, out, names)
    elif phase == "explore":
        run_explore(dl, out, names)
    elif phase == "calib":
        run_calib(dl, out, names)
    elif phase == "plot":
        run_plot(out, out / "t726.svg")
    else:
        run_report(out)
