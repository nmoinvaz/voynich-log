"""T1584: compare the raw outputs with the logged files and write rows.csv and checks.csv."""
import csv
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results/t1584"
LANGS = ["Latin", "Italian", "German", "Finnish", "Vietnamese"]
LOGGED = {"t063_two_processes": "t063", "t066_stream": "t066", "t075_s_d": "t075", "t076_m_n": "t076",
          "t077_surplus": "t077", "t086_087_line_shape": "t086_087", "t091_page_tradeoff": "t091",
          "t095_100_battery": "t095_100", "t101_104": "t101_104"}
VARIANTS = [("logged", "original"), ("logged", "average"), ("committed", "original"), ("committed", "average")]


def cells(text):
    """{(row label, column): value} over every markdown table; a repeated key gets a number."""
    out, head = {}, None
    for line in text.splitlines():
        if not line.startswith("|"):
            head = None
            continue
        c = [x.strip().strip("*") for x in line.strip().strip("|").split("|")]
        if head is None:
            head = c
        elif not set(line) <= set("|-: "):
            label = f"{c[0]} {c[1]}" if head[1] == "Words per line" else c[0]
            for h, v in zip(head[1:], c[1:]):
                key, n = (label, h), 2
                while key in out:
                    key, n = (label, f"{h} {n}"), n + 1
                out[key] = v
    return out


def num(s):
    m = re.search(r"[+-]?(\d+(\.\d+)?|nan)", s.replace(",", ""))
    return float(m[0])


def outputs(name, reading, ranks):
    return [(OUT / "raw" / f"{reading}_{ranks}_{name}_seed{k}.txt").read_text(encoding="utf-8") for k in range(5)]


def spread(dicts, key):
    seen = sorted({d[key] for d in dicts})
    return " / ".join(seen)


def p_match(a, b):
    ha, hb = round(a * 2001) - 1, round(b * 2001) - 1
    if min(a, b) < 0.0005 or max(a, b) > 0.9995:
        q = (max(ha, 0) + max(hb, 0) + 1) / 4002
        sa = sb = math.sqrt(q * (1 - q) / 2000)
    else:
        sa, sb = math.sqrt(a * (1 - a) / 2000), math.sqrt(b * (1 - b) / 2000)
    return abs(a - b) <= 4 * math.hypot(sa, sb) + 0.0005


RHO = "Spearman rho"
STREAM = "Stream rho"
T66 = "Spearman rho (across-space vs within-word preference)"
T77 = "Spearman (s surplus vs d surplus at line start)"


def c063(g):
    r, p = [g(f"Voynich {L}", RHO) for L in "AB"], [g(f"Voynich {L}", "p") for L in "AB"]
    if all(x > 0.3 for x in r) and all(x < 0.01 for x in p):
        return "supported"
    return "refuted" if all(abs(x) < 0.1 for x in r) else "undecided"


def c066(g):
    top = max(g(n, T66) for n in LANGS)
    return "supported" if all(g(f"Voynich {L}", T66) >= top + 0.2 - 1e-9 for L in "AB") else "refuted"


def control(positive, negative):
    def call(g):
        ok = g(positive, "Difference") >= 0.2 and not g(negative, "Difference") >= 0.2
        return "control passes" if ok else "control-failed"
    return call


P75, N75 = "Latin, line-initial d written s (positive control)", "Latin, plain (negative control)"
P76, N76 = "Latin, line-final -n written -m (positive control)", "Latin, plain (negative control)"
P77, N77 = "Latin, 50% of line-initial d- written s- (positive control)", "Latin, plain (negative control)"
GAP = "Gap"


def c077(g):
    ok = g(P77, T77) <= -0.4 and not g(N77, T77) <= -0.4
    return "control passes" if ok else "control-failed"


def c091(g):
    return "supported" if g("Partial rho (-m vs -in given line length)", "Value") <= -0.3 and \
        g("One-sided permutation p", "Value") < 0.05 else "refuted"


def c097(g):
    r = g("Chant, word", STREAM)
    return "supported" if r >= 0.3 else "refuted" if r <= 0.1 else "undecided"


def c103(g):
    texts = ["Latin re-cut at random", "Latin syllables", "Latin 4-letter blocks"]
    if g(texts[0], "Stream rho") >= 0.4:
        return "supported"
    return "refuted" if all(g(t, "Stream rho") <= 0.15 for t in texts) else "undecided"


def specs():
    """(finding, producer, call function, call as logged, [(quantity, row, column, bar text, side)])."""
    def side(t, ge=True):
        return (lambda x: x >= t) if ge else (lambda x: x <= t)
    s = [("F056", "t063_two_processes", c063, "undecided",
          [(f"{L} rho", f"Voynich {L}", RHO, "> .3 one process; abs < .1 independent",
            lambda x: (x > 0.3, abs(x) < 0.1)) for L in "AB"]
          + [(f"{L} p", f"Voynich {L}", "p", "< .01", lambda x: x < 0.01) for L in "AB"])]
    rows = [(f"{n} rho", n, T66, "sets the language maximum" if n in LANGS else "no bar", None)
            for n in LANGS + ["Timm generator"]]
    rows += [(f"Voynich {L} rho", f"Voynich {L}", T66, ">= language maximum + .2", None) for L in "AB"]
    s.append(("F062", "t066_stream", c066, "supported", rows))
    for f, name, pos, neg, cols in (("F073", "t075_s_d", P75, N75, "ds"), ("F074", "t076_m_n", P76, N76, "nm")):
        rows = []
        for t in (pos, neg, "Voynich A", "Voynich B"):
            rows += [(f"{t} rho {x}", t, f"rho with mid-line {x}", "enters the difference", None) for x in cols]
            rows.append((f"{t} difference", t, "Difference", ">= .2", side(0.2)))
        s.append((f, name, control(pos, neg), "control-failed", rows))
    s.append(("F075", "t077_surplus", c077, "control-failed",
              [(f"{t} rho", t, T77, "<= -.4", side(-0.4, False)) for t in (P77, N77, "Voynich A", "Voynich B")]
              + [(f"{t} shared rests", t, "Shared rests", ">= 5 to compute rho", side(5)) for t in (P77, N77)]))
    rows = []
    for L in "AB":
        rows.append((f"{L} gap", f"Voynich {L} all", GAP, ">= .3", side(0.3)))
        rows.append((f"{L} rho of gap against bin", f"Voynich {L} all", "rho", "> .5", lambda x: x > 0.5))
    call = lambda g: "supported" if any(g(f"Voynich {L} all", GAP) >= 0.3 and g(f"Voynich {L} all", "rho") > 0.5
                                        for L in "AB") else "refuted"
    s.append(("F085", "t086_087_line_shape", call, "refuted", rows))
    s.append(("F088", "t091_page_tradeoff", c091, "refuted",
              [(q, q, "Value", bar, f) for q, bar, f in (
                  ("Partial rho (-m vs -in given line length)", "<= -.3", side(-0.3, False)),
                  ("One-sided permutation p", "< .05", lambda x: x < 0.05),
                  ("Spearman (-m share, -in share)", "enters the partial rho", None),
                  ("Spearman (-m share, words per line)", "enters the partial rho", None),
                  ("Spearman (-in share, words per line)", "enters the partial rho", None))]))
    s.append(("F094", "t095_100_battery", c097, "supported",
              [("Chant, word rho", "Chant, word", STREAM, ">= .30 shares; <= .10 does not", lambda x: (x >= 0.3, x <= 0.1))]
              + [(f"{t} rho", t, STREAM, "no bar", None) for t in
                 ["Chant, syllable", "Chant, neume", "Voynich A", "Voynich B", "Timm generator", *LANGS]]))
    s.append(("F100", "t101_104", c103, "supported",
              [("Latin re-cut at random rho", "Latin re-cut at random", "Stream rho", ">= .40", side(0.4)),
               ("Latin syllables rho", "Latin syllables", "Stream rho", "<= .15", side(0.15, False)),
               ("Latin 4-letter blocks rho", "Latin 4-letter blocks", "Stream rho", "<= .15", side(0.15, False)),
               ("Latin words rho", "Latin words", "Stream rho", "no bar", None)]))
    return s


def table(text):
    """cells() plus the gap-against-bin rho, which T087 prints inside the gap cell."""
    d = cells(text)
    for (label, col), v in list(d.items()):
        m = re.match(r"(\S+) \(rho gap vs bin (\S+)\)", v)
        if m:
            d[label, col], d[label, "rho"] = m[1], m[2]
    return d


def main():
    checks, rows = [], []
    for name, stem in LOGGED.items():
        logged = (ROOT / f"results/{stem}.md").read_text(encoding="utf-8")
        for reading, ranks in VARIANTS:
            texts = outputs(name, reading, ranks)
            same = len(set(texts)) == 1
            print(f"{name} {reading} {ranks}: seeds identical {same}, equals logged file {texts[0] == logged}")
        lc = table(logged)
        repro = [table(t) for t in outputs(name, "logged", "original")]
        avg = [table(t) for t in outputs(name, "logged", "average")]
        for key, value in lc.items():
            if any(d.get(key) != value for d in repro):
                checks.append((f"results/{stem}.md", name, " | ".join(key), value, spread(repro, key)))
        for key in lc:
            if repro[0][key] != avg[0][key]:
                print(f"  average ranks move {' | '.join(key)}: {repro[0][key]} -> {avg[0][key]}")
    for finding, name, call, as_logged, quantities in specs():
        lc = table((ROOT / f"results/{LOGGED[name]}.md").read_text(encoding="utf-8"))
        runs = {v: [table(t) for t in outputs(name, *v)] for v in VARIANTS}
        calls = {v: " / ".join(sorted({call(lambda r, c, d=d: num(d[r, c])) for d in runs[v]})) for v in VARIANTS}
        a, b = calls["logged", "original"], calls["logged", "average"]
        assert a == as_logged, (finding, a, as_logged)
        for quantity, row, col, bar, test in quantities:
            key = (row, col)
            values = [spread(runs[v], key) for v in VARIANTS]
            if col == "p" or quantity.endswith("permutation p"):
                assert p_match(num(lc[key]), num(values[0])), (finding, quantity)
            moved = "no"
            if test and any(test(num(x[key])) != test(num(y[key]))
                            for x in runs["logged", "original"] for y in runs["logged", "average"]):
                moved = "yes"
            rows.append((finding, name, quantity, lc[key], values[0], values[1], bar, a, b,
                         "yes" if a != b else "no", moved, values[2], values[3]))
        print(f"{finding}: " + "; ".join(f"{r} {k} {calls[r, k]}" for r, k in VARIANTS))
    write(OUT / "rows.csv", ["finding", "producer", "quantity", "logged", "reproduced", "average_rank", "bar",
                             "call_as_logged", "call_average_rank", "crosses", "value_changes_side", "committed_original",
                             "committed_average"], rows)
    write(OUT / "checks.csv", ["logged_file", "producer", "cell", "logged", "got"], checks)
    print(f"{len(rows)} rows, {sum(r[9] == 'yes' for r in rows)} rows with a crossing call, {sum(r[10] == 'yes' for r in rows)} values changing side, {len(checks)} reproduction failures")


def write(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


main()
