"""T075-T077 recount under the reviewed code's conventions, with one-step alternatives.
Usage: t1437_reviewed.py DL_DIR OUTDIR"""
import csv
import html
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
REVIEWED = {"braces": "delete", "latin_words": 30000, "min_len": 3, "glyphs": True, "ties": "ordinal",
            "topties": "seen", "minrests": 5, "t077_count": "initial+mid",
            "empty_rest": True}
SEEDS = 200


def voynich(path, braces):
    lang, out = {}, {"A": [], "B": []}
    for raw in path.read_text(encoding="utf-8").split("\n"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{[^}]*\}", "", t) if braces == "delete" else re.sub(r"\{([^}]*)\}", r"\1", t)
        words = [w for w in t.replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            out[lang[m[1]]].append(words)
    return out


def latin(path, n_words):
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", path.read_text(encoding="utf-8"), re.S):
        text = unicodedata.normalize("NFC", html.unescape(seg).lower())
        words += "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in text).split()
        if len(words) >= n_words:
            break
    words = words[:n_words]
    return [words[i:i + 8] for i in range(0, len(words), 8)]


def ranks(v, ties):
    order = sorted(range(len(v)), key=v.__getitem__)
    out = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while ties == "average" and j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2
        i = j + 1
    return out


def spearman(x, y, ties):
    if len(x) < 2:
        return math.nan
    a, b = ranks(x, ties), ranks(y, ties)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    den = math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b))
    return sum((p - ma) * (q - mb) for p, q in zip(a, b)) / den if den else math.nan


def units(word, voy, cfg):
    return GLYPH.findall(word) if voy and cfg["glyphs"] else list(word)


def mirrored(lines, voy, cfg, side):
    """side 'start': T075; side 'end': T076."""
    at, a, b, n = (0, "s", "d", 30) if side == "start" else (-1, "m", "n", 20)

    def count(words, g):
        c = Counter()
        for w in words:
            u = units(w, voy, cfg)
            if u[at] == g:
                c["".join(u[1:] if at == 0 else u[:-1])] += 1
        return c

    use = [ln for ln in lines if len(ln) >= cfg["min_len"]]
    edge = count([ln[at] for ln in use], a)
    mid = [w for ln in use for w in ln[1:-1]]
    other, same = count(mid, b), count(mid, a)
    keys = [k for k, _ in edge.most_common()]
    if cfg["topties"] == "alpha":
        keys.sort(key=lambda k: (-edge[k], k))
    keys = keys[:n]
    v = [edge[k] for k in keys]
    rb = spearman(v, [other[k] for k in keys], cfg["ties"])
    ra = spearman(v, [same[k] for k in keys], cfg["ties"])
    return {"words": sum(edge.values()), "rho_other": rb, "rho_same": ra, "diff": rb - ra,
            "rests": len(keys), "nonzero_other": sum(other[k] > 0 for k in keys),
            "nonzero_same": sum(same[k] > 0 for k in keys)}


def surplus_table(lines, voy, cfg):
    use = [ln for ln in lines if len(ln) >= cfg["min_len"]]
    key = lambda w: (units(w, voy, cfg)[0], "".join(units(w, voy, cfg)[1:]))
    ini = Counter(key(ln[0]) for ln in use)
    mid = Counter(key(w) for ln in use for w in ln[1:-1])
    every = Counter(key(w) for ln in use for w in ln)
    count = (lambda k: mid[k] + ini[k]) if cfg["t077_count"] == "initial+mid" else every.__getitem__
    rests = sorted(k for g, k in mid if g == "s" and count(("s", k)) >= 10 and count(("d", k)) >= 10
                   and (k or cfg["empty_rest"]))
    ni, nm = sum(ini.values()), sum(mid.values())
    lr = lambda g, k: math.log(((ini[(g, k)] + 0.5) / ni) / ((mid[(g, k)] + 0.5) / nm))
    return [(k, lr("s", k), lr("d", k)) for k in rests]


def matched(lines, voy, cfg):
    t = surplus_table(lines, voy, cfg)
    rho = spearman([r[1] for r in t], [r[2] for r in t], cfg["ties"]) if len(t) >= cfg["minrests"] else math.nan
    return {"rests": len(t), "rho": rho}


def d_to_s(lines):
    return [["s" + ln[0][1:] if ln[0].startswith("d") else ln[0]] + ln[1:] for ln in lines]


def half_d_to_s(lines, seed):
    rnd = random.Random(seed)
    return [["s" + ln[0][1:] if ln[0].startswith("d") and rnd.random() < 0.5 else ln[0]] + ln[1:]
            for ln in lines]


def n_to_m(lines):
    return [ln[:-1] + [ln[-1][:-1] + "m" if ln[-1].endswith("n") else ln[-1]] for ln in lines]


def run(dl, **change):
    cfg = {**REVIEWED, **change}
    voy = voynich(dl / "ivtff" / "ZL3b-n.txt", cfg["braces"])
    lat = latin(dl / "bible" / "Latin.xml", cfg["latin_words"])
    return {
        "T075": {"positive": mirrored(d_to_s(lat), False, cfg, "start"), "plain": mirrored(lat, False, cfg, "start"),
                 "A": mirrored(voy["A"], True, cfg, "start"), "B": mirrored(voy["B"], True, cfg, "start")},
        "T076": {"positive": mirrored(n_to_m(lat), False, cfg, "end"), "plain": mirrored(lat, False, cfg, "end"),
                 "A": mirrored(voy["A"], True, cfg, "end"), "B": mirrored(voy["B"], True, cfg, "end")},
        "T077": {"positive": matched(half_d_to_s(lat, 4), False, cfg), "plain": matched(lat, False, cfg),
                 "A": matched(voy["A"], True, cfg), "B": matched(voy["B"], True, cfg)},
    }


# name, path or paths, logged text, source
TARGETS = []
for task, fields, rows in (
        ("T075", ("words", "rho_other", "rho_same", "diff"),
         {"positive": "567 +0.03 +0.07 -0.04", "plain": "310 -0.75 +0.79 -1.54",
          "A": "91 +0.78 +0.81 -0.03", "B": "305 +0.61 +0.55 +0.06"}),
        ("T076", ("words", "rho_other", "rho_same", "diff"),
         {"positive": "776 -0.35 +0.25 -0.61", "plain": "584 -0.94 +0.69 -1.63",
          "A": "168 +0.10 +0.34 -0.24", "B": "442 -0.18 +0.56 -0.75"}),
        ("T077", ("rests", "rho"),
         {"positive": "2 nan", "plain": "2 nan", "A": "6 +0.83", "B": "7 +0.61"})):
    for text, values in rows.items():
        for field, value in zip(fields, values.split()):
            TARGETS.append((f"{task} {text} {field}", [(task, text, field)], value, f"results/{task.lower()}.md"))
for finding, task, text, field, value in (
        ("F073", "T075", "positive", "diff", "-0.04"), ("F073", "T075", "plain", "diff", "-1.54"),
        ("F073", "T075", "A", "diff", "-0.03"), ("F073", "T075", "B", "diff", "+0.06"),
        ("F074", "T076", "positive", "diff", "-0.61"), ("F074", "T076", "plain", "diff", "-1.63"),
        ("F074", "T076", "A", "diff", "-0.24"), ("F074", "T076", "B", "diff", "-0.75"),
        ("F075", "T077", "plain", "rests", "2"), ("F075", "T077", "A", "rho", "+0.83"),
        ("F075", "T077", "A", "rests", "6"), ("F075", "T077", "B", "rho", "+0.61"),
        ("F075", "T077", "B", "rests", "7")):
    TARGETS.append((f"{finding} {task} {text} {field}", [(task, text, field)], value, "findings.csv"))
RANGE = [("T075", v, f) for v in "AB" for f in ("rho_other", "rho_same")]
TARGETS += [("F073 rho range low", RANGE, "0.55", "findings.csv"), ("F073 rho range high", RANGE, "0.81", "findings.csv")]


def fmt(x, like):
    if isinstance(x, float) and math.isnan(x):
        return "nan"
    if "." not in like:
        return str(x)
    return f"{x:+.2f}" if like[0] in "+-" else f"{x:.2f}"


def pick(result, name, paths):
    values = [result[t][x][f] for t, x, f in paths]
    return min(values) if name.endswith("low") else max(values) if name.endswith("high") else values[0]


def calls(result):
    five, six, seven = result["T075"]["positive"], result["T076"]["positive"], result["T077"]["positive"]
    return {"T075": "passes" if five["diff"] >= 0.2 else "control-failed",
            "T076": "passes" if six["diff"] >= 0.2 else "control-failed",
            "T077": "passes" if seven["rho"] <= -0.4 else "control-failed"}


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    if isinstance(x, float):
        return None if math.isnan(x) else round(x, 6)
    return x


def main(dl, out):
    dl, out = Path(dl), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    main_run, kept = run(dl), run(dl, braces="keep")
    lat = latin(dl / "bible" / "Latin.xml", REVIEWED["latin_words"])
    draws = [matched(half_d_to_s(lat, seed), False, REVIEWED) for seed in range(SEEDS)]
    mean = sum(d["rests"] for d in draws) / SEEDS
    sd = math.sqrt(sum((d["rests"] - mean) ** 2 for d in draws) / (SEEDS - 1))
    tol = 4 * sd * math.sqrt(1 + 1 / SEEDS) + 0.5
    nan_share = sum(math.isnan(d["rho"]) for d in draws) / SEEDS

    rows = []
    for name, paths, logged, source in TARGETS:
        value = pick(main_run, name, paths)
        row = {"name": name, "source": source, "logged": logged, "recount": fmt(value, logged),
               "committed_loader": fmt(pick(kept, name, paths), logged), "tolerance": "exact", "deciding": "yes"}
        ok = row["recount"] == logged
        if name == "T077 positive rests":
            row["tolerance"] = f"draws: mean {mean:.3f} within {tol:.3f}"
            row["recount"] = f"{value} (seed 4); mean {mean:.3f}"
            ok = abs(mean - int(logged)) <= tol
        elif name == "T077 positive rho":
            row["tolerance"] = f"nan matches nan; nan in {nan_share:.3f} of {SEEDS} seeds"
        row["pass"] = "yes" if ok else "no"
        rows.append(row)
    got = calls(main_run)
    for task, call in got.items():
        rows.append({"name": f"{task} control call", "source": "findings.csv", "logged": "control-failed",
                     "recount": call, "committed_loader": calls(kept)[task], "tolerance": "exact",
                     "deciding": "yes", "pass": "yes" if call == "control-failed" else "no"})
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    alternatives = {
        "committed_loader": {"braces": "keep"}, "latin_40000_words": {"latin_words": 40000},
        "keep_short_lines": {"min_len": 2}, "eva_letters": {"glyphs": False},
        "average_tie_ranks": {"ties": "average"}, "top_ties_alphabetical": {"topties": "alpha"},
        "t077_count_all_positions": {"t077_count": "all"}, "t077_rho_from_2_rests": {"minrests": 2},
        "t077_no_empty_rest": {"empty_rest": False},
    }
    effects = {}
    for label, change in alternatives.items():
        r = run(dl, **change)
        moved = [n for n, p, logged, _ in TARGETS if fmt(pick(r, n, p), logged) != fmt(pick(main_run, n, p), logged)]
        effects[label] = {"rows_changed": len(moved), "calls": calls(r), "result": r}

    # the reviewed T077 code takes rests in set order, so tied surpluses can rank either way
    voy = voynich(dl / "ivtff" / "ZL3b-n.txt", REVIEWED["braces"])
    order = {}
    rnd = random.Random(0)
    for lang in "AB":
        table = surplus_table(voy[lang], True, REVIEWED)
        seen = set()
        for _ in range(5000):
            rnd.shuffle(table)
            seen.add(round(spearman([r[1] for r in table], [r[2] for r in table], "ordinal"), 6))
        order[lang] = {"rho_values": sorted(seen),
                       "surpluses": sorted([k, round(s, 3), round(d, 3)] for k, s, d in table)}
    hit = sum(d["rests"] >= 5 and d["rho"] <= -0.4 for d in draws)
    # exploratory: does a longer Latin text give the T077 control enough rests to run?
    longer = {}
    for size in (30000, 60000, 120000, 240000):
        text = latin(dl / "bible" / "Latin.xml", size)
        got = [matched(half_d_to_s(text, seed), False, REVIEWED) for seed in range(SEEDS)]
        rhos = [d["rho"] for d in got if not math.isnan(d["rho"])]
        longer[str(size)] = {"plain": matched(text, False, REVIEWED), "seeds_with_rho": len(rhos),
                             "seeds_passing": sum(r <= -0.4 for r in rhos),
                             "rests": sorted(Counter(d["rests"] for d in got).items()),
                             "rho_min": min(rhos, default=math.nan), "rho_max": max(rhos, default=math.nan)}
    summary = {"exploratory_t077_latin_length": longer, "reviewed": main_run, "committed_loader": kept, "alternatives": effects, "t077_order": order,
               "t077_draws": {"seeds": SEEDS, "rests_mean": mean, "rests_sd": sd, "nan_share": nan_share,
                              "rests": sorted(Counter(d["rests"] for d in draws).items()),
                              "control_passes": hit}}
    (out / "recount.json").write_text(json.dumps(clean(summary), indent=1, sort_keys=True) + "\n")
    failed = [r["name"] for r in rows if r["pass"] == "no"]
    print(f"{len(rows)} rows, {len(failed)} failed: {failed}")


main(*sys.argv[1:])
