"""T1729: does T1712's shared stroke lean hold on the twin tokens IT2a, ZL3b and GC2a read alike?

Method: results/t1729/plan.md. Statistic and null are T1712's, cells and plants T1696's, imported
unedited.

Usage: t1729.py check | align|calibration|forecast|control|score DL [--out DIR]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t442_load  # noqa: E402
import t1663  # noqa: E402
import t1679  # noqa: E402
import t1696  # noqa: E402
import t1712  # noqa: E402

SHA = {
    "scripts/t1712.py": "815e60029de475514b891e3df763fa2d6f43769e88e48794ec58e8db010ac9b9",
    "results/t1696/cells_IT2a.json": "b312c4b86561a5e6b1deeb76903d2698ff6aff4a5fc42fe3e51dc86f9a8e6c73",
    "results/t1712/score_IT2a.json": "88e92b0366a88c31a1135488d9610f275de1ca71ce24016297c0256eeba9f174",
}
ZL_SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
NAME, WITNESSES = "IT2a", ("ZL3b", "GC2a")
ALL_KINDS = ("consensus", "disagree", "unaligned")
ANY_LOCATOR = "@+*=~&/!"
t1712.NULL_SEED, t1712.CALIBRATION_SEED = 1729, 17291
t1712.FORECAST_SEED, t1712.CONTROL_SEED = 17292, 17293


def checked(name):
    path = ROOT / name
    if t1663.sha(path) != SHA[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    return path


def setup():
    for name in SHA:
        checked(name)
    t1712.setup()


def locus_lines(raw_lines, table, locators):
    """{(page, locus number): words} of T1607's paragraph lines, an unreadable word kept as None."""
    out = {}
    for raw in raw_lines:
        m = t1600.LOCUS.match(raw.rstrip("\n"))
        if not m:
            continue
        for _, _, words in t1600.load([raw], table, locators=locators, keep_places=True):
            key = (m[1], int(m[2]))
            if key in out:
                raise ValueError(f"{key}: locus twice")
            out[key] = words
    return out


def read_witness(dl, name):
    path = Path(dl) / "ivtff" / f"{name}-n.txt"
    if t1663.sha(path) != (ZL_SHA if name == "ZL3b" else t1663.SHA[name]):
        raise SystemExit(f"{name}: unexpected SHA-256")
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    return locus_lines(path.read_text(encoding="utf-8").splitlines(keepends=True), table, ANY_LOCATOR)


def classify(words, others):
    """(kind of each readable word of an IT2a line, why each witness does not align with it)."""
    places = [j for j, w in enumerate(words) if w is not None]
    why = {name: "absent" if o is None else "count" if len(o) != len(words) else None
           for name, o in others.items()}
    if any(why.values()):
        return ["unaligned"] * len(places), why
    return ["consensus" if all(o[j] == words[j] for o in others.values()) else "disagree"
            for j in places], why


def alignment(dl):
    """IT2a's pages, the kind of every word on their lines, each IT2a line's places, and witnesses."""
    pages = t1663.read_pages(dl, NAME)
    raw = (Path(dl) / "ivtff" / f"{NAME}-n.txt").read_text(encoding="utf-8").splitlines(keepends=True)
    mine = {key: words for key, words in locus_lines(raw, None, "@+").items()
            if sum(w is not None for w in words) >= 4}
    by_page = {}
    for (page, number), words in mine.items():
        by_page.setdefault(page, []).append(((page, number), words))
    witnesses = {name: read_witness(dl, name) for name in WITNESSES}
    kinds, lines = [], []
    for page, _, loaded in pages:
        rows = by_page.get(page, [])
        if [[w for w in words if w is not None] for _, words in rows] != [ws for _, _, ws in loaded]:
            raise ValueError(f"{page}: per-locus lines differ from T1607's loader")
        page_kinds = []
        for key, words in rows:
            line_kinds, why = classify(words, {n: w.get(key) for n, w in witnesses.items()})
            page_kinds.append(line_kinds)
            lines.append((key, words, why))
        kinds.append(page_kinds)
    return pages, kinds, lines, witnesses


def twin_stream(pages, kinds, index):
    """(page number, class, stratum key, label, kind) of every mid-line twin token, in T1663's order."""
    for number, (_, _, lines) in enumerate(pages):
        for (lang, _, words), line_kinds in zip(lines, kinds[number]):
            n = len(words)
            for i in range(1, n - 1):
                for cls, twin, label in index.get(words[i], ()):
                    yield number, cls, (lang, cls, twin, 5 * i // (n - 1)), label, line_kinds[i]


class Data:
    def __init__(self, dl):
        lists = t1679.twin_lists(NAME)
        self.words = t1679.used(lists)
        self.units = [(cls, k) for cls in t1696.CLASSES for k in range(len(self.words[cls]))]
        self.index = t1679.twin_index(lists)
        self.pages, self.kinds, self.lines, self.witnesses = alignment(dl)
        self.stream = list(twin_stream(self.pages, self.kinds, self.index))
        if [row[:4] for row in self.stream] != list(t1663.tokens(self.pages, self.index)):
            raise ValueError("the token stream differs from T1663's")

    def design(self, keep):
        rows = [(page, (cls, key[-2]), key, label)
                for page, cls, key, label, kind in self.stream if kind in keep]
        design = t1696.build(self.pages, rows, self.units)
        design["words"] = self.words
        return design


def record(data):
    lines = {"total": len(data.lines), "aligned": sum(not any(w.values()) for _, _, w in data.lines)}
    for name in WITNESSES:
        for reason in ("absent", "count"):
            lines[f"{name} {reason}"] = sum(w[name] == reason for _, _, w in data.lines)
    kinds = [row[4] for row in data.stream]
    tokens = {"IT2a": len(kinds), "on aligned lines": len(kinds) - kinds.count("unaligned"),
              **{k: kinds.count(k) for k in ALL_KINDS}}
    agree = dict.fromkeys(WITNESSES, 0)
    for key, words, why in data.lines:
        if any(why.values()):
            continue
        places = [j for j, w in enumerate(words) if w is not None]
        for j in places[1:-1]:
            if words[j] in data.index:
                for name in WITNESSES:
                    agree[name] += data.witnesses[name][key][j] == words[j]
    files = {NAME: {"paragraph_lines": len(data.lines), "twin_tokens": len(kinds)}}
    for name in WITNESSES:
        rows = [[w for w in words if w is not None] for words in data.witnesses[name].values()]
        rows = [r for r in rows if len(r) >= 4]
        files[name] = {"paragraph_lines": len(rows),
                       "twin_tokens": sum(w in data.index for r in rows for w in r[1:-1]),
                       "IT2a_twin_tokens_it_reads_alike": agree[name]}
    for row in files.values():
        row["share_kept"] = tokens["consensus"] / row["twin_tokens"]
    classes = {}
    for _, cls, key, _, kind in data.stream:
        row = classes.setdefault(f"class {cls} language {key[0]}", {"tokens": 0, "consensus": 0})
        row["tokens"] += 1
        row["consensus"] += kind == "consensus"
    if t1696.cells_record(data.design(ALL_KINDS)) != t1663.load_json(ROOT / "results" / "t1696",
                                                                     "cells_IT2a.json"):
        raise ValueError("T1696's committed cells are not reproduced from all tokens")
    cells = t1696.cells_record(data.design(("consensus",)))
    del cells["page_classes"]
    return {"lines": lines, "tokens": tokens, "files": files, "class_language": classes,
            "consensus_cells": cells, "abstain": not cells["products"].get("all")}


def committed(dl, out):
    """The consensus design, after its alignment record matches the committed one."""
    data = Data(dl)
    now = record(data)
    if t1663.load_json(out, "alignment.json") != now:
        raise ValueError("alignment differs from the committed file")
    if now["abstain"]:
        raise SystemExit("undecided: no page and class has two qualifying twins")
    return data


def run_align(dl, out):
    t1696.dump(out, "alignment.json", record(Data(dl)))


def run_gate(phase, dl, out):
    design = committed(dl, out).design(("consensus",))
    t1712.committed_design = lambda *_: design
    getattr(t1712, f"run_{phase}")(dl, NAME, out)


def judge_design(design):
    if not t1696.groups(design).get("all"):
        return {"none": "no page and class has two qualifying twins"}
    cells = t1696.cells_record(design)
    return {"groups": t1712.judged(design, t1712.blocks(design)), "twin_cells": cells["twin_cells"],
            "products": cells["products"], "tokens_in_strata": cells["tokens_in_strata"]}


def run_score(dl, out):
    t1712.require(out, "control", NAME)
    data = committed(dl, out)
    result = judge_design(data.design(("consensus",)))
    every = judge_design(data.design(ALL_KINDS))
    stored = json.loads(checked("results/t1712/score_IT2a.json").read_text(encoding="utf-8"))
    for k, row in every["groups"].items():
        if abs(row["observed"] - stored["groups"][k]["observed"]) > 1e-12:
            raise ValueError(f"{k}: the value on all tokens differs from T1712's")
    p = result["groups"]["all"]["p"]
    t1696.dump(out, "score_IT2a.json", {
        "consensus": result,
        "verdict": "supported" if p < t1712.ALPHA else "refuted" if p > t1712.BETA else "mixed",
        "not_deciding": {
            "disagree": judge_design(data.design(("disagree",))),
            "not_consensus": judge_design(data.design(("disagree", "unaligned"))),
            "all_tokens": every}})


def check():
    t1712.check()
    setup()
    words = ["a", "chedy", None, "daiin", "b"]
    kinds, why = classify(words, {"x": list(words), "y": ["a", "cheedy", "z", "daiin", "b"]})
    assert kinds == ["consensus", "disagree", "consensus", "consensus"] and not any(why.values())
    kinds, why = classify(words, {"x": None, "y": ["a"]})
    assert kinds == ["unaligned"] * 4 and why == {"x": "absent", "y": "count"}
    got = locus_lines(["<f1r.2,+P0>  a.che?y<->b,c\n", "<f1r.3,*P0>  a.b.c.d\n",
                       "<f1r.4,@Lc>  a.b.c.d\n"], None, "@+")
    assert got == {("f1r", 2): ["a", None, "b", "c"]}, got
    pages = [("a", {"L": "A"}, [("A", "1", ["x", "chy", "shy", "chy", "x"])])]
    index = {"chy": [("e", 0, 1)], "shy": [("e", 0, 0)]}
    rows = list(twin_stream(pages, [[["c", "c", "d", "u", "c"]]], index))
    assert [r[:4] for r in rows] == list(t1663.tokens(pages, index))
    assert [r[4] for r in rows] == ["c", "d", "u"]
    print("t1729 check passed")


def main():
    t1696.below_normal()
    args = sys.argv[1:]
    out = ROOT / "results" / "t1729"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    setup()
    if phase == "align":
        run_align(dl, out)
    elif phase == "score":
        run_score(dl, out)
    elif phase in ("calibration", "forecast", "control"):
        run_gate(phase, dl, out)
    else:
        raise SystemExit(f"unknown phase {phase}")


if __name__ == "__main__":
    main()
