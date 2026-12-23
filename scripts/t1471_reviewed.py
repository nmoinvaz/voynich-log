"""T1471 under the reviewed code's convention, with each unstated step switched back in turn.

Imports only this task's own t1471_recount. Writes reviewed.json, checks.csv and unstated.csv.
Usage: t1471_reviewed.py OUTDIR
"""
import collections
import csv
import json
import math
import pathlib
import random
import re
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import t1471_recount as own  # noqa: E402

PERMS, DRAWS, TARGET_DRAWS = 5000, 100, 20
CODE = {"loci": "P", "words": "alpha", "panels": "merged", "runs": "one", "cap": 4,
        "sheets": "complete", "s2pool": "all", "floor": True, "plant": "units",
        "ctl_perms": 500, "neg_bar": 0.9, "not_tied": 1, "hand_min": 3}
# step: (planned value, what the code does)
STEPS = {
    "loci": ("all", "paragraph loci only (P types)"),
    "words": ("plan", "a word with anything but a-z (apostrophes too) is dropped"),
    "panels": ("separate", "foldout panels merge into one page per folio side; fRos is left out"),
    "runs": ("every", "only words with exactly one run of the glyph are tokens"),
    "cap": (None, "run lengths are capped at 4"),
    "sheets": ("plan", "complete four-page sheets of one language by $F halves, every page 30+ words, "
                       "central sheet left out, built from ZL for both transcriptions"),
    "s2pool": ("common", "S2 permutes i residuals over every qualifying i page, not only pages with both"),
    "floor": (False, "a planted length is kept within 1-4"),
    "plant": ("all", "only pages of the listed sheets (S1) or qualifying pages (S2) are planted"),
    "ctl_perms": (5000, "controls use 500 permutations (20 draws)"),
    "neg_bar": (0.8, "the negative control needs a share of 0.90, not 0.80"),
    "not_tied": (2, "not tied is z < 1, not z < 2"),
    "hand_min": (0, "a hand is listed with 3 or more pages"),
}
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def clean_words(text, rule):
    if rule == "plan":
        return own.words_of(text)
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
    return [w for w in text.split(".") if re.fullmatch(r"[a-z]+", w)]


def side_of(name):
    m = re.match(r"f(\d+[rv])", name)
    return "f" + m[1] if m else None


def parse(tr, cfg):
    """Pages in file order, each with its header variables and words."""
    pages = {}
    merged = cfg["panels"] == "merged"
    path = own.DATA / own.FILES[tr]
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head = re.match(r"<(f\w+)>\s", line)
        if head:
            key = side_of(head[1]) if merged else head[1]
            variables = dict(re.findall(r"\$(\w)=(\w+)", line))
            if key and key not in pages:
                pages[key] = {"var": variables, "words": [], "panels": {}}
            if key:
                pages[key]["panels"][head[1]] = variables.get("L")
            continue
        locus = re.match(r"<(f\w+)\.\d+,[@+*=~&]?(\w+)>\s*(.*)", line)
        if not locus or (cfg["loci"] == "P" and not locus[2].startswith("P")):
            continue
        key = side_of(locus[1]) if merged else locus[1]
        if key:
            lang = pages[key]["panels"][locus[1]]
            pages[key]["words"] += [(lang, w) for w in clean_words(locus[3], cfg["words"])]
    return pages


def complete_sheets(cfg):
    zl = parse("ZL", {**cfg, "panels": "merged", "loci": "P"})
    quires = []
    for p in zl.values():
        if p["words"] and p["var"]["Q"] not in quires:
            quires.append(p["var"]["Q"])
    halves = collections.defaultdict(dict)
    for name, p in zl.items():
        var = p["var"]
        if not p["words"] or "B" not in var or var.get("F", "-") not in "abcdefuvwxyz":
            continue
        halves[var["Q"], var["B"]][var["F"] in "uvwxyz", name[-1]] = name
    out = {}
    for key, d in halves.items():
        if len(d) != 4:
            continue
        four = [d[False, "r"], d[False, "v"], d[True, "r"], d[True, "v"]]
        langs = {zl[n]["var"].get("L", "?") for n in four}
        if len(langs) != 1 or min(len(zl[n]["words"]) for n in four) < 30:
            continue
        if ord(zl[four[2]]["var"]["P"]) - ord(zl[four[1]]["var"]["P"]) == 1:
            continue
        fr, fv, sr, sv = four
        out[langs.pop(), key] = [(fr, sr), (fr, sv), (fv, sr), (fv, sv)]
    return out


def sheet_pairs(pages, layout, cfg):
    if cfg["sheets"] == "complete":
        return {k: v for (lang, k), v in complete_sheets(cfg).items() if lang == layout}
    listed = {n: {"var": p["var"], "words": [w for _, w in p["words"]]} for n, p in pages.items()}
    return own.partner_pairs(listed, layout)


def tokens(pages, layout, glyph, cfg):
    out = []
    for name, page in pages.items():
        for lang, word in page["words"]:
            if lang != layout:
                continue
            w = tuple(GLYPH.findall(word))
            found = [m.span() for m in re.finditer("1+", "".join("1" if g == glyph else "0" for g in w))]
            if cfg["runs"] == "one" and len(found) != 1:
                continue
            for a, b in found:
                n = b - a if cfg["cap"] is None else min(cfg["cap"], b - a)
                out.append((name, w[:a] + ("#",) + w[b:], n))
    return out


def residuals(toks, lengths):
    return own.residuals(toks, lengths)


def score_s2(pages, res_e, res_i, rng, perms, pool):
    if pool == "common":
        common = set(res_e) & set(res_i)
        res_e = {p: res_e[p] for p in res_e if p in common}
        res_i = {p: res_i[p] for p in res_i if p in common}
    names = list(res_i)
    both = [i for i, n in enumerate(names) if n in res_e]
    x = [res_e[names[i]] for i in both]
    y = [res_i[n] for n in names]
    groups = own.strata(pages, names)
    stat = lambda v: statistics.correlation(x, [v[i] for i in both])
    observed = stat(y)
    mean_x = statistics.fmean(x)
    xc = [v - mean_x for v in x]
    ssx = math.sumprod(xc, xc)
    null = []
    for _ in range(perms):
        v = own.shuffled(y, groups, rng)
        sub = [v[i] for i in both]
        mean_v = statistics.fmean(sub)
        vc = [a - mean_v for a in sub]
        null.append(math.sumprod(xc, vc) / math.sqrt(ssx * math.sumprod(vc, vc)))
    sd = statistics.pstdev(null)
    z = (observed - statistics.fmean(null)) / (sd or 1e-9)
    return {"units": len(both), "stat": observed, "z": z}


def score_s1(pages, res, pairs, rng, perms):
    saved, own.PERMS = own.PERMS, perms
    try:
        return own.score_s1(pages, res, pairs, rng)
    finally:
        own.PERMS = saved


def plant(toks, lengths, unit_of, signs, rng, cfg):
    out = []
    for (name, _, _), n in zip(toks, lengths):
        unit = unit_of(name)
        if unit in signs and rng.random() < 0.15:
            n += signs[unit]
            if cfg["floor"]:
                n = min(4, max(1, n))
        out.append(n)
    return out


def control(pages, toks, pairs, test, positive, tag, cfg):
    rng = random.Random(tag)
    glyphs = own.GLYPHS if test == "S2" else test[-1]
    res = [own.frame_shuffle(toks[g], rng) for g in glyphs]
    if positive:
        if test == "S2":
            unit_of = lambda p: p
            units = (set().union(*(residuals(toks[g], res[k]) for k, g in enumerate(glyphs)))
                     if cfg["plant"] == "units" else {t[0] for g in glyphs for t in toks[g]})
        else:
            sheet_of = {p: k for k, v in pairs.items() for pair in v for p in pair}
            if cfg["plant"] == "all":
                sheet_of = {t[0]: (pages[t[0]]["var"].get("Q"), pages[t[0]]["var"].get("B"))
                            for t in toks[test[-1]]}
            unit_of = sheet_of.get
            units = set(sheet_of.values())
        signs = {u: rng.choice((-1, 1)) for u in sorted(units, key=str)}
        res = [plant(toks[g], res[k], unit_of, signs, rng, cfg) for k, g in enumerate(glyphs)]
    res = [residuals(toks[g], res[k]) for k, g in enumerate(glyphs)]
    if test == "S2":
        return score_s2(pages, res[0], res[1], rng, cfg["ctl_perms"], cfg["s2pool"])["z"]
    return score_s1(pages, res[0], pairs, rng, cfg["ctl_perms"])["z"]


def run(cfg):
    out = {"sheets": {}, "voynich": {}, "hands": {}, "controls": {}, "calls": {}}
    for tr in own.FILES:
        pages = parse(tr, cfg)
        for layout in own.LAYOUTS:
            pairs = sheet_pairs(pages, layout, cfg)
            out["sheets"][layout] = len(pairs)
            toks = {g: tokens(pages, layout, g, cfg) for g in own.GLYPHS}
            res = {g: residuals(toks[g], [t[2] for t in toks[g]]) for g in own.GLYPHS}
            for g in own.GLYPHS:
                by_hand = collections.defaultdict(list)
                for name, r in res[g].items():
                    by_hand[pages[name]["var"].get("H", "-")].append(r)
                out["hands"][f"{tr} {layout} {g}"] = {
                    h: [statistics.fmean(v), len(v)] for h, v in sorted(by_hand.items())
                    if len(v) >= cfg["hand_min"]}
            for test in ("S1 e", "S1 i", "S2"):
                key = f"{tr} {layout} {test}"
                rng = random.Random(f"voynich {key}")
                out["voynich"][key] = (
                    score_s2(pages, res["e"], res["i"], rng, PERMS, cfg["s2pool"]) if test == "S2"
                    else score_s1(pages, res[test[-1]], pairs, rng, PERMS))
                for arm, positive in (("neg", False), ("pos", True)):
                    zs = [control(pages, toks, pairs, test, positive, f"{key} {arm} {d}", cfg)
                          for d in range(DRAWS)]
                    hits = sum(z >= 3 if positive else z < 2 for z in zs)
                    out["controls"][f"{key} {arm}"] = {
                        "hits": hits, "share": hits / DRAWS,
                        "mean_z": statistics.fmean(zs), "sd_z": statistics.stdev(zs)}
    for layout in own.LAYOUTS:
        for test in ("S1 e", "S1 i", "S2"):
            keys = [f"{tr} {layout} {test}" for tr in own.FILES]
            gates = {k: out["controls"][f"{k} neg"]["share"] >= cfg["neg_bar"]
                     and out["controls"][f"{k} pos"]["share"] >= 0.8 for k in keys}
            out.setdefault("gates", {}).update(gates)
            reads = ["tied" if out["voynich"][k]["z"] >= 3 else
                     "not tied" if out["voynich"][k]["z"] < cfg["not_tied"] else "undecided" for k in keys]
            out["calls"][f"{layout} {test}"] = (
                "control-failed" if not all(gates.values()) else
                reads[0] if reads[0] == reads[1] else
                f"undecided (ZL {reads[0]}, IT2a {reads[1]})")
    return out


def share_se(hits_t, n_t, hits_o, n_o):
    p, q = hits_t / n_t, hits_o / n_o
    if p in (0, 1) or q in (0, 1):
        bar = (hits_t + hits_o + 1) / (n_t + n_o + 2)
        p = q = bar
    return math.sqrt(p * (1 - p) / n_t + q * (1 - q) / n_o)


def read_report(path):
    rep = {"controls": {}, "voynich": {}, "hands": {}}
    for line in path.read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.split("|")[1:-1]]
        if len(c) == 6 and c[5] in ("pass", "FAIL"):
            key = f"{c[0]} {c[1]} {c[2].replace(' e-i', '')}"
            for arm, cell in (("neg", c[3]), ("pos", c[4])):
                share, mean = re.match(r"([\d.]+) \(([+-][\d.]+)\)", cell).groups()
                rep["controls"][f"{key} {arm}"] = (share, mean)
            rep["controls"][key] = c[5]
        elif len(c) == 6 and c[2].startswith("S"):
            key = f"{c[0]} {c[1]} {c[2].split(':')[0]}"
            rep["voynich"][key] = (c[3].split()[0], c[4].removeprefix("r = "), c[5])
        elif len(c) == 4 and c[0] in ("ZL", "IT"):
            rep["hands"][f"{c[0]} {c[1]} {c[2]}"] = {
                h: (m, n) for h, m, n in re.findall(r"hand (\S+): ([+-][\d.]+) \((\d+)\)", c[3])}
        m = re.search(r"Sheets: (\d+) \(Counter\(\{'A': (\d+), 'B': (\d+)\}\)\)", line)
        if m:
            rep["sheets"] = m.groups()
        if line.startswith("Verdict: "):
            rep["calls"] = dict(x.split(": ", 1) for x in line[9:].rstrip(".").split("; "))
    return rep


def checks(rep, got):
    rows = []

    def exact(name, target, value):
        rows.append([name, target, value, "exact", "yes" if str(target) == str(value) else "no"])

    def printed(name, target, value, digits):
        shown = f"{value:+.{digits}f}" if str(target)[0] in "+-" else f"{value:.{digits}f}"
        exact(name, target, shown)

    def within(name, target, value, tol, digits):
        ok = abs(float(target) - value) <= tol
        rows.append([name, target, f"{value:.{digits + 1}f}", f"{tol:.3f}", "yes" if ok else "no"])

    def z_tol(z, half=0.005):
        return 4 * math.sqrt(2 * (1 + z * z / 2) / PERMS) + half

    def share_row(name, target, cell):
        hits_t = round(float(target) * TARGET_DRAWS)
        tol = 4 * share_se(hits_t, TARGET_DRAWS, cell["hits"], DRAWS) + 0.005
        within(name, target, cell["share"], tol, 2)

    exact("sheets", rep["sheets"][0], got["sheets"]["A"] + got["sheets"]["B"])
    exact("sheets A", rep["sheets"][1], got["sheets"]["A"])
    exact("sheets B", rep["sheets"][2], got["sheets"]["B"])
    for key, (units, stat, z) in rep["voynich"].items():
        mine = got["voynich"][key]
        exact(f"{key} units", units, mine["units"])
        printed(f"{key} {'r' if 'S2' in key else 'statistic'}", stat, mine["stat"],
                len(stat.split(".")[1]))
        within(f"{key} z", z, mine["z"], z_tol(float(z)), 2)
    for key, hands in rep["hands"].items():
        exact(f"{key} hands listed", " ".join(sorted(hands)), " ".join(sorted(got["hands"][key])))
        for h, (mean, n) in hands.items():
            value, count = got["hands"][key].get(h, (math.nan, 0))
            exact(f"{key} hand {h} pages", n, count)
            printed(f"{key} hand {h} mean", mean, value, 3)
    for key, cell in rep["controls"].items():
        if key.endswith((" neg", " pos")):
            mine = got["controls"][key]
            share_row(f"{key} share", cell[0], mine)
            se = mine["sd_z"] * math.sqrt(1 / TARGET_DRAWS + 1 / DRAWS)
            within(f"{key} mean z", cell[1], mine["mean_z"], 4 * se + 0.05, 1)
        else:
            exact(f"{key} gate", cell, "pass" if got["gates"][key] else "FAIL")
    for key, call in rep["calls"].items():
        name = key.replace(" e-i", "")
        exact(f"call {name}", call, got["calls"][name])
    for tr, r_text, z_text in (("ZL", "+0.22", "3.07"), ("IT", "+0.20", "2.96")):
        mine = got["voynich"][f"{tr} B S2"]
        printed(f"F459 {tr} B r", r_text, mine["stat"], 2)
        within(f"F459 {tr} B z", z_text, mine["z"], z_tol(float(z_text)), 2)
    plants = [got["controls"][f"{tr} {l} S1 {g} pos"] for tr in own.FILES for l in "AB" for g in "ei"]
    share_row("F459 sheet plant low", "0.00", min(plants, key=lambda c: c["share"]))
    share_row("F459 sheet plant high", "0.60", max(plants, key=lambda c: c["share"]))
    counts = sorted([got["sheets"]["A"], got["sheets"]["B"]])
    exact("F459 sheets per layout", "15-19", f"{counts[0]}-{counts[1]}")
    exact("F459 B e-i controls", "pass pass", " ".join(
        "pass" if got["gates"][f"{tr} B S2"] else "FAIL" for tr in own.FILES))
    exact("F459 A e-i controls fail", "FAIL", "pass" if all(
        got["gates"][f"{tr} A S2"] for tr in own.FILES) else "FAIL")
    return rows


def effect(base, other):
    """What changes against the code's reading when one step is switched back."""
    parts = []
    if base["sheets"] != other["sheets"]:
        parts.append(f"sheets A/B {base['sheets']['A']}/{base['sheets']['B']} -> "
                     f"{other['sheets']['A']}/{other['sheets']['B']}")
    for name, label in (("units", "unit counts"), ("stat", "statistics")):
        n = sum(round(v[name], 4) != round(other["voynich"][k][name], 4) for k, v in base["voynich"].items())
        if n:
            parts.append(f"{n} of 12 {label} change")
    worst = max(base["voynich"], key=lambda k: abs(base["voynich"][k]["z"] - other["voynich"][k]["z"]))
    delta = other["voynich"][worst]["z"] - base["voynich"][worst]["z"]
    if abs(delta) > 0.005:
        parts.append(f"largest z change {delta:+.2f} ({worst})")
    n = sum(base["gates"][k] != other["gates"][k] for k in base["gates"])
    if n:
        parts.append(f"{n} of 12 control gates flip")
    changed = [f"{k}: {other['calls'][k]}" for k in base["calls"] if base["calls"][k] != other["calls"][k]]
    if changed:
        parts.append("calls change (" + "; ".join(changed) + ")")
    n = sum(set(v) != set(other["hands"][k]) for k, v in base["hands"].items())
    if n:
        parts.append(f"{n} hand lists change")
    return "; ".join(parts) or "none"


def main(outdir):
    outdir = pathlib.Path(outdir)
    base = run(CODE)
    (outdir / "reviewed.json").write_text(json.dumps(base, indent=1, sort_keys=True) + "\n")
    report = read_report(pathlib.Path(__file__).parent.parent / "results/t419c/t419c.md")
    rows = checks(report, base)
    with open(outdir / "checks.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["name", "T419", "recount", "tolerance", "pass"])
        writer.writerows(rows)
    print(len(rows), "checks;", sum(r[4] == "no" for r in rows), "fail", flush=True)
    for r in rows:
        if r[4] == "no":
            print(" ", *r, sep=" | ")
    with open(outdir / "unstated.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["step", "reviewed_code", "plan_value", "effect_of_plan_value"])
        for step, (planned, text) in STEPS.items():
            text_effect = effect(base, run({**CODE, step: planned}))
            writer.writerow([step, text, "no cap" if planned is None else planned, text_effect])
            print(step, "->", text_effect, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
