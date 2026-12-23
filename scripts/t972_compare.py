"""T972: compare the replay in results/t972/replay with results/t414 and with the numbers quoted in SUMMARY.md, F462 and F463.
Usage: t972_compare.py REPO_ROOT  (writes results/t972/numbers.md and files.md)"""
import json, statistics, sys
from pathlib import Path

W = Path(sys.argv[1]); OLD = W / "results/t414"; NEW = W / "results/t972/replay"
J = lambda root, p: json.loads((root / p).read_text())


def diff(a, b, path=""):
    """Leaf differences between two JSON values: (path, old, new)."""
    if isinstance(a, dict) and isinstance(b, dict):
        return [x for k in sorted(set(a) | set(b)) for x in diff(a.get(k), b.get(k), f"{path}.{k}")]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [x for i, (u, v) in enumerate(zip(a, b)) for x in diff(u, v, f"{path}[{i}]")]
    return [] if a == b or (a != a and b != b) else [(path, a, b)]


def worst(d):
    nums = [abs(a - b) for _, a, b in d if isinstance(a, (int, float)) and isinstance(b, (int, float))]
    return f"{len(d)} leaves, max abs {max(nums):.2g}" if nums and len(nums) == len(d) else f"{len(d)} leaves, e.g. {d[0]}"


files = ["| File | Compared | Result |", "|---|---|---|"]
for f in sorted(OLD.glob("raw/*.json")) + [OLD / "bh.json", OLD / "t219_seeds.md", OLD / "part1_it2a.md", OLD / "part2_within_page.md", OLD / "part4_bh.md"]:
    rel = f.relative_to(OLD); g = NEW / rel
    if f.read_bytes() == g.read_bytes(): r = "byte-identical"
    elif f.suffix == ".json": d = diff(json.loads(f.read_text()), json.loads(g.read_text())); r = worst(d) if d else "same values"
    else: r = f"{sum(x != y for x, y in zip(f.read_text().splitlines(), g.read_text().splitlines()))} lines differ"
    files.append(f"| {rel} | whole file | {r} |")
for f in sorted(OLD.glob("boot/*.json")):
    a, b = json.loads(f.read_text()), J(NEW, f"boot/{f.name}"); na, nb = len(a["draws"]), len(b["draws"]); n = min(na, nb)
    d = diff(a["est"], b["est"], "est") + diff(a["loqo"], b["loqo"], "loqo") + diff(a["quires"], b["quires"], "quires") + diff(a["draws"][:n], b["draws"][:n], "draws")
    if na == nb: d += diff(a["summary"], b["summary"], "summary")
    files.append(f"| boot/{f.name} | est, LOQO, {n} of {na} draws{', intervals' if na == nb and na else ''} | {worst(d) if d else 'identical'} |")
old3 = {tuple(l.split("|")[1:5]): l.split("|") for l in (OLD / "part3_intervals.md").read_text().splitlines() if l.startswith("| ")}
new3 = {tuple(l.split("|")[1:5]): l.split("|") for l in (NEW / "part3_intervals.md").read_text().splitlines() if l.startswith("| ")}
same = [k for k in old3 if old3[k] == new3.get(k)]
files.append(f"| part3_intervals.md | table rows | {len(same)} of {len(old3)} identical; the rest: items {sorted({(k[0].strip(), k[2].strip()) for k in old3 if k not in same})} |")

# ---- quoted numbers
p12 = lambda v, n, t: J(NEW, f"raw/p12_{v}_{n}_{t}.json")
p1 = lambda v, i: J(NEW, f"raw/p1_{v}_item{i}.json")
boot = lambda i, v, L: J(NEW, f"boot/boot_item{i}_{v}_{L}.json")
bh = J(NEW, "bh.json"); seeds = (NEW / "t219_seeds.md").read_text()
rows = ["| Where | Number | Logged | Replayed | Match |", "|---|---|---|---|---|"]
count = [0, 0, 0]


def fmt(x, like):
    if isinstance(x, str): return x
    s = like.lstrip("+-"); nd = len(s.split(".")[1]) if "." in s else 0
    out = f"{x:.{nd}f}"
    if like.lstrip("+-").startswith("."): out = out.replace("0.", ".", 1)
    return ("+" + out) if like.startswith("+") else out


def num(where, name, logged, got):
    """logged: space-separated strings; got: list of replayed values, None for a number this run does not cover."""
    lg = logged.split(" ") if isinstance(got, list) else [logged]; got = got if isinstance(got, list) else [got]
    assert len(lg) == len(got), (name, lg, got)
    rep = [("not run" if g is None else fmt(g, l)) for l, g in zip(lg, got)]
    st = ["skip" if g is None else "yes" if r == l else "NO" for r, l, g in zip(rep, lg, got)]
    count[0] += st.count("yes"); count[1] += st.count("NO"); count[2] += st.count("skip")
    m = "NO" if "NO" in st else "not replayed" if set(st) == {"skip"} else "yes (part not replayed)" if "skip" in st else "yes"
    rows.append(f"| {where} | {name} | {' '.join(lg)} | {' '.join(rep)} | {m} |")


def ci(i, v, L, k):
    b = boot(i, v, L); full = len(b["draws"]) >= 200
    return b["summary"][k]["basic"] if full else [None, None]


def jk(i, v, L, k):
    b = boot(i, v, L); e = b["est"][k]; x = [q[k] for q in b["loqo"].values()]; g = len(x); m = sum(x) / g
    h = 1.96 * ((g - 1) / g * sum((y - m) ** 2 for y in x)) ** .5
    return [e - h, e + h]


est = lambda i, v, L, k: boot(i, v, L)["est"][k]
loqo = lambda i, v, L, k: [q[k] for q in boot(i, v, L)["loqo"].values()]
S = "SUMMARY"
T219 = lambda v, n: [p12(v, n, "T219")["result"][L]["both off"] - p12(v, n, "T219")["result"][L]["first off"] for L in "AB"]
best = lambda v, n, t: "a{}b{}".format(*p12(v, n, "T225")["result"][t]["best"])
cell = lambda v, n, L, c: p12(v, n, "T225")["result"][L]["cells"][c]

num(S, "junction bits A B", ".099 .209", [est("2", "ZL", L, "excess") for L in "AB"])
num(S, "echo peak", ".053", est("6", "ZL", "AB", "peak"))
num(S, "m excess", ".142", est("8", "ZL", "AB", "m_line"))
m = {v: next(x for x in bh["item8"][v]["rows"] if x["glyph"] == "m") for v in ("ZL", "IT2a")}
num(S, "m stem z", "2.58", m["ZL"]["z"])
num(S, "T326 combined z", "1.02", p1("ZL", 5)["rule"]["voynich_comb"])
num(S + " 1", "ZL both-first A B", ".85 .54", T219("ZL", "whole"))
num(S + " 1", "ZL best A, bits, best B, bits", "a2b1 .142 a1b1 .239", [best("ZL", "whole", "A"), cell("ZL", "whole", "A", "a2b1"), best("ZL", "whole", "B"), cell("ZL", "whole", "B", "a1b1")])
num(S + " 1; F462", "IT2a both-first A B", ".65 .43", T219("IT2a", "whole"))
num(S + " 1; F462", "IT2a best A, bits, best B, bits", "a2b1 .125 a1b1 .240", [best("IT2a", "whole", "A"), cell("IT2a", "whole", "A", "a2b1"), best("IT2a", "whole", "B"), cell("IT2a", "whole", "B", "a1b1")])
num(S + " 1", "IT2a controls pick", "a1b0 a0b0", [best("IT2a", "whole", "Model 4"), best("IT2a", "whole", "Latin")])
num(S + " 1", "within page ZL both-first", ".98 .65", T219("ZL", "page"))
num(S + " 1", "within page ZL best and bits", "a2b1 .080 a1b1 .215", [best("ZL", "page", "A"), cell("ZL", "page", "A", "a2b1"), best("ZL", "page", "B"), cell("ZL", "page", "B", "a1b1")])
num(S + " 1", "within page IT2a both-first", ".66 .57", T219("IT2a", "page"))
num(S + " 1", "within page IT2a A a2b1, a0b1, B best and bits", ".054 .053 a1b1 .210", [cell("IT2a", "page", "A", "a2b1"), cell("IT2a", "page", "A", "a0b1"), best("IT2a", "page", "B"), cell("IT2a", "page", "B", "a1b1")])
num(S + " 1; F462", "A core link fall, % ZL IT2a", "44 57", [100 * (1 - cell(v, "page", "A", "a2b1") / cell(v, "whole", "A", "a2b1")) for v in ("ZL", "IT2a")])
num(S + " 1; F462", "IT2a A a2b1 lead over a0b1, bits", ".001", cell("IT2a", "page", "A", "a2b1") - cell("IT2a", "page", "A", "a0b1"))
pick = lambda v, L: sum(q["pick_both"] for q in boot("1", v, L)["loqo"].values())
num(S + " 1; F463", "LOQO B picks ZL, of; IT2a, of", "7 9 8 9", [pick("ZL", "B"), len(boot("1", "ZL", "B")["loqo"]), pick("IT2a", "B"), len(boot("1", "IT2a", "B")["loqo"])])
num(S + " 1; F463", "LOQO A picks ZL IT2a (of 11)", "11 11", [pick("ZL", "A"), pick("IT2a", "A")])
flip = lambda v: " ".join(q for q, x in boot("1", v, "B")["loqo"].items() if x["a1b0"] > x["a1b1"])
num(S + " 1; F463", "quires whose removal lets a1b0 beat a1b1, ZL", "E G", flip("ZL").split())
num(S + " 1; F463", "same, IT2a", "T", flip("IT2a"))
sr = {tuple(c.strip() for c in l.split("|")[1:3]): [c.strip() for c in l.split("|")[3:6]] for l in seeds.splitlines() if l.startswith("| ") and "quire T" in l}
for v, mean in (("ZL", ".25"), ("IT2a", ".24")):
    r = sr[(v, "B without quire T")]
    num(S + " 1; F463", f"B without quire T, {v}: mean over 5 seeds, SD", f"{mean} .04", [float(r[1]), float(r[2])])
num(S + " 2", "ZL junction A, interval, B, interval", ".099 .078 .101 .209 .193 .234", [x for L in "AB" for x in [est("2", "ZL", L, "excess"), *ci("2", "ZL", L, "excess")]])
num(S + " 2", "IT2a junction A, interval, B, interval", ".079 .051 .084 .195 .175 .219", [x for L in "AB" for x in [est("2", "IT2a", L, "excess"), *ci("2", "IT2a", L, "excess")]])
num(S + " 2", "ZL same-glyph O/E A, interval, B, interval", ".63 .56 .69 .75 .70 .82", [x for L in "AB" for x in [est("2", "ZL", L, "same_oe"), *ci("2", "ZL", L, "same_oe")]])
num(S + " 2", "IT2a same-glyph O/E A, interval, B, interval", ".69 .61 .76 .86 .81 .96", [x for L in "AB" for x in [est("2", "IT2a", L, "same_oe"), *ci("2", "IT2a", L, "same_oe")]])
K3 = ("end -> F given rest", "end -> rest given F", "end -> next core | next F")
num(S + " 3", "ZL direction z A(3) B(3)", "6.04 3.03 2.61 11.79 5.12 5.70", [p1("ZL", 3)["result"][L][k] for L in "AB" for k in K3])
num(S + " 3", "IT2a direction z A(3) B(3)", "5.76 2.78 3.27 11.12 4.42 5.47", [p1("IT2a", 3)["result"][L][k] for L in "AB" for k in K3])
for L, a, b in (("A", ".014 .009 .020", ".016 -.001 .032"), ("B", ".017 .013 .020", ".018 .004 .033")):
    for k, lg in (("end_F_given_rest", a), ("end_rest_given_F", b)):
        num(S + " 3", f"ZL {L} {k}, jackknife", lg.replace("-.", "-0."), [est("3", "ZL", L, k), *jk("3", "ZL", L, k)])
num(S + " 3", "IT2a A, B bits", ".013 .014 .016 .016", [est("3", "IT2a", L, k) for L in "AB" for k in ("end_F_given_rest", "end_rest_given_F")])
for v, lg in (("ZL", "-0.011 -0.043 .021 -0.004 -0.020 .012"), ("IT2a", "-0.009 -0.032 .015 .002 -0.009 .012")):
    num(S + " 4", f"{v} break excess A, jackknife, B, jackknife", lg, [x for L in "AB" for x in [est("4", v, L, "break_excess"), *jk("4", v, L, "break_excess")]])
x = [est("4", v, L, "inline_excess_same_n") for v in ("ZL", "IT2a") for L in "AB"]
num(S + " 4", "in-line junction at break n, range", ".10 .27", [min(x), max(x)])
num(S + " 4", "ZL opening O/E A, interval, B, interval", ".41 .29 .52 .64 .50 .75", [x for L in "AB" for x in [est("4", "ZL", L, "opening_above_oe"), *ci("4", "ZL", L, "opening_above_oe")]])
num(S + " 4", "IT2a opening O/E A, interval, B, interval", ".40 .24 .52 .62 .49 .74", [x for L in "AB" for x in [est("4", "IT2a", L, "opening_above_oe"), *ci("4", "IT2a", L, "opening_above_oe")]])
I5 = p1("IT2a", 5)
pk = I5["result"]["planted line key | opening -> words 3-5"]
num(S + " 5; F462", "IT2a combined z; planted z A B", ".17 24.6 32.5".replace(".17", "0.17"), [I5["rule"]["voynich_comb"], pk["zA"], pk["zB"]])
num(S + " 5", "negatives at z >= 3, of", "0 6", [I5["rule"]["negatives_at_3"], I5["rule"]["n_negatives"]])
for v, L, lg in (("ZL", "A", ".0007 -0.0038 .0052"), ("ZL", "B", ".0009 -0.0026 .0044"), ("IT2a", "A", "-0.0002 -0.0051 .0047"), ("IT2a", "B", ".0003 -0.0027 .0034")):
    num(S + " 5", f"{v} {L} excess, jackknife", lg, [est("5", v, L, "excess"), *jk("5", v, L, "excess")])
for name, lg in (("planted line key", ".025 .047"), ("weaker key (k/t only)", ".004 .010")):
    x = [r[f"mi{L}"] - r[f"null{L}"] for v in ("ZL", "IT2a") for L in "AB" for r in [p1(v, 5)["result"][f"{name} | opening -> words 3-5"]]]
    num(S + " 5", f"{name} excess, range over readings and layouts", lg, [min(x), max(x)])
num(S + " 5", "k/t-only key excess in A, ZL IT2a", ".0059 .0044", [(lambda r: r["miA"] - r["nullA"])(p1(v, 5)["result"]["weaker key (k/t only) | opening -> words 3-5"]) for v in ("ZL", "IT2a")])
num(S + " 6", "ZL peak, interval (1,000 draws)", ".053 .028 .088", [est("6", "ZL", "AB", "peak"), None, None])
num(S + " 6", "IT2a peak, interval", ".053 .026 .096", [est("6", "IT2a", "AB", "peak"), None, None])
low = lambda v: [q for q, x in boot("6", v, "AB")["loqo"].items() if x["peak"] < .05]
num(S + " 6", "ZL quires whose removal puts peak under .05", "H M", low("ZL"))
num(S + " 6", "IT2a quires whose removal puts peak under .05", "C M O Q S", low("IT2a"))
num(S + " 6", "ZL O/E d=0, interval", "1.098 1.071 1.153", [est("6", "ZL", "AB", "oe0"), None, None])
num(S + " 6", "IT2a O/E d=0, interval", "1.105 1.070 1.167", [est("6", "IT2a", "AB", "oe0"), None, None])
t358 = [x for x in bh["item6"] if x["task"] == "T358"]
num(S + " 6", "T358 BH adjusted p, ZL IT2a; looks", "2e-12 2e-12 14", [f"{x['p_adj']:.0e}" for x in t358] + [len(bh["item6"])])
num(S + " 6", "looks failing BH", "T343-ZL T343-IT2a T356-ZL T356-IT2a T371-IT2a", [f"{x['task']}-{x['trans']}" for x in bh["item6"] if not x["bh_pass"]])


def R(v, n, L): return [p12(v, n, "T367")["result"][f"Voynich {L}"][k] for k in ("R_es", "R_ee", "R_ss")]


num(S + " 7", "ZL R A(3) B(3)", ".18 .09 .11 .18 .06 .09", R("ZL", "whole", "A") + R("ZL", "whole", "B"))
num(S + " 7; F462", "IT2a R A(3) B(3)", ".17 .09 .11 .18 .06 .11", R("IT2a", "whole", "A") + R("IT2a", "whole", "B"))
num(S + " 7", "within page ZL R", ".18 .07 .09 .18 .055 .08", R("ZL", "page", "A") + R("ZL", "page", "B"))
num(S + " 7", "within page IT2a R", ".16 .063 .075 .18 .055 .10", R("IT2a", "page", "A") + R("IT2a", "page", "B"))
floor = lambda v, n, L, k: p12(v, n, "T367")["rule"][L][k]["lo"] / 1.5
num(S + " 7", "within page floors: ZL B end-end, IT2a A end-end", ".047 .056", [floor("ZL", "page", "B", "R_ee"), floor("IT2a", "page", "A", "R_ee")])
num(S + " 7", "within page ZL-join A start-start, floor", ".060 .065", [R("ZL-join", "page", "A")[2], floor("ZL-join", "page", "A", "R_ss")])
num(S + " 7", "jackknife B end-end ZL, IT2a", "-0.001 .128 .017 .111", jk("7", "ZL", "B", "R_ee") + jk("7", "IT2a", "B", "R_ee"))
num(S + " 7", "floors B end-end ZL, IT2a", ".047 .049", [floor(v, "whole", "B", "R_ee") for v in ("ZL", "IT2a")])
num(S + " 7", "jackknife ZL B start-start, floor", ".046 .134 .056", jk("7", "ZL", "B", "R_ss") + [floor("ZL", "whole", "B", "R_ss")])
num(S + " 8", "ZL m excess, interval", ".142 .085 .196", [est("8", "ZL", "AB", "m_line"), None, None])
num(S + " 8", "IT2a m excess, interval", ".152 .094 .207", [est("8", "IT2a", "AB", "m_line"), None, None])
x = loqo("8", "ZL", "AB", "m_line") + loqo("8", "IT2a", "AB", "m_line")
num(S + " 8", "LOQO m excess range, both readings", ".109 .168", [min(x), max(x)])
num(S + " 8", "m stem excess ZL IT2a; adjusted p ZL IT2a; z ZL IT2a", "+.015 +.016 .021 .0044 2.6 3.1", [m[v]["excess"] for v in m] + [m[v]["adj_up"] for v in m] + [m[v]["z"] for v in m])
num(S + " 8", "glyph tests ZL IT2a", "25 23", [len(bh["item8"][v]["rows"]) for v in m])
num(S + " 8", "m stem interval ZL, IT2a", ".001 .028 .003 .032", [None] * 4)


def adj_without(v, key):
    rs = [x for x in bh["item8"][v]["rows"] if x["glyph"] not in ("b", "c", "ckh")]; ps = sorted(x[key] for x in rs); p = m[v][key]
    return min(q * len(ps) / i for i, q in enumerate(ps, 1) if q >= p)


num(S, "m adjusted p without b, c, ckh: ZL one-sided, two-sided, IT2a", ".028 .038 .007", [adj_without("ZL", "p_up"), adj_without("ZL", "p_two"), adj_without("IT2a", "p_up")])
for v, lg in (("ZL", ".017 .008 .025"), ("IT2a", ".016 .009 .023")):
    num(S + " 9", f"{v} bits, jackknife", lg, [est("9", v, "AB", "next_cmi_excess"), *jk("9", v, "AB", "next_cmi_excess")])
for v, a, b in (("ZL", ".779 .775 .792", ".808 .789 .822"), ("IT2a", ".773 .763 .780", ".805 .783 .820")):
    num(S + " 10", f"{v} end lock A, interval", a, [est("10", v, "A", "end_lock"), *ci("10", v, "A", "end_lock")])
    num(S + " 10", f"{v} end lock B, interval", b, [est("10", v, "B", "end_lock"), *ci("10", v, "B", "end_lock")])
num(S, "failed bootstrap a0b0: estimate, percentile interval", ".079 .32 1.29", [est("1", "ZL", "A", "a0b0"), None, None])

(W / "results/t972/numbers.md").write_text("\n".join(rows) + "\n")
(W / "results/t972/files.md").write_text("\n".join(files) + "\n")
print(f"yes {count[0]}, NO {count[1]}, not replayed {count[2]}")
