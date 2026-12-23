"""Judge T1221's recount against T582. Usage: t1221_compare.py DL REPO RUNDIR OUTDIR"""
import csv, json, math, re, statistics, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1221_recount as R  # noqa: E402

DIST = ["mean", "p5", "median", "p95", "min", "max"]
SEC = {"H": "herbal", "B": "biological", "S": "stars", "T": "text", "C": "other (C)"}


# step: (reading judged, alternative toggled, read from, blind pass had it)
STEPS = {
    "none": ("all readings below", "", "", ""),
    "pages": ("pages f<n>r/v only, so fRos is dropped", "keep fRos", "t130_133.zl_lines", "no"),
    "empty_lines": ("a line with no kept word is dropped, with its paragraph start", "keep it", "t130_133.zl_lines", "no"),
    "tilde": ("<~> is removed, joining its two sides", "split words there", "t130_133.zl_lines", "no"),
    "word_filter": ("words must be [a-z]+", "keep every word", "t130_133.zl_lines", "from T1165 notes"),
    "comma_split": ("a comma splits words", "a comma is deleted", "t130_133.zl_lines", "from T1165 notes"),
    "alt": ("[a:b] takes a", "take b", "t130_133.zl_lines", "from T1165 notes"),
    "at_starts_para": ("<%>, @ or a page's first line starts a paragraph", "@ does not", "t130_133.zl_lines, scorecard.structure", "from T1165 notes"),
    "across_prev": ("the previous paragraph is on the same page", "it may be on the previous page", "t582_vocab.pairs", "yes"),
    "latin_tok": ("a Latin word is a run of letters", "split at whitespace", "t575_topic.raw_chapters", "no"),
    "merge": ("k, y, z become c, i, s in Latin", "no merge", "t575_topic.clean, t492_swaps.MERGE", "from T1165 notes"),
    "pool": ("arm (a) draws from the first 60,000 words", "draw from the whole Bible", "t575_topic.Ctx, stream_a", "no"),
    "width": ("each paragraph wraps at its own non-final lines' mean width", "one width for all of B", "scorecard.skeleton, wrap_into", "no"),
    "b_order": ("arm (b) gives chapters to the longest paragraphs first", "layout order", "t575_topic.stream_b", "no"),
    "pct": ("percentiles interpolate linearly", "nearest rank", "t575_topic.pct", "yes"),
}


def lines(repo, rel):
    return [(i, l) for i, l in enumerate((repo / rel).read_text(encoding="utf-8").splitlines(), 1)]


def find(repo, rel, prefix):
    for i, l in lines(repo, rel):
        if l.startswith(prefix):
            return f"{rel}:{i}", l
    raise SystemExit(f"{rel}: no line starts {prefix!r}")


def cells(line):
    return [c.strip() for c in line.strip("|").split("|")]


class Checks:
    def __init__(self):
        self.rows = []

    def add(self, kind, what, where, pub, mine, tol, ok):
        self.rows.append([kind, what, where, pub, mine, tol, "PASS" if ok else "FAIL"])

    def exact(self, what, where, pub, mine):
        self.add("exact", what, where, pub, str(mine), "0", pub == str(mine))

    def draw(self, what, where, pub, mine, tol, digits=4):
        half = 0.5 * 10 ** -digits if digits else 0
        value = float(pub)
        self.add("draw", what, where, pub, f"{mine:.{digits + 2}f}" if digits else str(mine),
                 f"{tol + half:.5f}", abs(mine - value) <= tol + half + 1e-12)

    def fails(self):
        return [r for r in self.rows if r[-1] == "FAIL"]


def p_tol(q):
    return 3 * math.sqrt(q * (1 - q) / 2000)


def published(c, repo, out, sets):
    """every number T582's table, plan and F672 state, against one recount"""
    md = "results/t582/t582.md"
    where, line = find(repo, md, "Parse:")
    n, ok = re.search(r"(\d+) chapters.*: (\w+)\.", line).groups()
    c.exact("latin chapters", where, n, out["chapters"])
    c.exact("first 60,000 words agree", where, ok, out["parse_ok"])
    for arm in "ab":
        where, line = find(repo, md, f"| ({arm}) ")
        row, o = cells(line)[1:], out["arm_" + arm]
        for k, pub in zip(DIST, row):
            c.draw(f"arm {arm} {k}", where, pub, o[k], 3 * statistics.stdev(s[k] for s in sets[arm]))
        for k, pub in zip(("n05", "n01"), row[6:]):
            c.draw(f"arm {arm} {k}", where, pub.split("/")[0], o[k],
                   3 * statistics.stdev(s[k] for s in sets[arm]), digits=0)
    for arm, prefix, key in (("a", "Control (a)", "ctrl_a"), ("b", "Control (b)", "ctrl_b")):
        where, line = find(repo, md, prefix)
        c.exact(f"control {arm} passes", where, re.search(r"\): (True|False)", line)[1], out[key])
    for lang in "BA":
        where, line = find(repo, md, f"| Voynich {lang} |")
        v, row = out[lang], cells(line)[1:]
        for name, pub, mine in zip(("across", "within", "jaccard across", "jaccard within", "drop"), row,
                                   (v["across"], v["within"], f"{v['j_across']:.4f}",
                                    f"{v['j_within']:.4f}", f"{v['drop']:+.4f}")):
            c.exact(f"Voynich {lang} {name}", where, pub, mine)
        c.draw(f"Voynich {lang} p", where, row[5], v["p"], p_tol(v["p"]))
    where, line = find(repo, md, "Voynich B drop")
    pub_inside = re.findall(r"inside: (True|False)", line)
    c.exact("inside chapter range", where, pub_inside[0], out["inside"]["b"])
    c.exact("inside running range", where, pub_inside[1], out["inside"]["a"])
    where, line = find(repo, md, "Verdict:")
    c.exact("verdict", where, line.split("**")[1], out["verdict"])
    listed = set()
    for i, line in lines(repo, md):
        m = re.match(r"\| ([AB]) \| .*?\((\w)\) \|", line)
        if not m:
            continue
        lang, s = m.groups()
        listed.add((lang, s))
        where, row, v = f"{md}:{i}", cells(line)[2:], out["sec" + lang].get(s, {})
        for name, pub, key in zip(("pages", "across", "within"), row, ("pages", "across", "within")):
            c.exact(f"section {lang} {s} {name}", where, pub, v.get(key))
        if row[3] == "n/a":
            c.exact(f"section {lang} {s} drop", where, "n/a", "n/a" if "drop" not in v else v["drop"])
        else:
            c.exact(f"section {lang} {s} drop", where, row[3], f"{v['drop']:+.4f}")
            c.draw(f"section {lang} {s} p", where, row[4], v["p"], p_tol(v["p"]))
    plan = "results/t582/plan.md"
    for prefix, pick in (("| Voynich B |", out["B"]), ("| Voynich A |", out["A"]),
                         ("| Latin arm (a) seed 0 |", out["arm_a"]["seeds"][0]),
                         ("| Latin arm (b) seed 0 |", out["arm_b"]["seeds"][0])):
        where, line = find(repo, plan, prefix)
        name = cells(line)[0]
        for side, pub in zip(("across", "within"), cells(line)[1:]):
            c.exact(f"plan {name} {side}", where, pub, pick[side])
    where, line = find(repo, "findings.csv", "F672,")
    text = next(csv.reader([line]))
    text = " ".join(text)

    def stated(what, pattern, mine):
        m = re.search(pattern, text)
        c.add("exact", "F672 " + what, where, m[0] if m else "absent", str(mine), "0",
              bool(m) and list(m.groups()) == [str(x) for x in mine])

    B, A, a, b = out["B"], out["A"], out["arm_a"], out["arm_b"]
    num = lambda x: f"{x:+.4f}".replace("0.", ".")
    jj = lambda x: f"{x:.4f}".lstrip("0")
    stated("B drop and p", r"only (\S+) across a paragraph start \(p (\S+)\)", [num(B["drop"]), jj(round(B["p"], 2))[:3]])
    stated("running range", r"into B's layout \((\S+) to (\S+)\)", [num(a["p5"]), num(a["p95"])])
    stated("chapter range and count", r"each paragraph \((\S+) to (\S+), detected on (\d+)/20",
           [num(b["p5"]), num(b["p95"]), b["n05"]])
    stated("B pairs and Jaccard", r"B (\d+) across and (\d+) within pairs, Jaccard (\S+) and ([.\d]+)",
           [B["across"], B["within"], jj(B["j_across"]), jj(B["j_within"])])
    stated("A", r"A \(descriptive\) (\S+), p (\S+), (\d+) and (\d+) pairs",
           [num(A["drop"]), jj(round(A["p"], 2))[:3], A["across"], A["within"]])
    stated("sections", r"biological (\S+), stars (\S+), text ([+\-.\d]+)",
           [num(out["secB"][s]["drop"]) for s in "BST"])
    stated("running arm count", r"running arm (\d+)/20", [a["n05"]])
    stated("chapter arm count", r"chapter arm (\d+)/20", [b["n05"]])
    return listed


def stream(c, repo, out):
    """T582's full-precision files: the same seeds should give the same draws"""
    arms = json.loads((repo / "results/t582/arms.json").read_text())["arms"]
    for arm, rows in arms.items():
        bad = []
        for s, (pub, mine) in enumerate(zip(rows, out["arm_" + arm]["seeds"])):
            same = (pub["across"], pub["within"]) == (mine["across"], mine["within"]) \
                and abs(pub["drop"] - mine["drop"]) < 1e-12 and pub["p"] == mine["p"]
            if not same:
                bad.append(s)
        c.add("stream", f"arm {arm}: 20 seeds' pairs, drop, p", "results/t582/arms.json", "20",
              str(20 - len(bad)), "1e-12", not bad and len(rows) == 20)


def main():
    dl, repo, run, outdir = map(Path, sys.argv[1:])
    R.low_priority()
    out = json.loads((run / "judged.json").read_text())
    reps = json.loads((run / "reps.json").read_text())
    sets = {a: reps["arm_" + a] for a in "ab"}
    c = Checks()
    listed = published(c, repo, out, sets)
    stream(c, repo, out)
    hits = [(v["hit"], v["float_hit"]) for v in
            [out["B"], out["A"]] + [x for k in ("secB", "secA") for x in out[k].values()]
            + out["arm_a"]["seeds"] + out["arm_b"]["seeds"] if "hit" in v]
    c.add("stream", "exact and float comparisons give the same hit counts", "scripts/t453_disk.py",
          str(len(hits)), str(sum(a == b for a, b in hits)), "0", all(a == b for a, b in hits))

    control = Checks()
    published(control, repo, R.run(dl, R.CONV), sets)

    with open(outdir / "checks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kind", "quantity", "where", "published", "recount", "tolerance", "verdict"])
        w.writerows(c.rows)

    kinds = {}
    for r in c.rows:
        k = kinds.setdefault(r[0], [0, 0])
        k[0] += 1
        k[1] += r[-1] == "FAIL"
    text = ["checks by kind (total, failed): " + json.dumps(kinds)]
    text += ["FAIL " + " | ".join(r) for r in c.fails()]
    text.append(f"negative control (blind conventions): {len(control.fails())} of {len(control.rows)} fail")
    text += ["  control FAIL " + " | ".join(r[1:5]) for r in control.fails()]
    text.append("sections present in the data but not in T582's table: "
                + str([f"{l} {s} {out['sec' + l][s]}" for l in "BA" for s in out["sec" + l] if (l, s) not in listed]))
    text.append("independent draws, arm statistics (T582 value, mean and SD over 40 fresh sets, z):")
    pub = json.loads((repo / "results/t582/t582.json").read_text())["sm"]
    names = dict(zip(DIST + ["n05", "n01"], ["mean", "p5", "p50", "p95", "min", "max", "n_p05", "n_p01"]))
    for arm in "ab":
        for k, pk in names.items():
            xs = [s[k] for s in sets[arm]]
            m, sd = statistics.mean(xs), statistics.stdev(xs)
            z = (pub[arm][pk] - m) / sd if sd else 0.0
            text.append(f"  {arm} {k} {pub[arm][pk]:.4f} {m:.4f} {sd:.4f} {z:+.2f}")
    text.append("independent draws, p with 200,000 shuffles under seed 1221:")
    long = reps["long"]
    for name, v, q in [("B", long["B"], out["B"]), ("A", long["A"], out["A"])] + \
            [(f"{l} {s}", long["sec" + l][s], out["sec" + l][s]) for l in "BA" for s in long["sec" + l]]:
        if "p" in v:
            text.append(f"  {name} {v['p']:.4f} (T582 {q['p']:.4f}, difference {q['p'] - v['p']:+.4f})")
    drop = out["B"]["drop"]
    for arm in "ab":
        inside = sum(s["p5"] <= drop <= s["p95"] for s in sets[arm])
        text.append(f"B drop inside arm {arm}'s P5-P95 in {inside} of 40 fresh sets")
    text.append("fresh sets with (a) clean: %d of 40; with (b) showing a drop: %d of 40"
                % (sum(s["n05"] <= 2 for s in sets["a"]), sum(s["n05"] >= 10 for s in sets["b"])))
    (outdir / "compare.txt").write_text("\n".join(text) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(text))

    toggles = run / "toggles.json"
    if toggles.exists():
        rows = json.loads(toggles.read_text())
        names = ["judged_reading", "alternative", "read_from", "blind_pass_had_it"]
        full = [dict(step=r["step"], **dict(zip(names, STEPS[r["step"]])),
                     **{k: round(v, 5) if isinstance(v, float) else v
                        for k, v in r.items() if k not in ("step", "value")}) for r in rows]
        with open(outdir / "unstated.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, full[0].keys(), lineterminator="\n")
            w.writeheader()
            w.writerows(full)


if __name__ == "__main__":
    main()
