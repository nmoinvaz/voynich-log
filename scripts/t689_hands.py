"""T689. Are items 1 (word parts) and 3 (first glyph first) shared by every hand? Plan: results/t689/plan.md.

Usage: t689_hands.py REPO BIBLES SCRIPTS DL OUTDIR PHASE READING [--mutate=NAME]
PHASE: fixture | sizes | repro | resample | score | loqo | report.   READING: ZL3b or IT2a.
Items run through T389's own functions (t389_panel.item1, item3), unchanged. A hand's pages are cut from the layouts those
functions read (scorecard.structure for item 1, t325.build paragraphs for item 3). Hand is the page's $H header in the reading read.
"""
import hashlib
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t389_panel as P  # noqa: E402
import t414_load as LD  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, FLOOR, DRAWS, GATE_HITS = 689, 4000, 20, 16
HANDS = ("1", "2", "3", "5")
CELLS = [("1", "A"), ("2", "B"), ("3", "B"), ("5", "B"), ("3", "A")]
ONLY = next((a.split("=")[1] for a in ARGS if a.startswith("--cell=")), "")  # e.g. --cell=2/B: resample, score and loqo run that cell only
LOGGED = {  # T389 stage 1 (ZL3b) and T414 SUMMARY (IT2a): item 1 gain, T225 best cell and value; item 3 z's
    "ZL3b": {"1": {"A": dict(gain=.8482965169933885, best=[2, 1], best_v=.14242844441207625),
                   "B": dict(gain=.5412274389477061, best=[1, 1], best_v=.2392790507756266)},
             "3": {"A": dict(f_given_rest=6.0441855742728405, rest_given_f=3.0250462956380706),
                   "B": dict(f_given_rest=11.786554719428628, rest_given_f=5.1212021263456275)}},
    "IT2a": {"1": {"A": dict(gain=.65, best=[2, 1], best_v=.125), "B": dict(gain=.43, best=[1, 1], best_v=.240)},
             "3": {"A": dict(f_given_rest=5.76, rest_given_f=2.78), "B": dict(f_given_rest=11.12, rest_given_f=4.42)}}}
TOL = {"ZL3b": 1e-9, "IT2a": None}  # IT2a rows are logged to the digits shown only


def hand_of(hdr, page):
    h = hdr.get(page, {}).get("H")
    if MUTATE == "hands" and h is not None:
        h = "1"
    return h


def base(repo, reading):
    LD.use("IT2a" if reading == "IT2a" else "ZL")
    rows, hdr = P.zl_lines(repo), P.headers(repo)
    B = dict(rows=rows, hdr=hdr, S={}, ids={}, P={})
    for lang in "AB":
        S = P.structure(lang)
        seq, last = [], None
        for lg, pg, *_ in rows:
            if lg != lang:
                continue
            if pg != last:
                seq.append(pg)
                last = pg
        if len(seq) != len(S):
            raise ValueError(f"page list differs from structure() in {lang}")
        B["S"][lang], B["ids"][lang] = S, seq
        B["P"][lang] = P.T.build(rows, lang, hdr)
    return B


def pages_of(B, hand, lang):
    return {p for p in B["ids"][lang] if hand_of(B["hdr"], p) == hand}


def cut(B, lang, pages):
    S = [pg for pid, pg in zip(B["ids"][lang], B["S"][lang]) if pid in pages]
    PP = [p for p in B["P"][lang] if p["page"] in pages]
    return S, PP


def nwords(S):
    return sum(len(ln) for pg in S for para in pg for ln in para)


def nadj(S):
    return sum(len(ln) - 1 for pg in S for para in pg for ln in para)


def memo(f):
    seen = {}

    def g(T, *a, **k):
        key = (id(T), a, tuple(sorted(k.items())))
        if key not in seen:
            seen[key] = (T, f(T, *a, **k))
        return seen[key][1]
    return g


def run_items(S, PP):
    """The panel's own item 1 and item 3 on one language's cut. The two functions loop over A and B, so the cut is passed twice;
    the core calls are memoized so the second pass is not recomputed (same function, same arguments, same output)."""
    keep = (P.ratios, P.grid, P.LR.sep)
    P.ratios, P.grid, P.LR.sep = (memo(f) for f in keep)
    try:
        r1 = P.item1(dict(S=dict(A=S, B=S)))["res"]["A"]
        r3 = P.item3(dict(P=dict(A=PP, B=PP)))["res"]["A"]
    finally:
        P.ratios, P.grid, P.LR.sep = keep
    return {"1": dict(r1, positive=bool(r1["t219"] and r1["t225"])), "3": dict(r3, positive=bool(r3["pos"]))}


def fixture():
    B = dict(hdr={"f1r": {"H": "1"}, "f2r": {"H": "2"}, "f3r": {"H": "2"}, "f4r": {}, "f5r": {"H": "3"}},
             ids={"A": ["f1r", "f4r", "f5r"], "B": ["f2r", "f3r"]},
             S={"A": [["a"], ["b"], ["c"]], "B": [["d"], ["e"]]},
             P={"A": [{"page": "f1r"}, {"page": "f4r"}, {"page": "f5r"}], "B": [{"page": "f2r"}, {"page": "f3r"}]})
    if pages_of(B, "1", "A") != {"f1r"} or pages_of(B, "2", "B") != {"f2r", "f3r"} or pages_of(B, "1", "B"):
        raise ValueError("hand grouping fixture differs")
    S, PP = cut(B, "A", {"f1r", "f5r"})
    if S != [["a"], ["c"]] or [p["page"] for p in PP] != ["f1r", "f5r"]:
        raise ValueError("cut fixture differs")
    if hand_of(B["hdr"], "f4r") is not None:
        raise ValueError("a page with no hand must stay without a hand")
    toy = [[[[("a", "b"), ("c",)], [("d",)]]]]
    if nwords(toy) != 3 or nadj(toy) != 1:
        raise ValueError("size fixture differs")


def check_cells(B, reading):
    """Hand-by-language page counts must be the ones read from the headers before any item was run."""
    got = {(h, lang): len(pages_of(B, h, lang)) for h, lang in CELLS}
    want = {"ZL3b": {("1", "A"): 112, ("2", "B"): 46, ("3", "B"): 28, ("5", "B"): 7, ("3", "A"): 2}}.get(reading)
    if want and got != want:
        raise ValueError(f"cell page counts differ: {got}")


def run_sizes(B, out, reading):
    res = {}
    for h, lang in CELLS:
        S, PP = cut(B, lang, pages_of(B, h, lang))
        res[f"{h}/{lang}"] = dict(pages=len(S), words=nwords(S), lines=sum(len(para) for pg in S for para in pg), adjacent=nadj(S),
                                  paragraphs=len(PP), scored=nadj(S) >= FLOOR)
    pooled = {lang: dict(pages=len(B["ids"][lang]), words=nwords(B["S"][lang]), adjacent=nadj(B["S"][lang])) for lang in "AB"}
    skipped = {lang: [p for p in B["ids"][lang] if hand_of(B["hdr"], p) is None] for lang in "AB"}
    (out / f"sizes_{reading}.json").write_text(json.dumps(dict(cells=res, pooled=pooled, no_hand=skipped), indent=1))
    print(reading, {k: (v["words"], v["adjacent"], v["scored"]) for k, v in res.items()}, flush=True)


def close(a, b, tol):
    return abs(a - b) <= tol


def run_repro(B, out, reading):
    """Pooled values through this code, every page cut in, against the logged ones. Stops on a difference."""
    res, bad = {}, []
    for lang in "AB":
        S, PP = cut(B, lang, set(B["ids"][lang]))
        if S != B["S"][lang] or PP != B["P"][lang]:
            raise ValueError("the all-pages cut differs from the layout")
        r = run_items(S, PP)
        res[lang] = r
        for item, want in LOGGED[reading].items():
            for key, v in want[lang].items():
                got = r[item][key]
                if key == "best":
                    ok = list(got) == v
                elif reading == "ZL3b":
                    ok = close(got, v, 1e-9)
                else:
                    ok = close(got, v, .0051 if key in ("gain", "f_given_rest", "rest_given_f") else .0006)
                if not ok:
                    bad.append((item, lang, key, got, v))
    (out / f"repro_{reading}.json").write_text(json.dumps(dict(ok=not bad, bad=bad, values=res), indent=1, default=str))
    print(reading, "repro", "ok" if not bad else f"DIFFERS {bad}", flush=True)
    if bad:
        raise SystemExit(f"{reading}: pooled values differ from the logged ones; stop and report")


def cells():
    return [(h, lang) for h, lang in CELLS if not ONLY or ONLY == f"{h}/{lang}"]


def tag():
    return "_" + ONLY.replace("/", "") if ONLY else ""


def need_frozen(out):
    f = out / "plan.sha256"
    if not f.exists():
        raise SystemExit("plan.md is not frozen (plan.sha256 missing)")
    if f.read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    for r in ("ZL3b", "IT2a"):
        rep = out / f"repro_{r}.json"
        if rep.exists() and not json.loads(rep.read_text())["ok"]:
            raise SystemExit("repro failed")


def run_resample(B, out, reading):
    """Exploratory: random page sets of the cell's language (pages with a hand) at the cell's word count, pooled effect."""
    need_frozen(out)
    sizes = json.loads((out / f"sizes_{reading}.json").read_text())["cells"]
    res = {}
    for h, lang in cells():
        key = f"{h}/{lang}"
        if not sizes[key]["scored"]:
            continue
        pool = [p for p in B["ids"][lang] if hand_of(B["hdr"], p) is not None]
        wc = {p: nwords(cut(B, lang, {p})[0]) for p in pool}
        rng, hits, rows = random.Random(SEED), defaultdict(int), []
        for d in range(DRAWS):
            order = pool[:]
            rng.shuffle(order)
            pick, n = set(), 0
            for p in order:
                if n >= sizes[key]["words"]:
                    break
                pick.add(p)
                n += wc[p]
            r = run_items(*cut(B, lang, pick))
            for it in ("1", "3"):
                hits[it] += r[it]["positive"]
            rows.append(dict(pages=len(pick), words=n, gain=r["1"]["gain"], best=r["1"]["best"], f=r["3"]["f_given_rest"],
                             rf=r["3"]["rest_given_f"], p1=r["1"]["positive"], p3=r["3"]["positive"]))
            print(reading, key, d, rows[-1], flush=True)
        res[key] = dict(draws=DRAWS, found={it: hits[it] for it in ("1", "3")},
                        gate={it: hits[it] >= GATE_HITS for it in ("1", "3")}, rows=rows)
    (out / f"resample_{reading}{tag()}.json").write_text(json.dumps(res, indent=1, default=str))


def run_score(B, out, reading):
    need_frozen(out)
    sizes = json.loads((out / f"sizes_{reading}.json").read_text())["cells"]
    res = {}
    for h, lang in cells():
        key = f"{h}/{lang}"
        S, PP = cut(B, lang, pages_of(B, h, lang))
        r = run_items(S, PP)
        res[key] = dict(sizes[key], items=r)
        print(reading, key, {it: (r[it]["positive"], round(r[it].get("gain", r[it].get("f_given_rest")), 3)) for it in r}, flush=True)
    (out / f"score_{reading}{tag()}.json").write_text(json.dumps(res, indent=1, default=str))


def run_loqo(B, out, reading):
    """Exploratory: each scored cell with one quire left out at a time."""
    need_frozen(out)
    sizes = json.loads((out / f"sizes_{reading}.json").read_text())["cells"]
    res = {}
    for h, lang in cells():
        key = f"{h}/{lang}"
        if not sizes[key]["scored"]:
            continue
        pages = pages_of(B, h, lang)
        quires = sorted({B["hdr"][p].get("Q") for p in pages})
        rows = {}
        for q in quires:
            keep = {p for p in pages if B["hdr"][p].get("Q") != q}
            r = run_items(*cut(B, lang, keep))
            rows[q] = dict(dropped=len(pages) - len(keep), gain=r["1"]["gain"], best=r["1"]["best"], p1=r["1"]["positive"],
                           f=r["3"]["f_given_rest"], rf=r["3"]["rest_given_f"], p3=r["3"]["positive"])
            print(reading, key, q, rows[q], flush=True)
        res[key] = rows
    (out / f"loqo_{reading}{tag()}.json").write_text(json.dumps(res, indent=1, default=str))


def call(cells):
    ok = {k: v for k, v in cells.items() if v is not None}
    if len(ok) < 2:
        return "untestable"
    pos = [k for k, v in ok.items() if v]
    if len(pos) == len(ok):
        return "shared"
    if len(pos) == 1:
        return "one hand's"
    return "mixed"


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def merged(out, phase, reading):
    res = {}
    for f in sorted(out.glob(f"{phase}_{reading}_*.json")):
        res.update(json.loads(f.read_text()))
    return res


def run_report(out):
    md = ["# T689 · Are items 1 and 3 shared by every hand?\n"]
    for reading in ("ZL3b", "IT2a"):
        f = out / f"score_{reading}.json"
        if not f.exists():
            continue
        sc = json.loads(f.read_text())
        rs, lq = merged(out, "resample", reading), merged(out, "loqo", reading)
        md.append(f"## {reading}: item 1, word parts (T219 both-off minus first-off, bar .30; T225 best cell needs a>=1 and b>=1)\n")
        md += table(["Cell (hand/language)", "Words", "Adjacent pairs", "Scored", "T219 gain", "T225 best (bits)", "Positive", "Size-matched pooled draws positive"],
                    [(k, v["words"], v["adjacent"], "yes" if v["scored"] else "below floor", f"{v['items']['1']['gain']:+.2f}",
                      f"a{v['items']['1']['best'][0]}b{v['items']['1']['best'][1]} {v['items']['1']['best_v']:+.3f}",
                      "yes" if v["items"]["1"]["positive"] else "no", f"{rs[k]['found']['1']}/{DRAWS}" if k in rs else "—") for k, v in sc.items()])
        md.append(f"\n## {reading}: item 3, first glyph first (z of end to first glyph given rest, bar 3 and above the reverse)\n")
        md += table(["Cell (hand/language)", "z end>first given rest", "z end>rest given first", "Positive", "Size-matched pooled draws positive"],
                    [(k, f"{v['items']['3']['f_given_rest']:.2f}", f"{v['items']['3']['rest_given_f']:.2f}",
                      "yes" if v["items"]["3"]["positive"] else "no", f"{rs[k]['found']['3']}/{DRAWS}" if k in rs else "—") for k, v in sc.items()])
        md.append("\n### Exploratory call (size-matched draws as the gate; the rule has no plant for these items, so this is not the rule's verdict)\n")
        calls = []
        for it in ("1", "3"):
            cells = {k: (v["items"][it]["positive"] if v["scored"] and rs.get(k, {}).get("gate", {}).get(it) else None) for k, v in sc.items()}
            calls.append((it, ", ".join(f"{k} {'+' if v else '−' if v is not None else 'n/a'}" for k, v in cells.items()), call(cells)))
        md += table(["Item", "Cells (+ positive, − negative, n/a not gated)", "Call"], calls)
        md.append(f"\n## {reading}: leave one quire out (exploratory)\n")
        rows = []
        for k, q in lq.items():
            flips1 = [n for n, v in q.items() if v["p1"] != sc[k]["items"]["1"]["positive"]]
            flips3 = [n for n, v in q.items() if v["p3"] != sc[k]["items"]["3"]["positive"]]
            g, f = [v["gain"] for v in q.values()], [v["f"] for v in q.values()]
            rows.append((k, len(q), f"{min(g):+.2f} to {max(g):+.2f}", ", ".join(flips1) or "none", f"{min(f):.2f} to {max(f):.2f}", ", ".join(flips3) or "none"))
        md += table(["Cell", "Quires", "Item 1 gain range", "Quires whose removal flips item 1", "Item 3 z range", "Quires whose removal flips item 3"], rows)
        md.append("")
    (out / "t689.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    repo, out = Path(ARGS[1]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase = ARGS[6]
    P.setup(ARGS[1], ARGS[2], ARGS[4])
    fixture()
    if phase == "fixture":
        print("fixture ok")
    elif phase == "report":
        run_report(out)
    else:
        reading = ARGS[7]
        t0 = time.time()
        B = base(repo, reading)
        check_cells(B, reading)
        {"sizes": run_sizes, "repro": run_repro, "resample": run_resample, "score": run_score, "loqo": run_loqo}[phase](B, out, reading)
        print(f"{reading} {phase} {time.time() - t0:.0f}s", flush=True)
