"""T1790: T1785's page-topic share on Timm's text; see results/t1790/plan.md. Usage: t1790.py gate | score JSON_OUT"""
import contextlib, hashlib, io, json, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1785 as R  # noqa: E402
T, S = R.T, R.S

OUT, REF = T.REPO / "results/t1790", T.REPO / "results/t1785"
SEEDS = (1785, 1786, 1787, 1788, 1789)
MARGIN, PAIRS, OWN_PAGE = .03, 3000, 29
TIMM = T.DL / "timm_gen/repo/executable/generate/generated_text.txt"
NAIBBE = Path.home() / "Source/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt"
SHA = {TIMM: "1e954a17b157e83f04ea21353ba877f70084b828b812fab3944347ac2888dc11",
       NAIBBE: "0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60"}
FIELDS = ("pages", "per", "pairs", "link", "beyond", "seeds", "share")


def text_lines(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA[path], path.name
    return [l for l in path.read_text(encoding="utf-8").split("\n") if l.strip() and not l.startswith("#")]


def timm():
    units = [[l.split()] for l in text_lines(TIMM)]
    words = [w for u in units for w in u[0]]
    assert len(units) == 1200 and len(words) == 10832 and all(re.fullmatch("[a-z]+", w) for w in words)
    return T.take(units)


def naibbe():
    units = []
    for l in text_lines(NAIBBE):
        words = [w for w in re.split(r"[\s.,]+", l) if re.fullmatch("[a-z]+", w)]
        if words: units.append([words])
    return T.take(units)


def own_pages(units):
    return [(i, [l for u in units[i:i + OWN_PAGE] for l in u]) for i in range(0, len(units), OWN_PAGE)]


def cell(ns, pages):
    c = S.cell(ns, pages)
    good = None not in c["seeds"]
    c["median"] = statistics.median(c["seeds"]) if good else None
    return c


def dealt(ns, pages):
    """cell() with each seed's pages holding lines dealt at random."""
    runs = [T.share(ns, T.scatter(pages, random.Random(s + 2000)), s) for s in SEEDS]
    mean = lambda k: sum(r[k] for r in runs) / len(runs)
    shares = [r["share"] for r in runs]
    good = None not in shares
    return {"pages": len(pages), "per": T.words_per_page(pages), "pairs": T.pair_count(pages), "link": mean("link"),
            "beyond": mean("beyond"), "seeds": shares, "share": mean("share") if good else None,
            "median": statistics.median(shares) if good else None}


def verdict(it, tm):
    if None in it.values() or None in tm.values(): return "undecided"
    if all(it[k] - tm[k] > MARGIN for k in "AB"): return "supported"
    if all(tm[k] >= it[k] for k in "AB"): return "refuted"
    return "undecided"


def self_test():
    it = {"A": .35, "B": .21}
    assert verdict(it, {"A": .31, "B": .17}) == "supported"
    assert verdict(it, {"A": .35, "B": .30}) == "refuted"
    assert verdict(it, {"A": .31, "B": .19}) == "undecided"
    assert verdict(it, {"A": .36, "B": .10}) == "undecided"
    assert verdict(it, {"A": None, "B": .10}) == "undecided"
    units = [[[str(i)]] for i in range(60)]
    assert [len(ls) for _, ls in own_pages(units)] == [29, 29, 2]


def t1785_gate():
    argv, sys.argv = sys.argv, ["t1785.py", "gate"]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        R.main()
    sys.argv = argv
    return out.getvalue()


def recorded():
    rows = json.loads((REF / "score.json").read_text(encoding="utf-8"))["rows"]
    return {(r["text"], r["as"]): r for r in rows if r["kind"] == "grouped" and r["merge"] == "none"}


def setup():
    T.base, T.SEEDS = R.base, SEEDS
    ns = T.base()
    it = {k: T.voy(ns, "IT2a-n", k) for k in "AB"}
    return ns, it, {k: T.words_per_page(p) for k, p in it.items()}


def f(x):
    return "undefined" if x is None else f"{x:.4f}"


def gate():
    repro = t1785_gate()
    same = repro == (REF / "gate.md").read_text(encoding="utf-8") and repro.rstrip().endswith("gate: pass")
    ns, it, per = setup()
    ref = recorded()
    units = timm()
    ok = same
    print("# T1790 gate\n")
    print(f"T1785's gate output, rerun, is {'byte-identical to' if same else 'DIFFERENT from'} `results/t1785/gate.md`.\n")
    print("## IT2a, recomputed against `results/t1785/score.json`\n")
    print("| pages as | pages | pairs | link | beyond page topic | share mean | share median | all fields equal |")
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    for k in "AB":
        c = cell(ns, it[k])
        equal = all(c[x] == ref["IT2a", k][x] for x in FIELDS)
        ok &= equal
        print(f"| {k} | {c['pages']} | {c['pairs']} | {c['link']:.4f} | {c['beyond']:.4f} | {f(c['share'])} | {f(c['median'])} | {'yes' if equal else 'NO'} |")
    print(f"\n## Timm counts, bar {PAIRS:,} neighbor pairs\n")
    print("| pages as | target words | lines | words | pages | words/page | pairs | verdict |\n|---|---:|---:|---:|---:|---:|---:|---|")
    for k in "AB":
        pages = T.group(units, per[k])
        n = T.pair_count(pages); ok &= n >= PAIRS
        print(f"| {k} | {per[k]:.2f} | {len(units)} | {sum(T.size(ls) for _, ls in pages)} | {len(pages)} | "
              f"{T.words_per_page(pages):.1f} | {n} | {'pass' if n >= PAIRS else 'FAIL'} |")
    print("\n## T1785's gate output as rerun\n")
    print(re.sub(r"(?m)^#", "###", repro.rstrip()).replace("gate: ", "T1785 gate: "))
    print(f"\ngate: {'pass' if ok else 'fail'}")


def score(json_out):
    assert (OUT / "gate.md").read_text(encoding="utf-8").rstrip().endswith("gate: pass")
    ns, it, per = setup()
    units, nb = timm(), naibbe()
    rows = []
    add = lambda text, key, kind, deciding, c: rows.append({"text": text, "as": key, "kind": kind, "deciding": deciding, **c})
    for k in "AB":
        pages = T.group(units, per[k])
        add("IT2a", k, "grouped", True, cell(ns, it[k]))
        add("Timm", k, "grouped", True, cell(ns, pages))
        add("Timm lines dealt at random", k, "grouped", False, dealt(ns, pages))
        add("Naibbe", k, "grouped", False, cell(ns, T.group(nb, per[k])))
    add("Timm", "-", "own 29-line", False, cell(ns, own_pages(units)))
    pick = lambda text, stat: {r["as"]: r[stat] for r in rows if r["text"] == text and r["kind"] == "grouped"}
    ref = recorded()
    assert all(r[x] == ref["IT2a", r["as"]][x] for r in rows if r["text"] == "IT2a" for x in FIELDS)
    result = verdict(pick("IT2a", "median"), pick("Timm", "median"))
    by_mean = verdict(pick("IT2a", "share"), pick("Timm", "share"))
    print("# T1790 scores\n")
    print("Topic share = 1 - beyond/link, 20 shuffles, seeds 1785-1789. Link, beyond and page topic (link - beyond) are means over seeds, in bits.\n")
    print("| text | pages as | page kind | deciding | pages | words/page | pairs | link | beyond | page topic | share median | share mean | seed min | seed max |")
    print("|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        good = r["share"] is not None
        print(f"| {r['text']} | {r['as']} | {r['kind']} | {'yes' if r['deciding'] else 'no'} | {r['pages']} | {r['per']:.1f} | {r['pairs']} | "
              f"{r['link']:.4f} | {r['beyond']:.4f} | {r['link'] - r['beyond']:.4f} | {f(r['median'])} | {f(r['share'])} | "
              f"{f(min(r['seeds']) if good else None)} | {f(max(r['seeds']) if good else None)} |")
    print("\n## Rule\n")
    print("| statistic | pages as | IT2a share | Timm share | IT2a minus Timm | supported needs > +0.03 | refuted needs <= 0 |")
    print("|---|---|---:|---:|---:|---|---|")
    for stat, label in (("median", "median (deciding)"), ("share", "mean (beside)")):
        a, b = pick("IT2a", stat), pick("Timm", stat)
        for k in "AB":
            d = None if a[k] is None or b[k] is None else a[k] - b[k]
            sup = "-" if d is None else ("yes" if d > MARGIN else "no")
            refu = "-" if d is None else ("yes" if d <= 0 else "no")
            print(f"| {label} | {k} | {f(a[k])} | {f(b[k])} | {'undefined' if d is None else f'{d:+.4f}'} | {sup} | {refu} |")
    print(f"\nverdict by mean (not deciding): {by_mean}")
    print(f"\nverdict: {result}")
    Path(json_out).write_text(json.dumps({"rows": rows, "verdict": result, "verdict_by_mean": by_mean}, indent=1) + "\n", encoding="utf-8")


def main():
    self_test()
    if sys.argv[1] == "gate":
        gate()
    else:
        assert sys.argv[1] == "score"
        score(sys.argv[2])


if __name__ == "__main__":
    main()
