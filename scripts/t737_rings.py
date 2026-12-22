"""T737. Do the starts of ring and circle texts carry the opening pairs? Plan: results/t737/plan.md.

Usage: t737_rings.py REPO BIBLES SCRIPTS DL OUTDIR fixture|repro|count|gate|score|report|plot [READING,...]
READING is ZL3b or IT2a. Statistic, exchange null, plant and gate are T721's, called through t721_post. Locus parsing is T726's.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t705_break as B  # noqa: E402
import t721_post as P  # noqa: E402
import t726_labels as L  # noqa: E402
from t658_screen import classify  # noqa: E402
sys.argv = ARGS

SEED = 737
P.SEED = SEED
READINGS = P.READINGS
SEVEN_NAMES = B.SEVEN_NAMES
CODES = P.CODES
RING = ("R", "C")


def units(loci, adjacent=False, same_type=False, starts_only=False):
    """Chains of ring and circle loci per page: list of (page, [(type, class), ...]).
    A ring or circle locus without a readable first word breaks the chain. Other loci (L, P) are skipped, or break it if adjacent.
    starts_only drops loci with the + marker (continuation lines) without breaking. same_type chains only equal types."""
    chains, cur, page_of = [], None, None
    for page, _, mark, kind, sub, cls in loci:
        if page != page_of:
            cur, page_of = None, page
        if kind not in RING:
            if adjacent:
                cur = None
            continue
        if starts_only and mark == "+":
            continue
        typ = f"{kind}{sub}"
        if cls is None:
            cur = None
            continue
        if cur is not None and (not same_type or cur[1][-1][0] == typ):
            cur[1].append((typ, cls))
        else:
            cur = (page, [(typ, cls)])
            chains.append(cur)
    return chains


def pairs_of(chains, only_multi=True):
    return [(pg, a[1], b[1]) for pg, ch in chains for a, b in zip(ch, ch[1:])]


def ring_rows(loci, **kw):
    return pairs_of(units(loci, **kw))


def type_pairs(chains):
    return dict(sorted(Counter(f"{a[0]}>{b[0]}" for _, ch in chains for a, b in zip(ch, ch[1:])).items()))


def chain_null(chains, rng, draws=P.DRAWS, pooled=True):
    """Permute the classes inside each page's chains (pooled across the page's chains, lengths kept; or strictly inside each chain),
    recount the seven-pair total over adjacent pairs inside chains."""
    ch = [(pg, [c for _, c in cl]) for pg, cl in chains if len(cl) > 1]
    pages = defaultdict(list)
    for i, c in enumerate(ch):
        pages[c[0]].append(i)

    def tot(seqs):
        return sum((a, b) in B.SEVEN_SET for s in seqs for a, b in zip(s, s[1:]))

    obs = tot([c[1] for c in ch])
    null = []
    for _ in range(draws):
        new = [None] * len(ch)
        for idx in pages.values():
            if pooled:
                flat = [x for i in idx for x in ch[i][1]]
                rng.shuffle(flat)
                k = 0
                for i in idx:
                    n = len(ch[i][1])
                    new[i] = flat[k:k + n]
                    k += n
            else:
                for i in idx:
                    s = list(ch[i][1])
                    rng.shuffle(s)
                    new[i] = s
        null.append(tot(new))
    return dict(total=obs, null_mean=sum(null) / draws, null_sd=(sum((x - sum(null) / draws) ** 2 for x in null) / draws) ** .5, p=B.T.tail(null, obs))


def verdict(testable, p_ex, p_ch):
    if not testable:
        return "untestable"
    if p_ex < P.LEVEL and p_ch < P.LEVEL:
        return "rings carry it"
    if p_ex >= P.LEVEL and p_ch >= P.LEVEL:
        return "rings do not"
    return "mixed"


def fixture():
    P.fixture()
    c = classify
    txt = """<f1r>      <! $L=A>
<f1r.1,@P0>       <%>qokal.dar
<f1r.2,@Cc>       <!10:30>yar.chol
<f1r.3,+Cc>       oka.l
<f1r.4,@Lz>       dar
<f1r.5,@Ri>       [d:o]ar,sho
<f1r.6,@Ri>       ?ody
<f1r.7,@Ro>       qol
<f1r.8,@Ro>       cthy
<f1r.9,@Pb>       soey
<f1r.10,@Ro>      shal
<f1v>      <! $L=A>
<f1v.1,@Ro>       dal
<f1v.2,@Ro>       ol
<f1v.3,@Pb>       chol.dar
<f1v.4,@Cc>       yo
"""
    loci = L.load_loci(txt.splitlines())
    ch = units(loci)
    exp = [("f1r", [("Cc", c("y")), ("Cc", c("o")), ("Ri", c("d"))]), ("f1r", [("Ro", c("q")), ("Ro", c("t")), ("Ro", c("sh"))]), ("f1v", [("Ro", c("d")), ("Ro", c("o")), ("Cc", c("y"))])]
    if ch != exp:
        raise ValueError(f"chain fixture differs: {ch}")
    if ring_rows(loci) != [("f1r", c("y"), c("o")), ("f1r", c("o"), c("d")), ("f1r", c("q"), c("t")), ("f1r", c("t"), c("sh")), ("f1v", c("d"), c("o")), ("f1v", c("o"), c("y"))]:
        raise ValueError("pair fixture differs")
    adj = units(loci, adjacent=True)
    if [(p, [x[1] for x in cl]) for p, cl in adj] != [("f1r", [c("y"), c("o")]), ("f1r", [c("d")]), ("f1r", [c("q"), c("t")]), ("f1r", [c("sh")]), ("f1v", [c("d"), c("o")]), ("f1v", [c("y")])]:
        raise ValueError(f"adjacent fixture differs: {adj}")
    st = units(loci, starts_only=True)
    if [x[1] for x in st[0][1]] != [c("y"), c("d")]:
        raise ValueError("starts-only fixture differs")
    same = units(loci, same_type=True)
    if [(p, [x[0] for x in cl]) for p, cl in same] != [("f1r", ["Cc", "Cc"]), ("f1r", ["Ri"]), ("f1r", ["Ro", "Ro", "Ro"]), ("f1v", ["Ro", "Ro"]), ("f1v", ["Cc"])]:
        raise ValueError(f"same-type fixture differs: {same}")
    if type_pairs(ch) != {"Cc>Cc": 1, "Cc>Ri": 1, "Ro>Cc": 1, "Ro>Ro": 3}:
        raise ValueError(f"type-pair fixture differs: {type_pairs(ch)}")
    seq = [("p", [("Ro", c(x)) for x in ("y", "o", "d", "q", "ch", "y")]), ("p", [("Ro", c(x)) for x in ("y", "q")]), ("q", [("Ro", c(x)) for x in ("o", "q")])]
    r = Random(1)
    res = chain_null(seq, r, draws=50)
    if res["total"] != 4 or not 0 <= res["null_mean"] <= 6:
        raise ValueError(f"chain null fixture differs: {res}")
    r1 = chain_null(seq, Random(1), draws=50, pooled=False)
    if r1["total"] != 4:
        raise ValueError("strict chain null observed total differs")
    cases = [(False, .001, .001), (True, .01, .04), (True, .5, .5), (True, .01, .5), (True, .5, .01), (True, .05, .05), (True, .049, .049)]
    got = [verdict(*x) for x in cases]
    if got != ["untestable", "rings carry it", "rings do not", "mixed", "mixed", "rings do not", "rings carry it"]:
        raise ValueError(f"verdict fixture differs: {got}")
    if P.enough(15) or not P.enough(16):
        raise ValueError("gate threshold differs")


def read_loci(dl, name):
    return L.read_loci(dl, name)


def stat(rows, seed=SEED):
    by = B.strata(rows)
    if not by:
        return None
    null = B.null_of(by, Random(seed))
    o, e = B.total(by), sum(B.expected(by))
    lo, hi = P.bootstrap(by, seed)
    tab = P.pair_tab(by, B.SEVEN)
    same = P.pair_tab(by, [(c, c) for c in CODES])
    return dict(n=sum(len(a) for a, _ in by.values()), pages=len(by), total=o, expected=e, oe=o / e if e else None, p=B.T.tail(null, o), lo=lo, hi=hi,
                counts=[t[0] for t in tab], exp_by_pair=[t[1] for t in tab], same=[(c, *t) for c, t in zip(CODES, same)])


def run_repro(dl, out):
    fixture()
    lines = P.lines(dl / "ivtff" / "ZL3b-n.txt")
    post, _, _ = P.rows_of(lines)
    by = B.strata(post)
    o, e = B.total(by), sum(B.expected(by))
    prior = json.loads((HERE.parent / "results/t721/score_ZL3b.json").read_text())["post"]
    ok1 = (o, round(e, 1), len(post)) == (49, 31.4, 452) and o == prior["total"] and abs(e - prior["expected"]) < 1e-9
    lab = L.rows_for(dl, "ZL3b")
    lb = B.strata(lab)
    o2, e2 = B.total(lb), sum(B.expected(lb))
    prior2 = json.loads((HERE.parent / "results/t726/score_ZL3b.json").read_text())["label"]
    ok2 = (o2, round(e2, 1)) == (39, 31.7) and o2 == prior2["total"] and abs(e2 - prior2["expected"]) < 1e-9 and len(lab) == prior2["n"]
    txt = (f"T721 ZL3b post-stem through t737 code: total {o}, expected {e:.4f}, pairs {len(post)}; prior {prior['total']} / {prior['expected']:.4f}; "
           f"{'identical' if ok1 else 'DIFFERS'}\n"
           f"T726 ZL3b labels through t737 code: total {o2}, expected {e2:.4f}, pairs {len(lab)}; prior {prior2['total']} / {prior2['expected']:.4f}; "
           f"{'identical' if ok2 else 'DIFFERS'}\n")
    (out / "repro.log").write_text(txt)
    print(txt)
    if not (ok1 and ok2):
        raise SystemExit("reproduction differs")


def run_count(dl, out, names):
    res = {}
    for name in names:
        loci = read_loci(dl, name)
        rl = [x for x in loci if x[3] in RING]
        ch = units(loci)
        pr = pairs_of(ch)
        pages_all = defaultdict(Counter)
        for x in rl:
            pages_all[x[0]][f"{x[3]}{x[4]}"] += 1
        c = dict(loci=len(loci), ring_loci=len(rl), ring_pages=len(pages_all), unreadable=sum(x[5] is None for x in rl),
                 types=dict(sorted(Counter(f"{x[3]}{x[4]}" for x in rl).items())),
                 unreadable_by_type=dict(sorted(Counter(f"{x[3]}{x[4]}" for x in rl if x[5] is None).items())),
                 markers=dict(sorted(Counter(x[2] for x in rl).items())),
                 radius_loci=sum(x[3] == "R" and x[4] not in "io" for x in loci),
                 chains=len(ch), multi_chains=sum(len(cl) > 1 for _, cl in ch), pairs=len(pr), pair_pages=len({p[0] for p in pr}),
                 type_pairs=type_pairs(ch),
                 per_page={pg: dict(cnt) for pg, cnt in sorted(pages_all.items())},
                 pairs_per_page=dict(sorted(Counter(p[0] for p in pr).items())),
                 adjacent_pairs=len(ring_rows(loci, adjacent=True)), same_type_pairs=len(ring_rows(loci, same_type=True)),
                 starts_only_pairs=len(ring_rows(loci, starts_only=True)))
        ref = P.rows_of(P.lines(dl / "ivtff" / f"{name}-n.txt"))[2]
        pg = {p[0] for p in pr}
        c.update(ref_pairs=len([r for r in ref if r[0] in pg]), all_opener_pairs=len(ref))
        res[name] = c
        print(name, json.dumps({k: v for k, v in c.items() if k not in ("per_page", "pairs_per_page")}))
    (out / "count.json").write_text(json.dumps(res, indent=1))


def run_gate(dl, out, names):
    def rr(d, n):
        rows = ring_rows(read_loci(d, n))
        ref = P.rows_of(P.lines(d / "ivtff" / f"{n}-n.txt"))[2]
        return rows, None, [r for r in ref if r[0] in {x[0] for x in rows}], None
    P.reading_rows = rr
    P.run_gate(dl, out, names)


def run_score(dl, out, names):
    for name in names:
        gate = json.loads((out / f"gate_{name}.json").read_text())
        loci = read_loci(dl, name)
        ch = units(loci)
        prim = pairs_of(ch)
        if len(prim) != gate["pairs"]:
            raise ValueError("ring pairs differ from the gate's")
        ref = P.rows_of(P.lines(dl / "ivtff" / f"{name}-n.txt"))[2]
        pages = {r[0] for r in prim}
        res = dict(reading=name, gate_testable=gate["testable"], ring=stat(prim), ref=stat([r for r in ref if r[0] in pages]), ref_all=stat(ref),
                   post=stat(P.rows_of(P.lines(dl / "ivtff" / f"{name}-n.txt"))[0]), label=stat(L.rows_for(dl, name)))
        for key, kw in (("adjacent", dict(adjacent=True)), ("same_type", dict(same_type=True)), ("starts_only", dict(starts_only=True))):
            res[key] = stat(ring_rows(loci, **kw))
        res["chain"] = chain_null(ch, Random(SEED))
        res["chain_strict"] = chain_null(ch, Random(SEED), pooled=False)
        res["chain_variants"] = {}
        for key, kw in (("adjacent", dict(adjacent=True)), ("same_type", dict(same_type=True)), ("starts_only", dict(starts_only=True))):
            res["chain_variants"][key] = chain_null(units(loci, **kw), Random(SEED))
        r = res["ring"]
        res["verdict"] = verdict(gate["testable"], r["p"], res["chain"]["p"])
        (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, res["verdict"], r["total"], round(r["expected"], 1), r["p"], res["chain"], flush=True)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def fmt(s):
    if s is None:
        return ["0", "0", "-", "-", "-", "-", "-"]
    oe = f"{s['oe']:.2f}" if s["oe"] is not None else "-"
    return [s["n"], s["pages"], s["total"], f"{s['expected']:.1f}", oe, f"{s['lo']:.2f} to {s['hi']:.2f}", f"{s['p']:.4f}"]


def run_report(out):
    md = ["# T737: do the starts of ring and circle texts carry the opening pairs?\n",
          "ZL's locus order is the transcriber's order, not a measured position on the page. A pair is two ring or circle loci listed one after another; "
          "the tables make no claim that one ring stands inside, outside or above another.\n"]
    names = [n for n in READINGS if (out / f"gate_{n}.json").exists()]
    sc = {n: json.loads((out / f"score_{n}.json").read_text()) for n in names if (out / f"score_{n}.json").exists()}
    if (out / "repro.log").exists():
        md += ["Reproduction:\n", "```", (out / "repro.log").read_text().strip(), "```\n"]
    cnt = json.loads((out / "count.json").read_text()) if (out / "count.json").exists() else {}
    if cnt:
        md.append("## Units (before the gate)\n")
        md += table(["Reading", "Loci", "Ring and circle loci", "Pages", "Unreadable first word", "Radius loci", "Chains", "Chains with 2+ units", "Pairs", "Pages with pairs",
                     "Adjacent-only pairs", "Same-type pairs", "Starts-only pairs", "Opener pairs on those pages"],
                    [(n, c["loci"], c["ring_loci"], c["ring_pages"], c["unreadable"], c["radius_loci"], c["chains"], c["multi_chains"], c["pairs"], c["pair_pages"],
                      c["adjacent_pairs"], c["same_type_pairs"], c["starts_only_pairs"], c["ref_pairs"]) for n, c in cnt.items()]) + [""]
        for n, c in cnt.items():
            md.append(f"{n} loci by type: " + ", ".join(f"{t} {k}" for t, k in c["types"].items()) + ". Unreadable by type: "
                      + (", ".join(f"{t} {k}" for t, k in c["unreadable_by_type"].items()) or "none") + f". Markers: {c['markers']}. Pairs by type: "
                      + ", ".join(f"{t} {k}" for t, k in c["type_pairs"].items()) + ".\n")
        n0 = next(iter(cnt))
        md.append(f"### Loci and pairs by page ({n0})\n")
        c = cnt[n0]
        md += table(["Page", "Ring and circle loci by type", "Pairs"], [(pg, ", ".join(f"{t} {k}" for t, k in v.items()), c["pairs_per_page"].get(pg, 0)) for pg, v in c["per_page"].items()]) + [""]
    if "ZL3b" in sc:
        s = sc["ZL3b"]
        p, ch = s["ring"], s["chain"]
        md.append(f"ZL3b verdict: **{s['verdict']}**. Ring and circle pairs: {p['total']} of the seven pairs in {p['n']} pairs on {p['pages']} pages against {p['expected']:.1f} expected "
                  f"(O/E {p['oe']:.2f}, interval {p['lo']:.2f} to {p['hi']:.2f}, exchange p {p['p']:.4f}). Chain null: total {ch['total']} against mean {ch['null_mean']:.1f} "
                  f"(sd {ch['null_sd']:.2f}), p {ch['p']:.4f}.\n")
    md.append("## Power gate (exchanged data only)\n")
    md += table(["Reading", "Pairs", "Pages", "Exact E", "Null sd", "Cut (p < .05)", "Planted total", "Completed", "Detected of 20", "False of 20", "Gate"],
                [(n, g["pairs"], g["pages"], f"{g['expected']:.2f}", f"{g['null_sd']:.2f}", g["cut"], g["target"], g["completed"], g["detected"], g["false"],
                  "testable" if g["testable"] else "untestable") for n in names for g in [json.loads((out / f"gate_{n}.json").read_text())]])
    md.append("")
    names7 = [f"{a}>{b}" for a, b in SEVEN_NAMES]
    heads = ["Units", "Pairs", "Pages", "Total O", "Total E", "O/E", "Interval", "p"]
    for n, s in sc.items():
        md.append(f"## {n}: observed (verdict **{s['verdict']}**; gate {'passed' if s['gate_testable'] else 'failed, ring rows are descriptive'})\n")
        md += table(heads, [(lab, *fmt(s[k])) for lab, k in (("Ring and circle loci, consecutive (primary, exchange null)", "ring"),
                                                              ("Line openers, pages with ring pairs (reference)", "ref"), ("Line openers, all pages", "ref_all"),
                                                              ("Post-stem words, T721", "post"), ("Labels, T726", "label"))]) + [""]
        md.append(f"### {n}: chain null (order permuted within each page's chain)\n")
        rows = [("Primary, pooled over a page's chains", s["chain"]), ("Primary, strictly inside each chain", s["chain_strict"])]
        rows += [(f"Variant {k}, pooled", v) for k, v in s["chain_variants"].items()]
        md += table(["Units", "Total O", "Null mean E", "Null sd", "p"], [(lab, v["total"], f"{v['null_mean']:.1f}", f"{v['null_sd']:.2f}", f"{v['p']:.4f}") for lab, v in rows]) + [""]
        md.append(f"### {n}: variants of the units, exchange null (beside)\n")
        md += table(heads, [(lab, *fmt(s[k])) for lab, k in (("Adjacent only (L or P between breaks the chain)", "adjacent"), ("Same type only", "same_type"),
                                                             ("Starts only (no + continuation loci)", "starts_only"))]) + [""]
        md.append(f"### {n}: O/E per pair (descriptive)\n")
        md += table(["Units", *names7], [(lab, *((f"{o}/{e:.1f} = {o / e:.2f}" if e else f"{o}/0") for o, e in zip(s[k]["counts"], s[k]["exp_by_pair"])))
                                          for lab, k in (("Rings", "ring"), ("Openers, ring pages", "ref"), ("Post-stem", "post"), ("Labels", "label"))]) + [""]
        md.append(f"### {n}: same-glyph pairs\n")
        md += table(["Class", "Ring O", "Ring E", "Ring O/E", "Opener O", "Opener E", "Opener O/E (ring pages)", "Opener O/E (all pages)"],
                    [(c, o, f"{e:.1f}", f"{o / e:.2f}" if e >= 1 else "-", o2, f"{e2:.1f}", f"{o2 / e2:.2f}" if e2 >= 1 else "-", f"{o3 / e3:.2f}" if e3 >= 1 else "-")
                     for (c, o, e), (_, o2, e2), (_, o3, e3) in zip(s["ring"]["same"], s["ref"]["same"], s["ref_all"]["same"])]) + [""]
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t737.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def run_plot(out, svg_path):
    from data_graphs import INK, INK_SOFT, SERIES, Svg, axes, caption, footnote, host_specs, marker  # noqa: E402
    s = json.loads((out / "score_ZL3b.json").read_text())
    items = [("Ring and circle loci, consecutive", s["ring"], SERIES[0]), ("Labels (T726)", s["label"], SERIES[3]), ("Post-stem words (T721)", s["post"], SERIES[1]),
             ("Line openers, ring pages", s["ref"], SERIES[2]), ("Line openers, all pages", s["ref_all"], SERIES[-1])]
    svg = Svg(900)
    top = caption(svg, 16, 22, "Ring and circle starts against the opening pairs: observed over expected, ZL3b",
                  "Seven-pair total over expectation under within-page exchange of the lower word. Bars: 95% page-bootstrap interval. 1 = no pairing.")
    xmax = max(2.5, max(d["hi"] for _, d, _ in items if d) * 1.05)
    x0, y0, pw, ph = 390, top + 20, 470, 40 * len(items) + 20
    xm, _ = axes(svg, x0, y0, pw, ph, (0, xmax), (0, 1), "observed / expected seven-pair total", "unit sets", xfmt=lambda v: f"{v:g}", yfmt=lambda v: "")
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
    height = footnote(svg, ["ZL3b-n.txt", "t737_rings.py", "t726_labels.py", "t721_post.py"], host_specs(), [], y0 + ph + 50)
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
    elif phase == "plot":
        run_plot(out, out / "t737.svg")
    else:
        run_report(out)
