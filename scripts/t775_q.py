"""T775. Do paragraph second lines avoid q beyond what the opener above allows? Plan: results/t775/plan.md.

Usage: t775_q.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [ZL3b|IT2a] [--mutate=NAME]
NAME is quppers, last, strata, rate, level, hits, mark or match.
"""
import json
import sys
import tempfile
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t774_jump as J  # noqa: E402  (T774's reader and opener; T767's gallows set and interval ends; T658's classes)
import t707_position as S  # noqa: E402  (T707's opening pairs and its own paragraph reader)

T, H, check, table = J.T, J.H, J.check, J.table
OUT, PHASE, REST = J.OUT, J.PHASE, J.REST
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, COPIES, DRAWS, BOOT = 775, 20, 10000, 2000
READINGS = ("ZL3b", "IT2a")
QUPPERS = {a for a, b in S.LINKS if b == "q"} - ({"s"} if MUTATE == "quppers" else set())
HITS = 15 if MUTATE == "hits" else 16
PLANT = .75 if MUTATE == "rate" else .5
LEVEL = .05 if MUTATE == "level" else .01
SCOPES = (("all", "A and B"), ("A", "A"), ("B", "B"))
HEADS = (("all", "All heads"), ("gallows", "Gallows heads"), ("other", "Other heads"))
# The first key is the filed exchange. The others were not filed and only size the power.
CELLS = {"paragraph and class (filed)": lambda u: (u["para"], u["upper"]),
         "page and class": lambda u: (u["page"], u["upper"]),
         "language and class": lambda u: (u["lang"], u["upper"])}
FILED = next(iter(CELLS))


def units(path):
    """One dict per paragraph line from the second on, and the drop counts."""
    rows, words, paras = J.read(path)
    out, dropped = [], Counter()
    firsts = {}
    for n, para in enumerate(paras):
        firsts.setdefault(rows[para[0]][1], n)
    for n, para in enumerate(paras):
        head = rows[para[0]]
        dropped["paragraphs"] += 1
        if not head[4] and MUTATE != "mark":
            dropped["no paragraph mark"] += 1
            continue
        if len(para) < 2:
            dropped["one line"] += 1
            continue
        body = para[:-1] if MUTATE == "last" else para
        for pos, (i, j) in enumerate(zip(body, body[1:]), 2):
            a, b = J.opener(words[i]), J.opener(words[j])
            if a is None or b is None:
                dropped["unreadable line 2" if pos == 2 else "unreadable later line"] += 1
                continue
            out.append(dict(lang=head[0], page=head[1], para=n, second=pos == 2, upper=a, q=int(b == "q"),
                            first=firsts[head[1]] == n, gallows=H.classify(head[2]) in T.GALLOWS))
    return out, dict(dropped)


def pick(found, scope="all", head="all"):
    return [u for u in found if scope in ("all", u["lang"]) and head in ("all", "gallows" if u["gallows"] else "other")]


def main_set(found):
    return [u for u in found if u["upper"] not in QUPPERS]


def later_shares(found):
    """upper class -> (lines, q share) over lines 3 and later."""
    n, q = Counter(), Counter()
    for u in found:
        if not u["second"]:
            n[u["upper"]] += 1
            q[u["upper"]] += u["q"]
    return {c: (n[c], q[c] / n[c]) for c in n}


def cells_of(found, key):
    """(line-2 units, q flags of all units) for each cell that holds a line 2."""
    if MUTATE == "strata":
        key = lambda u: u["para"]  # noqa: E731
    flags, k = defaultdict(list), Counter()
    for u in found:
        flags[key(u)].append(u["q"])
        k[key(u)] += u["second"]
    return [(k[c], flags[c]) for c in flags if k[c]]


def exact(cells):
    """Exact distribution of the line-2 q count under exchange within cells."""
    dist = [1.0]
    for k, flags in cells:
        m, h = len(flags), sum(flags)
        step = {x: comb(h, x) * comb(m - h, k - x) / comb(m, k) for x in range(max(0, k - (m - h)), min(k, h) + 1)}
        out = [0.0] * (len(dist) + max(step))
        for i, p in enumerate(dist):
            for x, w in step.items():
                out[i + x] += p * w
        dist = out
    return dist


def drawn(cells, rng):
    """DRAWS exchanged line-2 q counts."""
    fixed, free = 0, []
    for k, flags in cells:
        h = sum(flags)
        if h in (0, len(flags)) or k == len(flags):
            fixed += min(k, h)
        else:
            free.append((k, flags, h / len(flags)))
    random, sample = rng.random, rng.sample
    return [fixed + sum((random() < share) if k == 1 else sum(sample(flags, k)) for k, flags, share in free)
            for _ in range(DRAWS)]


def lower_p(null, observed):
    return (1 + sum(x <= observed for x in null)) / (len(null) + 1)


def counts_by_page(found):
    """page -> upper class -> [line-2 units, line-2 q, later lines, later q]."""
    out = defaultdict(lambda: defaultdict(lambda: [0, 0, 0, 0]))
    for u in found:
        at = 0 if u["second"] else 2
        c = out[u["page"]][u["upper"]]
        c[at] += 1
        c[at + 1] += u["q"]
    return out


def matched(pages, chosen):
    """(line-2 units, their q, class-matched expected q) over the chosen pages; a class with no later line is left out."""
    total = defaultdict(lambda: [0, 0, 0, 0])
    for p in chosen:
        for c, row in pages[p].items():
            total[c] = [a + b for a, b in zip(total[c], row)]
    n = o = 0
    e = 0.0
    for n2, q2, n3, q3 in total.values():
        if n3 or MUTATE == "match":
            n += n2
            o += q2
            e += n2 * q3 / n3 if n3 else 0
    return n, o, e


def compare(found, rng_key, by_class=True):
    """Line 2's q share against later lines, class-matched or raw, with the exchange p and a page-bootstrap interval."""
    if not by_class:
        found = [dict(u, upper="all") for u in found]
    pages = counts_by_page(found)
    names = sorted(pages)
    n, o, e = matched(pages, names)
    cells = cells_of(found, CELLS[rng_key])
    dist, null = exact(cells), drawn(cells, Random(SEED))
    observed = sum(u["q"] for u in found if u["second"])
    exchange = sum(i * p for i, p in enumerate(dist))
    rng, draws = Random(SEED), []
    for _ in range(BOOT):
        _, a, b = matched(pages, rng.choices(names, k=len(names)))
        if b:
            draws.append(a / b)
    later = [u for u in found if not u["second"]]
    return dict(line2=n, unmatched=sum(u["second"] for u in found) - n, later=len(later), pages=len(names),
                movable=sum(k for k, f in cells if len(f) > k), observed=o, expected=e,
                share=o / n if n else None, later_share=e / n if n else None, ratio=o / e if e else None,
                interval=T.central(draws) if draws else None, undefined_draws=BOOT - len(draws),
                exchange_observed=observed, exchange_expected=exchange, p=lower_p(null, observed),
                exact_p=sum(dist[:observed + 1]))


def plant(found, shares, rate, rng):
    """Every line-2 q flag redrawn at rate times its class's later share; line 2's own openers are never read."""
    return [dict(u, q=int(rng.random() < rate * shares.get(u["upper"], (0, 0))[1])) if u["second"] else u for u in found]


def gate_one(found, design):
    """Power at half the later share, and calls at the full share, over COPIES planted copies."""
    shares, rng = later_shares(found), Random(SEED)
    out = {}
    for label, rate in (("planted", PLANT), ("full", 1.0)):
        ps, ratios = [], []
        for _ in range(COPIES):
            text = plant(found, shares, rate, rng)
            cells = cells_of(text, CELLS[design])
            observed = sum(u["q"] for u in text if u["second"])
            if design == FILED:
                ps.append(lower_p(drawn(cells, rng), observed))
            else:
                ps.append(sum(exact(cells)[:observed + 1]))
            pages = counts_by_page(text)
            _, o, e = matched(pages, pages)
            ratios.append(o / e)
        out[label] = dict(detected=sum(p < LEVEL for p in ps), at_05=sum(p < .05 for p in ps),
                          ratio_mean=sum(ratios) / COPIES, median_p=sorted(ps)[COPIES // 2])
    cells = cells_of(found, CELLS[design])
    return dict(movable=sum(k for k, f in cells if len(f) > k), testable=out["planted"]["detected"] >= HITS, **out)


def verdict(testable, zl, it):
    if not testable:
        return "untestable"
    if all(x["ratio"] < .5 and x["p"] < LEVEL for x in (zl, it)):
        return "place effect"
    if all(x["p"] >= .05 for x in (zl, it)):
        return "chain alone"
    return "mixed"


def classes(found):
    """upper class -> (line-2 units, later lines, line-2 units with a later line of that class in the paragraph)."""
    two, later = Counter(), Counter()
    paired = {(u["para"], u["upper"]) for u in found if not u["second"]}
    movable = Counter(u["upper"] for u in found if u["second"] and (u["para"], u["upper"]) in paired)
    for u in found:
        (two if u["second"] else later)[u["upper"]] += 1
    return {c: (two[c], later[c], movable[c]) for c in sorted(two | later, key=lambda c: (-two[c], -later[c], c))}


def run_gate(out, name):
    fixture()
    found, dropped = units(T.data(name))
    main = main_set(found)
    shares = later_shares(main)
    second = [u for u in main if u["second"]]
    res = dict(reading=name, dropped=dropped, lines=len(found), line2=sum(u["second"] for u in found),
               main_line2=len(second), main_later=len(main) - len(second),
               matched_later_share=sum(shares.get(u["upper"], (0, 0))[1] for u in second) / len(second),
               units_by_language=dict(sorted(Counter(u["lang"] for u in second).items())), classes=classes(found),
               gate={d: gate_one(main, d) for d in CELLS})
    (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    for d, g in res["gate"].items():
        print(name, d, "line2", res["main_line2"], "movable", g["movable"], "detected", g["planted"]["detected"],
              "at .05", g["planted"]["at_05"], "full-share calls", g["full"]["detected"], g["full"]["at_05"],
              "testable" if g["testable"] else "untestable", flush=True)


def by_class(found):
    """upper class -> [line-2 units, line-2 q, later lines, later q] over all pages."""
    total = defaultdict(lambda: [0, 0, 0, 0])
    for page in counts_by_page(found).values():
        for c, row in page.items():
            total[c] = [a + b for a, b in zip(total[c], row)]
    return dict(total)


def by_place(found):
    """Line 2 and later q counts by the paragraph's place on its page and its head."""
    out = []
    for first, where in ((True, "page's first paragraph"), (False, "later paragraph")):
        for head, label in HEADS[1:]:
            part = [u for u in pick(found, head=head) if u["first"] == first]
            two, later = [u["q"] for u in part if u["second"]], [u["q"] for u in part if not u["second"]]
            out.append((where, label, sum(two), len(two), sum(later), len(later)))
    return out


def t707_shares(path):
    """The class-matched and raw counts under T707's own paragraph reader."""
    out = []
    for n, (lang, _, page, text) in enumerate(S.load(path)):
        out += [dict(lang=lang, page=page, para=n, second=i == 1, upper=text[i - 1], q=int(text[i] == "q"),
                     gallows=text[0] in T.GALLOWS) for i in range(1, len(text))]
    return out


def run_score(out, name):
    old = json.loads((out / f"gate_{name}.json").read_text())
    found, _ = units(T.data(name))
    check(len(found) == old["lines"] and json.loads(json.dumps(classes(found))) == old["classes"],
          "units differ from the gate's")
    res = dict(reading=name, main={}, raw={})
    for scope, _ in SCOPES:
        for head, _ in HEADS:
            part = pick(found, scope, head)
            res["main"][f"{scope} {head}"] = compare(main_set(part), FILED)
            res["raw"][f"{scope} {head}"] = compare(part, FILED, by_class=False)
    res["classes"], res["place"] = by_class(main_set(found)), by_place(found)
    other = t707_shares(T.data(name))
    res["t707_reader"] = dict(main=compare(main_set(other), FILED), raw=compare(other, FILED, by_class=False))
    (out / f"score_{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    for k in ("main", "raw"):
        x = res[k]["all all"]
        print(name, k, x["observed"], round(x["expected"], 2), round(x["ratio"], 3), x["p"],
              [round(v, 3) for v in x["interval"]], flush=True)


def total_row(x):
    if not x["line2"] or x["ratio"] is None:
        return (x["line2"], x["later"], x["observed"], f"{x['expected']:.1f}", "—", "—", "—", "—", f"{x['p']:.4f}")
    return (x["line2"], x["later"], x["observed"], f"{x['expected']:.1f}", f"{x['share']:.1%}",
            f"{x['later_share']:.1%}", f"{x['ratio']:.2f}", f"{x['interval'][0]:.2f} to {x['interval'][1]:.2f}",
            f"{x['p']:.4f}")


def gate_tables(gates):
    md = ["## Units\n"]
    md += table(["Reading", "Paragraphs", "No paragraph mark", "One line", "Unreadable line 2", "Unreadable later line",
                 "Lines 2 and later", "Line 2", "Main set line 2", "Main set later", "Main line 2 A / B"],
                [(n, *(g["dropped"].get(k, 0) for k in ("paragraphs", "no paragraph mark", "one line",
                                                        "unreadable line 2", "unreadable later line")),
                  g["lines"], g["line2"], g["main_line2"], g["main_later"],
                  f"{g['units_by_language'].get('A', 0)} / {g['units_by_language'].get('B', 0)}")
                 for n, g in gates.items()])
    md += ["", "## Units per upper class\n", "`C` is ch, `H` is sh, `X` any other glyph. The main set drops o, d and s. "
           "A line 2 can move when its paragraph has a later line under the same class.\n"]
    md += table(["Reading", "Upper class", "In main set", "Line 2", "Later lines", "Line 2 that can move"],
                [(n, c, "no" if c in QUPPERS else "yes", *row) for n, g in gates.items() for c, row in g["classes"].items()])
    md += ["", "## Power gate\n", "Line 2's q flags are redrawn at half (planted) or all (full) of the later lines' "
           "class share. Found means lower-tail p < .01, in 20 copies; 16 are needed. Line 2's own openers are not "
           "read. Only the first exchange was filed.\n"]
    md += table(["Reading", "Exchange within", "Line 2", "Can move", "Matched later share", "Planted mean O/E",
                 "Found of 20", "At p < .05", "Full-share calls p < .01", "Full-share calls p < .05", "Gate"],
                [(n, d, g["main_line2"], x["movable"], f"{g['matched_later_share']:.1%}",
                  f"{x['planted']['ratio_mean']:.2f}", x["planted"]["detected"], x["planted"]["at_05"],
                  x["full"]["detected"], x["full"]["at_05"], "testable" if x["testable"] else "untestable")
                 for n, g in gates.items() for d, x in g["gate"].items()])
    return md


def run_report(out):
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in READINGS}
    scores = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS}
    zl, it = (scores[n]["main"]["all all"] for n in READINGS)
    result = verdict(all(g["gate"][FILED]["testable"] for g in gates.values()), zl, it)
    head = ["Line 2", "Later lines", "O", "E", "Line 2 q share", "Later q share", "O/E", "95% page bootstrap", "p"]
    md = ["# T775: do paragraph second lines avoid q beyond what the opener above allows?\n",
          f"Exploratory. Verdict: **{result}**. ZL3b class-matched O/E {zl['ratio']:.2f} "
          f"({zl['interval'][0]:.2f} to {zl['interval'][1]:.2f}), exchange p {zl['p']:.4f}.\n"]
    md += gate_tables(gates)
    for key, title in (("main", "Main comparison: upper opener not o, d or s, class-matched"),
                       ("raw", "Beside: line 2 against all later lines")):
        md += ["", f"## {title}\n"]
        md += table(["Reading", "Language", "Heads", *head],
                    [(n, label, hlabel, *total_row(s[key][f"{scope} {h}"])) for n, s in scores.items()
                     for scope, label in SCOPES for h, hlabel in HEADS])
    md += ["", "## Where E comes from, A and B (added after scoring)\n",
           "Main set. E is line-2 units times the later lines' q share, class by class.\n"]
    rows = []
    for n, s in scores.items():
        found = {c: r for c, r in s["classes"].items() if r[0] and r[2]}
        groups = [(c, [found[c]]) for c in sorted(found, key=lambda c: -found[c][0])]
        groups += [(label, [r for c, r in found.items() if (c in "pf") == inside])
                   for label, inside in (("p and f", True), ("all but p and f", False))]
        for label, part in groups:
            n2, q2, n3, q3 = (sum(r[i] for r in part) for i in range(4))
            e = sum(r[0] * r[3] / r[2] for r in part)
            rows.append((n, label, f"{q2} of {n2}", f"{q2 / n2:.1%}", f"{q3} of {n3}", f"{q3 / n3:.1%}", f"{e:.1f}",
                         f"{q2 / e:.2f}" if e else "—"))
    md += table(["Reading", "Upper class", "Line 2 q", "Share", "Later q", "Share", "E", "O/E"], rows)
    md += ["", "## By the paragraph's place on the page (added after scoring)\n", "All upper classes.\n"]
    md += table(["Reading", "Paragraph", "Heads", "Line 2 q", "Share", "Later q", "Share"],
                [(n, where, head, f"{a} of {b}", f"{a / b:.1%}", f"{c} of {d}", f"{c / d:.1%}")
                 for n, s in scores.items() for where, head, a, b, c, d in s["place"]])
    md += ["", "## Exchange test detail, A and B, all heads\n"]
    md += table(["Reading", "Comparison", "Can move", "Line 2 q", "Exchange mean", "Simulated p", "Exact p"],
                [(n, key, x["movable"], x["exchange_observed"], f"{x['exchange_expected']:.1f}", f"{x['p']:.4f}",
                  f"{x['exact_p']:.4f}") for n, s in scores.items() for key in ("main", "raw")
                 for x in [s[key]["all all"]]])
    md += ["", "## T707's paragraph reader, A and B (check)\n"]
    md += table(["Reading", "Comparison", *head],
                [(n, key, *total_row(s["t707_reader"][key])) for n, s in scores.items() for key in ("main", "raw")])
    md.append("")
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t775.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


TOY = """<f1r>    <! $L=A>
<f1r.1,@P0>    <%>pchor.ol
<f1r.2,+P0>    qokeedy.dy
<f1r.3,+P0>    daiin.ol
<f1r.4,+P0>    qol.dy<$>
<f1r.5,+P0>    <%>tshol.dy
<f1r.6,+P0>    ol.chedy
<f1r.7,+P0>    qol.ol
<f1r.8,+P0>    ?or.dal<$>
<f1r.9,+P0>    <%>daiin.ol<$>
<f2r>    <! $L=B>
<f2r.1,@P0>    <%>daiin.ol
<f2r.2,+P0>    chedy.dy
<f2r.3,+P0>    sol.dy<$>
<f3r>    <! $L=B>
<f3r.1,+P0>    ol.dy
<f3r.2,+P0>    qol.dy<$>
"""


def fixture():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "toy.txt"
        path.write_text(TOY, encoding="utf-8")
        found, dropped = units(path)
    got = [(u["lang"], u["page"], int(u["second"]), u["upper"], u["q"], int(u["gallows"])) for u in found]
    check(got == [("A", "f1r", 1, "p", 1, 1), ("A", "f1r", 0, "q", 0, 1), ("A", "f1r", 0, "d", 1, 1),
                  ("A", "f1r", 1, "t", 0, 1), ("A", "f1r", 0, "o", 1, 1),
                  ("B", "f2r", 1, "d", 0, 0), ("B", "f2r", 0, "C", 0, 0)], f"units {got}")
    check(dropped == {"paragraphs": 5, "one line": 1, "no paragraph mark": 1, "unreadable later line": 1},
          f"dropped {dropped}")
    check(QUPPERS == set("ods"), "q's upper classes")
    check([u["upper"] for u in main_set(found)] == ["p", "q", "t", "C"], "main set")
    toy = [dict(lang=a, page=b, para=c, second=d, upper=e, q=f, gallows=True) for a, b, c, d, e, f in
           (("A", "x", 0, True, "t", 0), ("A", "x", 0, False, "t", 1), ("A", "x", 0, False, "y", 0),
            ("A", "y", 1, True, "t", 0), ("A", "y", 1, False, "t", 1), ("A", "y", 1, False, "t", 1),
            ("A", "y", 2, True, "k", 1))]
    pages = counts_by_page(toy)
    check(matched(pages, sorted(pages)) == (2, 0, 2.0), f"class match {matched(pages, sorted(pages))}")
    cells = cells_of(toy, CELLS[FILED])
    dist = exact(cells)
    want = [0.0, 1 / 2 * 1 / 3, 1 / 2 * 1 / 3 + 1 / 2 * 2 / 3, 1 / 2 * 2 / 3]
    check(len(dist) == 4 and all(abs(a - b) < 1e-12 for a, b in zip(dist, want)), f"exact {dist}")
    null = drawn(cells, Random(SEED))
    check(abs(sum(null) / DRAWS - sum(i * p for i, p in enumerate(dist))) < .03, "drawn mean")
    two = exact([(2, [1, 1, 0, 0])])
    check(all(abs(a - b) < 1e-12 for a, b in zip(two, [1 / 6, 2 / 3, 1 / 6])), f"two line-2 cell {two}")
    shares = later_shares(toy)
    check(shares == {"t": (3, 1.0), "y": (1, 0.0)}, f"later shares {shares}")
    rng = Random(SEED)
    planted = [plant(toy, shares, PLANT, rng) for _ in range(4000)]
    rate = sum(p[0]["q"] for p in planted) / len(planted)
    check(abs(rate - .5) < .03, f"plant rate {rate}")
    check(all(p[1:3] == toy[1:3] and p[6]["q"] == 0 for p in planted), "plant touched other lines")
    hit, low, mid = dict(ratio=.3, p=.001), dict(ratio=.9, p=.4), dict(ratio=.4, p=.03)
    got = [verdict(t, a, b) for t, a, b in ((False, hit, hit), (True, hit, hit), (True, low, low), (True, hit, low),
                                             (True, mid, mid))]
    check(got == ["untestable", "place effect", "chain alone", "mixed", "mixed"], f"verdicts {got}")
    check((SEED, COPIES, DRAWS, BOOT, HITS, PLANT, LEVEL) == (775, 20, 10000, 2000, 16, .5, .01), "constants")


if __name__ == "__main__":
    out = Path(OUT).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if PHASE == "fixture":
        fixture()
        print("fixture ok")
    elif PHASE == "gate":
        run_gate(out, REST[6])
    elif PHASE == "score":
        run_score(out, REST[6])
    else:
        run_report(out)
