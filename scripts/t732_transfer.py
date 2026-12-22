"""T732. Do GC2a's words at ZL's drawing gaps carry the restart pairs? Plan: results/t732/plan.md.

Usage: t732_transfer.py REPO BIBLES SCRIPTS DL OUTDIR fixture|inventory|gate|score|report [READING] [--mutate=NAME]
The pairs are T721's ZL3b post-stem pairs (the gap positions are ZL's). A pair maps to a reading when the lines of both words have the
same token count in ZL and in that reading and both words read as EVA letters there. Statistic, null and gate are T721's.
"""
import json
import re
import sys
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t721_post as T  # noqa: E402
import t637_openings as gc  # noqa: E402
import vx  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t658_screen import classify  # noqa: E402
sys.argv = ARGS

B, G = T.B, T.G
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, DRAWS, TRIALS = 732, T.DRAWS, T.TRIALS
HITS = 15 if MUTATE == "cut" else 16
LEVEL, RATIO = .05, 1.37
READINGS = ("ZL3b", "IT2a", "GC2a")
EVA = re.compile("[a-z]+")


def zl_records(path):
    """T328's line reader with locus keys and each kept word's index among the line's tokens."""
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        ws, gaps, idx, words, g, pos = [], [], [], [], False, 0
        for x in t.split("."):
            if x == "GAP":
                g = True
            elif EVA.fullmatch(x):
                ws.append(vx.glyphs(x))
                gaps.append(g and bool(ws[:-1]))
                idx.append(pos)
                words.append(x)
                g = False
                pos += 1
            elif x.strip():
                pos += 1
        if ws and lang.get(m[1]):
            out.append(dict(key=(m[1], int(m[2])), line=(lang[m[1]], m[1], ws, gaps, start, end), idx=idx, words=words, ntok=pos,
                            tilde="<~>" in m[4]))
    return out


def zl_pairs(recs):
    """T343's post-stem pairs with the locus keys and token indexes of both words."""
    out = []
    for i in range(1, len(recs)):
        a, b = recs[i - 1], recs[i]
        la, lb = a["line"], b["line"]
        if la[1] != lb[1] or lb[4] or la[5]:
            continue
        ga = next((k for k, g in enumerate(la[3]) if g), None)
        gb = next((k for k, g in enumerate(lb[3]) if g), None)
        if ga is not None and gb is not None:
            out.append(dict(page=lb[1], ka=a["key"], kb=b["key"], ia=a["idx"][ga], ib=b["idx"][gb], wa=a["words"][ga], wb=b["words"][gb],
                            row=(lb[1], classify(la[2][ga][0]), classify(lb[2][gb][0]))))
    return out


def token_words(path, conversion):
    _, rows = gc.iv.read(path)
    out = {}
    for loc in rows:
        if not loc["ltype"].startswith("P"):
            continue
        key = loc["page"], loc["num"]
        if key in out:
            raise ValueError("duplicate locus")
        out[key] = [gc.iv.eva_word(t, conversion) if conversion else "".join(t) for t in loc["toks"]]
    return out


def mapped(pairs, ntok, other, tilde):
    """(rows, reasons): pairs of the other reading mapped through equal token counts and readable words."""
    rows, why = [], {"lines": 0, "unequal": 0, "unreadable": 0, "tilde": 0, "differs": 0}
    for p in pairs:
        ka, kb = p["ka"], p["kb"]
        if ka in tilde or kb in tilde:
            why["tilde"] += 1
            continue
        if ka not in other or kb not in other:
            why["lines"] += 1
            continue
        if MUTATE != "loose" and (len(other[ka]) != ntok[ka] or len(other[kb]) != ntok[kb]):
            why["unequal"] += 1
            continue
        ia, ib = (p["ia"] - 1, p["ib"] - 1) if MUTATE == "index" else (p["ia"], p["ib"])
        if ia >= len(other[ka]) or ib >= len(other[kb]):
            why["unequal"] += 1
            continue
        wa, wb = other[ka][ia], other[kb][ib]
        if not (EVA.fullmatch(wa) and EVA.fullmatch(wb)):
            why["unreadable"] += 1
            continue
        rows.append((p["page"], classify(vx.glyphs(wa)[0]), classify(vx.glyphs(wb)[0])))
    return rows, why


def load(dl, repo):
    recs = zl_records(dl / "ivtff/ZL3b-n.txt")
    pairs = zl_pairs(recs)
    ntok = {r["key"]: r["ntok"] for r in recs}
    tilde = {r["key"] for r in recs if r["tilde"]}
    gc.shares.old.vx.setup(repo, dl)
    conv = gc.mapping.tables()["GC"]
    gc.fixture(conv)
    toks = {"ZL3b": token_words(dl / "ivtff/ZL3b-n.txt", None), "IT2a": token_words(dl / "ivtff/IT2a-n.txt", None),
            "GC2a": token_words(dl / "ivtff/GC2a-n.txt", conv)}
    post = T.rows_of(lines(dl / "ivtff/ZL3b-n.txt"))[0]
    if [p["row"] for p in pairs] != post:
        raise ValueError("pairs differ from T721's")
    return pairs, ntok, tilde, toks


def subsets(pairs, ntok, tilde, toks):
    """Per pair: its row in each reading, or None. Mapped sets M (ZL and GC2a) and M3 (also IT2a)."""
    per, why = {}, {}
    for name in ("ZL3b", "IT2a", "GC2a"):
        out, w = [], {"lines": 0, "unequal": 0, "unreadable": 0, "tilde": 0, "differs": 0}
        for p in pairs:
            r, ww = mapped([p], ntok, toks[name], tilde)
            for k in w:
                w[k] += ww[k]
            if name == "ZL3b" and r and (toks[name][p["ka"]][p["ia"]], toks[name][p["kb"]][p["ib"]]) != (p["wa"], p["wb"]):
                raise ValueError("ZL token index differs from T328's word")
            if name == "ZL3b" and r and r[0] != p["row"]:
                raise ValueError("self-mapped row differs")
            out.append(r[0] if r else None)
        per[name], why[name] = out, w
    m = [i for i in range(len(pairs)) if per["GC2a"][i] is not None and per["ZL3b"][i] is not None]
    m3 = [i for i in m if per["IT2a"][i] is not None]
    return per, why, m, m3


def fixture():
    T.fixture()
    mk = lambda ka, ia, kb, ib, wa, wb: dict(page="f1r", ka=ka, kb=kb, ia=ia, ib=ib, wa=wa, wb=wb)
    k1, k2, k3, k4 = ("f1r", 1), ("f1r", 2), ("f1r", 3), ("f1r", 4)
    c = classify
    ntok = {k1: 4, k2: 3, k3: 3, k4: 3}
    other = {k1: ["qo", "chy", "dy", "y"], k2: ["a", "ol", "sh"], k3: ["a", "ol"], k4: ["o", "?", "d"]}
    pairs = [mk(k1, 2, k2, 1, "dy", "ol"), mk(k1, 1, k3, 1, "chy", "ol"), mk(k1, 1, k4, 1, "chy", "ol"), mk(k2, 2, k4, 2, "sh", "d")]
    rows, why = mapped(pairs, ntok, other, set())
    exp = [("f1r", c(vx.glyphs("dy")[0]), c(vx.glyphs("ol")[0])), ("f1r", c(vx.glyphs("sh")[0]), c(vx.glyphs("d")[0]))]
    if rows != exp or why["unequal"] != 1 or why["unreadable"] != 1:
        raise ValueError(f"mapping fixture differs: {rows} {why}")
    r2, w2 = mapped(pairs[:1], ntok, other, {k2})
    if r2 or w2["tilde"] != 1:
        raise ValueError("tilde fixture differs")
    r3, w3 = mapped(pairs[:1], ntok, {k1: other[k1]}, set())
    if r3 or w3["lines"] != 1:
        raise ValueError("missing-line fixture differs")
    if verdict(True, .04, 1.1, 1.5) != "carries" or verdict(True, .04, .9, 1.5) != "mixed" or verdict(True, .05, 1.1, 1.5) != "does not carry" \
            or verdict(False, .001, 2, 1.5) != "untestable":
        raise ValueError("verdict fixture differs")


def verdict(testable, p, lo, ref_oe):
    if not testable:
        return "untestable"
    if p >= LEVEL:
        return "does not carry"
    return "carries" if lo > 1 else "mixed"


def run_gate(rows, out, name):
    by = B.strata(rows)
    rng = Random(SEED)
    null, e, mean, sd = T.null_check(by, rng)
    target = int(e * RATIO + .5)
    n = sum(len(a) for a, _ in by.values())
    cut = next((x for x in range(n + 1) if B.T.tail(null, x) < LEVEL), None)
    fresh = [B.exchanged(by, rng) for _ in range(TRIALS)]
    false = sum(B.T.tail(null, B.total(f)) < LEVEL for f in fresh)
    done = found = 0
    trials = []
    for f in fresh:
        text, ok = G.plant(f, target, rng)
        B.check_plant(f, text)
        hit = bool(ok and B.T.tail(null, B.total(text)) < LEVEL)
        done += ok
        found += hit
        trials.append(dict(completed=bool(ok), planted=B.total(text), detected=hit))
    res = dict(reading=name, pairs=n, pages=len(by), expected=e, null_mean=mean, null_sd=sd, ratio=RATIO, target=target, cut=cut,
               completed=done, detected=found, false=false, testable=found >= HITS, trials=trials)
    (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1))
    print(name, {k: v for k, v in res.items() if k != "trials"}, flush=True)


def stat(rows):
    by = B.strata(rows)
    null = B.null_of(by, Random(SEED))
    o, e = B.total(by), sum(B.expected(by))
    lo, hi = T.bootstrap(by, SEED)
    tab = T.pair_tab(by, T.SEVEN)
    same = T.pair_tab(by, [(c, c) for c in T.CODES])
    return dict(n=sum(len(a) for a, _ in by.values()), pages=len(by), total=o, expected=e, oe=o / e if e else None, p=B.T.tail(null, o), lo=lo, hi=hi,
                counts=[t[0] for t in tab], exp_by_pair=[t[1] for t in tab], same=[(c, *t) for c, t in zip(T.CODES, same)])


def sets(dl, repo):
    pairs, ntok, tilde, toks = load(dl, repo)
    per, why, m, m3 = subsets(pairs, ntok, tilde, toks)
    return pairs, per, why, m, m3


def rows_for(pairs, per, name, idx):
    return [pairs[i]["row"] if name == "ZL3b" else per[name][i] for i in idx]


def run_inventory(dl, repo, out):
    pairs, per, why, m, m3 = sets(dl, repo)
    md = [f"ZL3b post-stem pairs (T721): {len(pairs)}, on {len({p['page'] for p in pairs})} pages.\n",
          "| Reading | Mapped | Lines missing | Unequal token count | Unreadable word | ZL line has <~> |", "|---|---:|---:|---:|---:|---:|"]
    for n in READINGS:
        w = why[n]
        md.append(f"| {n} | {sum(r is not None for r in per[n])} | {w['lines']} | {w['unequal']} | {w['unreadable']} | {w['tilde']} |")
    md += ["", f"M (mapped in ZL3b and GC2a): {len(m)} pairs on {len({pairs[i]['page'] for i in m})} pages. "
           f"M3 (also mapped in IT2a): {len(m3)} pairs on {len({pairs[i]['page'] for i in m3})} pages.", ""]
    (out / "inventory.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def run_gates(dl, repo, out, name):
    pairs, per, why, m, m3 = sets(dl, repo)
    idx = m3 if name == "IT2a" else m
    rows = rows_for(pairs, per, name, idx)
    run_gate(rows, out, name)


def run_score(dl, repo, out):
    pairs, per, why, m, m3 = sets(dl, repo)
    allz = list(range(len(pairs)))
    res = {}
    for label, name, idx in (("ZL3b all", "ZL3b", allz), ("ZL3b on M", "ZL3b", m), ("GC2a on M", "GC2a", m), ("ZL3b on M3", "ZL3b", m3),
                             ("IT2a on M3", "IT2a", m3), ("GC2a on M3", "GC2a", m3)):
        res[label] = stat(rows_for(pairs, per, name, idx))
    res["M"], res["M3"], res["pairs"] = len(m), len(m3), len(pairs)
    gate = json.loads((out / "gate_GC2a.json").read_text())
    if gate["pairs"] != len(m):
        raise ValueError("gate pairs differ from M")
    res["gate"] = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in READINGS if (out / f"gate_{n}.json").exists()}
    g = res["GC2a on M"]
    res["verdict"] = verdict(gate["testable"], g["p"], g["lo"], res["ZL3b on M"]["oe"])
    (out / "score.json").write_text(json.dumps(res, indent=1))
    print(res["verdict"], g["total"], round(g["expected"], 1), g["p"], flush=True)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def run_report(out):
    s = json.loads((out / "score.json").read_text())
    g = s["GC2a on M"]
    md = ["# T732: do GC2a's words at ZL's drawing gaps carry the restart pairs?\n",
          f"Verdict: **{s['verdict']}**. GC2a on the {s['M']} mapped pairs: {g['total']} of the seven pairs against {g['expected']:.1f} expected "
          f"(O/E {g['oe']:.2f}, interval {g['lo']:.2f} to {g['hi']:.2f}, p {g['p']:.4f}).\n"]
    inv = out / "inventory.md"
    if inv.exists():
        md += ["## Mapping\n", inv.read_text()]
    md.append("## Power gate (exchanged data only)\n")
    md += table(["Reading", "Pairs", "Pages", "Exact E", "Null sd", "Cut (p < .05)", "Planted total", "Completed", "Detected of 20", "False of 20", "Gate"],
                [(n, x["pairs"], x["pages"], f"{x['expected']:.2f}", f"{x['null_sd']:.2f}", x["cut"], x["target"], x["completed"], x["detected"],
                  x["false"], "testable" if x["testable"] else "untestable") for n, x in s["gate"].items()]) + [""]
    md.append("## Observed\n")
    md += table(["Reading and subset", "Pairs", "Pages", "Total O", "Total E", "O/E", "Interval", "p"],
                [(k, s[k]["n"], s[k]["pages"], s[k]["total"], f"{s[k]['expected']:.1f}", f"{s[k]['oe']:.2f}", f"{s[k]['lo']:.2f} to {s[k]['hi']:.2f}",
                  f"{s[k]['p']:.4f}") for k in ("ZL3b all", "ZL3b on M", "GC2a on M", "ZL3b on M3", "IT2a on M3", "GC2a on M3")]) + [""]
    names7 = [f"{a}>{b}" for a, b in T.SEVEN_NAMES]
    md.append("### O/E per pair (descriptive)\n")
    md += table(["Reading and subset", *names7], [(k, *((f"{o}/{e:.1f} = {o / e:.2f}" if e else f"{o}/0") for o, e in zip(s[k]["counts"], s[k]["exp_by_pair"])))
                                                  for k in ("ZL3b on M", "GC2a on M", "ZL3b on M3", "IT2a on M3", "GC2a on M3")]) + [""]
    md.append("### Same-glyph pairs (descriptive)\n")
    keys = ("ZL3b on M", "GC2a on M", "IT2a on M3")
    md += table(["Class", *(f"{k} O/E" for k in keys)],
                [(c, *((f"{x[1]}/{x[2]:.1f} = {x[1] / x[2]:.2f}" if x[2] >= 1 else f"{x[1]}/{x[2]:.1f}") for x in (s[k]["same"][i] for k in keys)))
                 for i, c in enumerate(T.CODES)]) + [""]
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t732.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    repo, dl, out = Path(ARGS[1]).resolve(), Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase, rest = ARGS[6], [a for a in ARGS[7:] if not a.startswith("--")]
    if phase == "fixture":
        fixture()
        print("fixture ok")
    elif phase == "inventory":
        fixture()
        run_inventory(dl, repo, out)
    elif phase == "gate":
        fixture()
        run_gates(dl, repo, out, rest[0])
    elif phase == "score":
        run_score(dl, repo, out)
    else:
        run_report(out)
