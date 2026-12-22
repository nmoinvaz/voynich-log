"""T701. Do the opening pairs hold in each section a hand wrote? Plan: results/t701/plan.md.

Usage: t701_sections.py REPO BIBLES SCRIPTS DL OUTDIR gate|score|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. Hand is the reading's $H header (T668's loader), section is ZL3b's $I (t459 page_info).
"""
import json
import sys
from collections import defaultdict
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t668_hands as T  # noqa: E402
from t459_hands import page_info  # noqa: E402
sys.argv = ARGS

SEED, MIN_PARAS, MIN_LINES = 701, 30, 50
T.SEED = SEED
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
T.MUTATE = MUTATE
READINGS = ("ZL3b", "IT2a")
POOLED_HB = ("2+3", "H-B")


def section_of(info, page):
    return "H" if MUTATE == "sections" else info[page]["section"]


def groups(paras, info):
    """{(hand, section): [class strings]}: hand groups, section pools over hands, and herbal B hands 2 and 3."""
    by = defaultdict(list)
    for s, page, hand, lang in paras:
        if hand is None:
            continue
        sec = section_of(info, page)
        by[(hand, sec)].append(s)
        by[("*", sec)].append(s)
        if sec == "H" and lang == "B" and hand in ("2", "3"):
            by[POOLED_HB].append(s)
    return dict(by)


def eligible(by):
    return {k: v for k, v in by.items() if len(v) >= MIN_PARAS}


def kind(key):
    return "pooled" if key[0] == "*" or key == POOLED_HB else "hand"


def label(key):
    return f"{key[0]}|{key[1]}"


def fixture():
    T.fixture()
    info = {"f1r": {"section": "H"}, "f2r": {"section": "H"}, "f3r": {"section": "B"}, "f4r": {"section": "H"}}
    paras = [("yoqdq", "f1r", "1", "A"), ("qoyqo", "f2r", "2", "B"), ("sqqqq", "f2r", "3", "B"),
             ("yoqdq", "f3r", "2", "B"), ("qqqqq", "f4r", None, "A"), ("yoqq", "f1r", "1", "A")]
    by = groups(paras, info)
    want = {("1", "H"): 2, ("2", "H"): 1, ("3", "H"): 1, ("2", "B"): 1, ("*", "H"): 4, ("*", "B"): 1, POOLED_HB: 2}
    if {k: len(v) for k, v in by.items()} != want:
        raise ValueError(f"section grouping fixture differs: { {k: len(v) for k, v in by.items()} }")
    if sorted(eligible(by)) != []:
        raise ValueError("eligibility fixture differs")
    if len(eligible({("1", "H"): ["a"] * 30, ("1", "P"): ["a"] * 29})) != 1:
        raise ValueError("30-paragraph floor fixture differs")
    if kind(("*", "H")) != "pooled" or kind(POOLED_HB) != "pooled" or kind(("1", "H")) != "hand":
        raise ValueError("group kind fixture differs")


def call(rows):
    """Per hand, from its testable sections (the rule's order of cases)."""
    ok = {k: r for k, r in rows.items() if r["testable"]}
    if len(ok) < 2:
        return "untestable"
    low = [k for k, r in ok.items() if r["p"] < .01]
    if len(low) == len(ok):
        return "across sections"
    if low and any(r["p"] > .05 for r in ok.values()):
        return "section-bound"
    return "mixed"


def overall(per_hand):
    if all(v == "untestable" for v in per_hand.values()):
        return "untestable"
    return "; ".join(f"hand {h} {v}" for h, v in per_hand.items())


def prep(dl, name):
    info = page_info(dl / "ivtff" / "ZL3b-n.txt")
    paras = T.paragraphs(dl / "ivtff" / f"{name}-n.txt")
    missing = sorted({p for _, p, _, _ in paras if p not in info})
    if missing:
        raise ValueError(f"pages with no ZL header: {missing}")
    return groups(paras, info)


def run_gate(dl, out, names):
    fixture()
    ratio = T.pooled_ratio(dl / "ivtff" / "ZL3b-n.txt")
    for name in names:
        by = prep(dl, name)
        res = dict(reading=name, ratio=ratio, groups={})
        for key in sorted(by, key=lambda k: (kind(k), k)):
            paras = by[key]
            row = dict(kind=kind(key), paragraphs=len(paras), lines=sum(map(len, paras)), in_rule=len(paras) >= MIN_PARAS)
            if row["in_rule"] and row["lines"] >= MIN_LINES:
                row.update(T.gate_group(label(key), paras, ratio))
            else:
                row["testable"] = False
            res["groups"][label(key)] = row
        (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, {g: (v.get("detected"), v["testable"]) for g, v in res["groups"].items() if v["in_rule"]}, flush=True)


def run_score(dl, out, names):
    for name in names:
        gate = json.loads((out / f"gate_{name}.json").read_text())
        by = prep(dl, name)
        if name == "ZL3b":
            check_against_t668(by, out)
        rows = {}
        for lab, g in gate["groups"].items():
            if not g["in_rule"]:
                continue
            key = tuple(lab.split("|"))
            data = by[key]
            counts, exp = T.pair_counts(data), T.expected(data)
            row = dict(kind=g["kind"], testable=g["testable"], paragraphs=g["paragraphs"], lines=g["lines"], counts=counts,
                       expected=[float(x) for x in exp], total=sum(counts), exp_total=float(sum(exp)))
            if g["testable"]:
                row["p"] = T.tail(T.null_of(data, Random(SEED)), row["total"])
            rows[lab] = row
        hands = sorted({lab.split("|")[0] for lab, r in rows.items() if r["kind"] == "hand"})
        per_hand = {h: call({lab: r for lab, r in rows.items() if r["kind"] == "hand" and lab.split("|")[0] == h}) for h in hands}
        (out / f"score_{name}.json").write_text(json.dumps(dict(verdict=overall(per_hand), per_hand=per_hand, groups=rows), indent=1))
        print(name, overall(per_hand), flush=True)


def check_against_t668(by, out):
    """Each hand's sections add up to T668's hand: paragraphs, lines and the seven-pair total."""
    t668 = json.loads((out.parent / "t668" / "score_ZL3b.json").read_text())["groups"]
    for hand in ("1", "2", "3", "5"):
        parts = [v for (h, _), v in by.items() if h == hand]
        want = t668[hand]
        got = (len(sum(parts, [])), sum(map(len, sum(parts, []))), sum(T.total(v) for v in parts))
        if got != (want["paragraphs"], want["lines"], want["total"]):
            raise ValueError(f"hand {hand}: sections give {got}, T668 has {(want['paragraphs'], want['lines'], want['total'])}")


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def run_report(out):
    md = ["# T701: do the opening pairs hold in each section a hand wrote?\n"]
    z = out / "score_ZL3b.json"
    if z.exists():
        md.append(f"ZL3b verdict: **{json.loads(z.read_text())['verdict']}**.\n")
    for name in READINGS:
        gp, sp = out / f"gate_{name}.json", out / f"score_{name}.json"
        if not gp.exists():
            continue
        gate = json.loads(gp.read_text())
        score = json.loads(sp.read_text()) if sp.exists() else None
        md.append(f"## {name}: groups and power gate\n")
        md.append(f"Planted ratio {gate['ratio']:.4f} (T658's pooled ZL count over its exact expectation). Groups under 30 paragraphs are listed and not gated.\n")
        md += table("Group Kind Paragraphs Lines Exact-E Planted Cut Completed Detected False Gate".split(),
                    [(g, v["kind"], v["paragraphs"], v["lines"], f"{v['expected']:.1f}" if "expected" in v else "-", v.get("target", "-"), v.get("cut", "-"),
                      v.get("completed", "-"), v.get("detected", "-"), v.get("false", "-"),
                      "testable" if v["testable"] else "untestable" if v["in_rule"] else "under 30 paragraphs") for g, v in gate["groups"].items()])
        if score:
            md.append(f"\n### {name}: observed. Verdict: **{score['verdict']}**\n")
            md += table(["Hand", "Verdict"], [(h, v) for h, v in score["per_hand"].items()])
            md.append("")
            md += table(["Group", "Kind", "Testable", "Total O", "Total E", "O/E", "p"],
                        [(g, v["kind"], "yes" if v["testable"] else "no", v["total"], f"{v['exp_total']:.1f}", f"{v['total'] / v['exp_total']:.3f}",
                          f"{v['p']:.4f}" if "p" in v else "-") for g, v in score["groups"].items()])
            md.append(f"\n### {name}: O/E per pair (descriptive)\n")
            names = [f"{a}>{b}" for a, b in T.SEVEN_NAMES]
            md += table(["Group", *names], [(g, *((f"{o}/{e:.1f} = {o / e:.2f}" if e else f"{o}/0") for o, e in zip(v["counts"], v["expected"])))
                                            for g, v in score["groups"].items()])
        md.append("")
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t701.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    rest = [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    if ARGS[6] == "gate":
        run_gate(dl, out, names)
    elif ARGS[6] == "score":
        run_score(dl, out, names)
    elif ARGS[6] == "fixture":
        fixture()
        print("fixture ok")
    else:
        run_report(out)
