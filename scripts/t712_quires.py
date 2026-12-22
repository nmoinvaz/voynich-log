"""T712. Does the opening tie change through a hand's quires? Plan: results/t712/plan.md.

Usage: t712_quires.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [READING [HAND]] [--mutate=NAME]
READING is ZL3b or IT2a. Hand is the reading's $H header (T668's loader), quire is ZL3b's $Q (t459 page_info).
"""
import json
import sys
from collections import defaultdict
from math import log
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t668_hands as T  # noqa: E402
from t459_hands import page_info  # noqa: E402
from t643_order import shuffled  # noqa: E402
sys.argv = ARGS

SEED, MIN_PARAS, MIN_LINES, BOOT, HET_DRAWS, SIDE = 712, 20, 50, 2000, 10000, 40
T.SEED = SEED
T.GATE_P = .05
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
T.MUTATE = MUTATE if MUTATE in ("hands", "plant") else ""
READINGS = ("ZL3b", "IT2a")
HANDS = ("1", "2", "3")
MIN_QUIRES, DRIFT_LEVEL_P = 4, .2
RAMP = (1.0, 1.74)


def quire_number(q):
    n = ord(q) - ord("A") + 1
    return 21 - n if MUTATE == "order" else n


def groups(paras, info):
    """{(hand, quire): [class strings]}: hand 1's herbal pages (section H), all pages of hands 2 and 3."""
    by = defaultdict(list)
    for s, page, hand, _ in paras:
        if hand not in HANDS or (hand == "1" and info[page]["section"] != "H"):
            continue
        by[(hand, info[page]["quire"])].append(s)
    return dict(by)


def folio_rank(info, paras):
    """Position of each (hand, quire) group's first page in the file."""
    pos = {p: i for i, p in enumerate(info)}
    first = {}
    for _, page, hand, _ in paras:
        if hand not in HANDS or (hand == "1" and info[page]["section"] != "H"):
            continue
        k = (hand, info[page]["quire"])
        first[k] = min(first.get(k, 1 << 30), pos[page])
    return first


def label(key):
    return f"{key[0]}|{key[1]}"


def ranks(v):
    if MUTATE == "rho":
        return list(v)
    idx = sorted(range(len(v)), key=lambda i: v[i])
    out = [0.0] * len(v)
    i = 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and v[idx[j + 1]] == v[idx[i]]:
            j += 1
        for k in range(i, j + 1):
            out[idx[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(x, y):
    a, b = ranks(x), ranks(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    sa = sum((u - ma) ** 2 for u in a)
    sb = sum((u - mb) ** 2 for u in b)
    if sa == 0 or sb == 0:
        return None
    return sum((u - ma) * (v - mb) for u, v in zip(a, b)) / (sa * sb) ** .5


def trend(order, logoe, rng):
    """Spearman rho with a bootstrap over quires (resampled with replacement)."""
    n = len(order)
    rho = spearman(order, logoe)
    draws = []
    for _ in range(BOOT):
        pick = [rng.randrange(n) for _ in range(n)]
        r = spearman([order[i] for i in pick], [logoe[i] for i in pick])
        if r is not None:
            draws.append(r)
    draws.sort()
    lo, hi = draws[int(.025 * len(draws))], draws[int(.975 * len(draws)) - 1]
    return dict(rho=rho, lo=lo, hi=hi, draws=len(draws), excludes=lo > 0 or hi < 0)


def het_stat(o, e, s2):
    r = sum(o) / sum(e)
    return sum((a - r * b) ** 2 / v for a, b, v in zip(o, e, s2))


def het_test(o, e, nulls, draws):
    """p of the spread of the quires' totals about a common ratio, simulated from independent shuffle nulls."""
    s2 = [_var(x) for x in nulls]
    h = het_stat(o, e, s2)
    r = sum(o) / sum(e)
    sims = []
    for i in range(draws):
        sim = [r * b + (x[i] - b) for b, x in zip(e, nulls)]
        sims.append(het_stat(sim, e, s2))
    return dict(H=h, p=T.tail(sims, h), df=len(o) - 1)


def _var(x):
    m = sum(x) / len(x)
    return sum((v - m) ** 2 for v in x) / len(x)


def call(tr, het):
    if tr["excludes"]:
        return "drift"
    if het["p"] > DRIFT_LEVEL_P:
        return "level"
    return "mixed"


def fixture():
    T.fixture()
    info = {"f1r": {"section": "H", "quire": "B"}, "f2r": {"section": "H", "quire": "A"}, "f3r": {"section": "P", "quire": "A"},
            "f4r": {"section": "B", "quire": "T"}, "f5r": {"section": "H", "quire": "B"}}
    paras = [("yoqdq", "f1r", "1", "A"), ("qoyqo", "f2r", "1", "A"), ("sqqqq", "f3r", "1", "A"),
             ("yoqdq", "f4r", "3", "B"), ("qqqqq", "f4r", None, "A"), ("yoqq", "f5r", "1", "A"), ("qdyq", "f3r", "2", "B"),
             ("qqoo", "f1r", "5", "A")]
    by = groups(paras, info)
    want = {("1", "B"): 2, ("1", "A"): 1, ("3", "T"): 1, ("2", "A"): 1}
    if {k: len(v) for k, v in by.items()} != want:
        raise ValueError(f"quire grouping fixture differs: { {k: len(v) for k, v in by.items()} }")
    if folio_rank(info, paras) != {("1", "B"): 0, ("1", "A"): 1, ("3", "T"): 3, ("2", "A"): 2}:
        raise ValueError("folio order fixture differs")
    if (quire_number("A"), quire_number("T"), quire_number("G")) != (1, 20, 7):
        raise ValueError("quire number fixture differs")
    if spearman([1, 2, 3], [3, 2, 1]) != -1 or abs(spearman([1, 1, 2], [1, 2, 3]) - 3 ** .5 / 2) > 1e-12:
        raise ValueError("spearman fixture differs")
    if abs(spearman([1, 2, 10], [1, 2, 30]) - 1) > 1e-12:
        raise ValueError("rank fixture differs")
    if spearman([1, 2, 3], [5, 5, 5]) is not None:
        raise ValueError("constant spearman fixture differs")
    tr = trend([1, 2, 3, 4, 5, 6], [0.0, .1, .2, .3, .4, .5], Random(1))
    if tr["rho"] != 1 or tr["lo"] <= 0 or not tr["excludes"]:
        raise ValueError("trend fixture differs")
    flat = trend([1, 2, 3, 4, 5, 6], [0.1, -.1, .2, -.2, .3, -.3], Random(1))
    if flat["excludes"]:
        raise ValueError("flat trend fixture differs")
    if het_stat([10, 20], [10, 10], [4, 4]) != 12.5 or het_stat([15, 15], [10, 10], [4, 4]) != 0:
        raise ValueError("heterogeneity statistic fixture differs")
    base = Random(5)
    nulls = [[base.gauss(10, 2) for _ in range(400)] for _ in range(4)]
    p_same = het_test([10, 10, 10, 10], [10] * 4, nulls, 400)["p"]
    p_diff = het_test([2, 18, 2, 18], [10] * 4, nulls, 400)["p"]
    if p_same < .5 or p_diff > .01:
        raise ValueError(f"heterogeneity test fixture differs: {p_same} {p_diff}")
    small = ["CqoyqdyHk", "qoyqdqdsk", "yoqqkdq", "dqyoqsk"] * 6
    draws = T.DRAWS
    T.DRAWS = 200
    try:
        a = T.gate_group("toy", small, 1.37)
    finally:
        T.DRAWS = draws
    if not (a["completed"] == 20 and a["target"] >= a["expected"]):
        raise ValueError("gate fixture differs")


def prep(dl, name):
    info = page_info(dl / "ivtff" / "ZL3b-n.txt")
    paras = T.paragraphs(dl / "ivtff" / f"{name}-n.txt")
    missing = sorted({p for _, p, _, _ in paras if p not in info})
    if missing:
        raise ValueError(f"pages with no ZL header: {missing}")
    by = groups(paras, info)
    return by, folio_rank(info, paras)


def in_rule(by):
    return {k: v for k, v in by.items() if len(v) >= MIN_PARAS and sum(map(len, v)) >= MIN_LINES}


def run_gate(dl, out, name, hands):
    fixture()
    ratio = T.pooled_ratio(dl / "ivtff" / "ZL3b-n.txt")
    by, _ = prep(dl, name)
    for hand in hands:
        res = dict(reading=name, hand=hand, ratio=ratio, groups={})
        for key in sorted(by, key=lambda k: k[1]):
            if key[0] != hand:
                continue
            paras = by[key]
            row = dict(paragraphs=len(paras), lines=sum(map(len, paras)), in_rule=key in in_rule(by))
            if row["in_rule"]:
                row.update(T.gate_group(label(key), paras, ratio))
            else:
                row["testable"] = False
            res["groups"][label(key)] = row
        (out / f"gate_{name}_h{hand}.json").write_text(json.dumps(res, indent=1))
        print(name, hand, {g: (v.get("detected"), v["testable"]) for g, v in res["groups"].items() if v["in_rule"]}, flush=True)


def load_gate(out, name):
    groups_, ratio = {}, None
    for hand in HANDS:
        g = json.loads((out / f"gate_{name}_h{hand}.json").read_text())
        ratio = g["ratio"]
        groups_.update(g["groups"])
    return groups_, ratio


def side_power(rows, quires, order):
    """Beside: the shift model, with each quire's total drawn from its own shuffle null plus a planted excess."""
    k = len(rows)
    res = {}
    for scen, ratios in (("ramp", [RAMP[0] + (RAMP[1] - RAMP[0]) * i / (k - 1) for i in range(k)]), ("level", [1.37] * k)):
        drift = het = 0
        for j in range(SIDE):
            o = [rows[i]["nulls"][j] + round((ratios[i] - 1) * rows[i]["exp_total"]) for i in range(k)]
            e = [r["exp_total"] for r in rows]
            tr = trend(order, [log(max(x, .5) / y) for x, y in zip(o, e)], Random(SEED + j))
            h = het_test(o, e, [r["nulls"] for r in rows], 2000)
            drift += tr["excludes"]
            het += h["p"] < .05
        res[scen] = dict(draws=SIDE, drift=drift, heterogeneous=het)
    return res


def run_score(dl, out, names):
    for name in names:
        gate, ratio = load_gate(out, name)
        by, first = prep(dl, name)
        if name == "ZL3b":
            pooled = T.pair_counts([s for v in by.values() for s in v])
            hand_sum = [sum(x) for x in zip(*(T.pair_counts(v) for v in by.values()))]
            if pooled != hand_sum:
                raise ValueError("quire groups do not add up")
        rows = {}
        for lab, g in gate.items():
            if not g["in_rule"]:
                continue
            key = tuple(lab.split("|"))
            data = by[key]
            counts, exp = T.pair_counts(data), T.expected(data)
            row = dict(hand=key[0], quire=key[1], number=quire_number(key[1]), folio=first[key], testable=g["testable"],
                       paragraphs=g["paragraphs"], lines=g["lines"], adjacent=g["adjacent"], counts=counts,
                       expected=[float(x) for x in exp], total=sum(counts), exp_total=float(sum(exp)))
            row["oe"] = row["total"] / row["exp_total"]
            if g["testable"]:
                row["p"] = T.tail(T.null_of(data, Random(SEED)), row["total"])
            rows[lab] = row
        hands = {}
        for hand in HANDS:
            ok = sorted((r for r in rows.values() if r["hand"] == hand and r["testable"] and r["total"] > 0), key=lambda r: r["number"])
            h = dict(testable=[r["quire"] for r in ok], inrule=sum(1 for r in rows.values() if r["hand"] == hand))
            if len(ok) >= 2:
                for i, r in enumerate(ok):
                    r["nulls"] = T.null_of(by[(hand, r["quire"])], Random(SEED * 1000 + int(hand) * 100 + i))
                h["het"] = het_test([r["total"] for r in ok], [r["exp_total"] for r in ok], [r["nulls"] for r in ok], HET_DRAWS)
                h["ratio"] = sum(r["total"] for r in ok) / sum(r["exp_total"] for r in ok)
                lo = [log(r["oe"]) for r in ok]
                h["trend"] = trend([r["number"] for r in ok], lo, Random(SEED))
                h["trend_folio"] = trend([r["folio"] for r in ok], lo, Random(SEED))
                if len(ok) >= MIN_QUIRES:
                    h["call"] = call(h["trend"], h["het"])
                    h["side"] = side_power(ok, [r["quire"] for r in ok], [r["number"] for r in ok])
            hands[hand] = h
        for r in rows.values():
            r.pop("nulls", None)
        calls = {h: v["call"] for h, v in hands.items() if "call" in v}
        verdict = "untestable" if not calls else "; ".join(f"hand {h} {c}" for h, c in calls.items())
        (out / f"score_{name}.json").write_text(json.dumps(dict(verdict=verdict, hands=hands, groups=rows), indent=1))
        print(name, verdict, flush=True)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def f3(x):
    return "-" if x is None else f"{x:.3f}"


def run_report(out):
    md = ["# T712: does the opening tie change through a hand's quires?\n"]
    z = out / "score_ZL3b.json"
    if z.exists():
        md.append(f"ZL3b verdict: **{json.loads(z.read_text())['verdict']}**.\n")
    for name in READINGS:
        if not all((out / f"gate_{name}_h{h}.json").exists() for h in HANDS):
            continue
        gate, ratio = load_gate(out, name)
        sp = out / f"score_{name}.json"
        score = json.loads(sp.read_text()) if sp.exists() else None
        md.append(f"## {name}: quires and power gate\n")
        md.append(f"Planted ratio {ratio:.4f}. Quires under {MIN_PARAS} paragraphs are listed and not gated.\n")
        md += table("Group Paragraphs Lines Adjacent-pairs Exact-E Planted Cut Completed Detected False Gate".split(),
                    [(g, v["paragraphs"], v["lines"], v.get("adjacent", "-"), f"{v['expected']:.1f}" if "expected" in v else "-",
                      v.get("target", "-"), v.get("cut", "-"), v.get("completed", "-"), v.get("detected", "-"), v.get("false", "-"),
                      "testable" if v["testable"] else "untestable" if v["in_rule"] else f"under {MIN_PARAS} paragraphs")
                     for g, v in gate.items()])
        if score:
            md.append(f"\n### {name}: observed per quire. Verdict: **{score['verdict']}**\n")
            md += table("Group Quire-number Folio-order Testable Total-O Total-E O/E p Raw-share Expected-share".split(),
                        [(g, v["number"], v["folio"], "yes" if v["testable"] else "no", v["total"], f"{v['exp_total']:.1f}", f"{v['oe']:.3f}",
                          f"{v['p']:.4f}" if "p" in v else "-", f"{v['total'] / v['adjacent']:.4f}", f"{v['exp_total'] / v['adjacent']:.4f}")
                         for g, v in sorted(score["groups"].items(), key=lambda kv: (kv[1]["hand"], kv[1]["number"]))])
            md.append(f"\n### {name}: trend and heterogeneity per hand\n")
            rows = []
            for h, v in score["hands"].items():
                t, tf, he = v.get("trend"), v.get("trend_folio"), v.get("het")
                rows.append((h, len(v["testable"]), ",".join(v["testable"]) or "-", f"{v['ratio']:.3f}" if he else "-",
                             f"{f3(t['rho'])} ({f3(t['lo'])} to {f3(t['hi'])})" if t else "-",
                             f"{f3(tf['rho'])} ({f3(tf['lo'])} to {f3(tf['hi'])})" if tf else "-",
                             f"{he['H']:.2f} on {he['df']} df, p {he['p']:.4f}" if he else "-", v.get("call", "needs 4 testable quires")))
            md += table("Hand Testable Quires Pooled-O/E rho-quire-number(interval) rho-folio-order(interval) Heterogeneity Call".split(), rows)
            side = [(h, s, v["side"][s]["draws"], v["side"][s]["drift"], v["side"][s]["heterogeneous"])
                    for h, v in score["hands"].items() if "side" in v for s in v["side"]]
            if side:
                md.append(f"\n### {name}: what the test could see (beside, shift model)\n")
                md += table("Hand Planted-ratios Draws Drift-called Heterogeneous-p<.05".split(),
                            [(h, "1.00 to 1.74 across the quires" if s == "ramp" else "1.37 in every quire", d, a, b) for h, s, d, a, b in side])
            md.append(f"\n### {name}: O/E per pair and quire (descriptive)\n")
            names = [f"{a}>{b}" for a, b in T.SEVEN_NAMES]
            md += table(["Group", *names],
                        [(g, *((f"{o}/{e:.1f} = {o / e:.2f}" if e else f"{o}/0") for o, e in zip(v["counts"], v["expected"])))
                         for g, v in sorted(score["groups"].items(), key=lambda kv: (kv[1]["hand"], kv[1]["number"]))])
        md.append("")
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t712.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    rest = [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    if ARGS[6] == "gate":
        run_gate(dl, out, names[0], rest[1].split(",") if len(rest) > 1 else list(HANDS))
    elif ARGS[6] == "score":
        run_score(dl, out, names)
    elif ARGS[6] == "fixture":
        fixture()
        print("fixture ok")
    else:
        run_report(out)
