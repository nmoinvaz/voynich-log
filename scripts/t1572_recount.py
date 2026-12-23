"""T1572: recount under the reviewed code's conventions, with one-step variants.
Usage: t1572_recount.py DL RESEARCH OUT"""
import collections
import csv
import html
import random
import re
import sys
import unicodedata

import t1572_blind as blind

DL, REPO, OUT = sys.argv[1:4]
PITCH = set("9abcdefghjklmnopqrs")
LANGS = ["Latin", "Italian", "German", "Finnish", "Vietnamese"]
LEVELS = ["word", "syllable", "neume"]

# conventions of the reviewed code; each variant flips one
BASE = dict(loader="deleted", glyphs="bench", within20=False, zeros=False, ties="ordinal",
            cross=False, count="separators", order="source", timm="research", seed=1,
            accidentals="removed", words="alpha")


def num(s, default):
    try:
        return float(s)
    except ValueError:
        return default


def folio(f):
    m = re.match(r"(\d+)([rv]?)", f or "")
    return (int(m[1]), m[2]) if m else (10**9, "")


def chant_rows():
    with open(DL + "/cantus/csv/chant.csv", newline="", encoding="utf-8") as f:
        return [(r["source_id"], folio(r["folio"]), num(r["sequence"], 1e9), r["volpiano"])
                for r in csv.DictReader(f) if r["volpiano"]]


def units(vol, level, cfg):
    """units of one chant as (broken_before, glyphs)"""
    v = re.sub(r"^1", "", vol)
    v = v.replace("77", " | ").replace("7", " | ")
    v = re.sub(r"[3456]", " | ", v)
    if cfg["accidentals"] == "removed":
        v = re.sub(r"[iIwxyzWXYZ0128]", "", v)
    seps = {"word": 3, "syllable": 2, "neume": 1}
    out, cur, broken = [], "", False

    def close():
        nonlocal cur, broken
        if cur:
            out.append((broken, cur.lower()))
            cur, broken = "", False

    for tok in re.findall(r" \| |[9a-sA-S]+|-+", v):
        if tok == " | ":
            close()
            broken = True
        elif tok[0] == "-":
            if len(tok) >= seps[level]:
                close()
        else:
            cur += "".join(c for c in tok if c.lower() in PITCH)
    close()
    return out


def sample(rows, cfg):
    pool = sorted(rows, key=lambda r: r[:3]) if cfg["order"] == "source" else list(rows)
    random.Random(cfg["seed"]).shuffle(pool)
    out, total = [], 0
    for r in pool:
        if cfg["count"] == "separators":
            n = len(re.findall(r"-{3,}", r[3]))
        else:
            n = len(units(r[3], "word", cfg))
        if n < 8:
            continue
        out.append(r[3])
        total += n
        if total >= 30000:
            break
    return out


def split_glyphs(w, cfg):
    return tuple(re.findall(r"cth|ckh|cph|cfh|ch|sh|[a-z]" if cfg["glyphs"] == "bench" else r"[a-z]", w))


def voynich(cfg):
    lang, out = {}, {"A": [], "B": []}
    for raw in open(REPO + "/voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", "" if cfg["loader"] == "deleted" else r"\1", t)
        words = [w for w in t.replace(",", ".").split(".") if (re.fullmatch(r"[a-z]+", w) if cfg["words"] == "alpha" else w and "?" not in w)]
        if words:
            out[lang[m[1]]].append([(False, g) for g in (split_glyphs(w, cfg) for w in words) if g])
    return out


def timm(cfg):
    if cfg["timm"] == "research":
        path = REPO + "/voynich_phase6/data/timm_generated_text.txt"
    else:
        path = DL + "/timm_gen/repo/executable/generate/generated_text.txt"
    words = []
    for line in open(path, encoding="utf-8"):
        if not line.startswith("#"):
            words += [split_glyphs("".join(split_glyphs(w, BASE)), cfg) for w in line.split()]
    words = [w for w in words if w]
    return [[(False, w) for w in words[i:i + 8]] for i in range(0, len(words), 8)]


def language(name):
    raw = open(f"{DL}/bible/{name}.xml", encoding="utf-8").read()
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        cur = ""
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()) + " ":
            if unicodedata.category(ch)[0] in "LM":
                cur += ch
            elif cur:
                words.append(cur)
                cur = ""
        if len(words) >= 30000:
            break
    words = words[:30000]
    return [[(False, w) for w in words[i:i + 8]] for i in range(0, len(words), 8)]


def ordinal(xs):
    out = [0] * len(xs)
    for k, i in enumerate(sorted(range(len(xs)), key=xs.__getitem__)):
        out[i] = k
    return out


def rho(pages, cfg):
    across, within = collections.Counter(), collections.Counter()
    total = 0
    for page in pages:
        total += len(page)
        for i, (broken, u) in enumerate(page):
            within.update(zip(u, u[1:]))
            if i and (cfg["cross"] or not broken):
                across[page[i - 1][1][-1], u[0]] += 1
    na, nw = sum(across.values()), sum(within.values())
    ar, ac, wr, wc = (collections.Counter() for _ in range(4))
    for (a, b), k in across.items():
        ar[a] += k
        ac[b] += k
    for (a, b), k in within.items():
        wr[a] += k
        wc[b] += k
    keys = [(a, b) for a in ar for b in ac] if cfg["zeros"] else list(across)
    xs, ys = [], []
    for a, b in keys:
        e = ar[a] * ac[b] / na
        if e < 20 or not wr[a] or not wc[b]:
            continue
        f = wr[a] * wc[b] / nw
        if cfg["within20"] and f < 20:
            continue
        xs.append(across[a, b] / e)
        ys.append(within[a, b] / f)
    rank = ordinal if cfg["ties"] == "ordinal" else blind.ranks
    return total, len(xs), blind.pearson(rank(xs), rank(ys))


def run(rows, langs, **flip):
    cfg = {**BASE, **flip}
    chants = sample(rows, cfg)
    v = voynich(cfg)
    texts = [("Voynich A", v["A"]), ("Voynich B", v["B"]), ("Timm generator", timm(cfg))]
    texts += [(n, langs[n]) for n in LANGS]
    texts += [(f"Chant, {lv}", [units(s, lv, cfg) for s in chants]) for lv in LEVELS]
    return len(chants), {n: rho(p, cfg) for n, p in texts}


# printed in results/t095_100.md and F094
TARGET = {"Voynich A": (11232, "+0.46"), "Voynich B": (23039, "+0.62"),
          "Timm generator": (10832, "+0.12"), "Latin": (30000, "+0.09"),
          "Italian": (30000, "-0.02"), "German": (30000, "-0.04"), "Finnish": (30000, "-0.02"),
          "Vietnamese": (30000, "-0.18"), "Chant, word": (27778, "+0.94"),
          "Chant, syllable": (64531, "+0.89"), "Chant, neume": (72340, "+0.86")}
TARGET_CHANTS = 1659


def checks(chants, res):
    rows = [("chant sample chants", TARGET_CHANTS, chants, "exact", "yes")]
    for n, (u, r) in TARGET.items():
        rows.append((f"{n} units", u, res[n][0], "exact", "yes"))
        rows.append((f"{n} stream rho", r, f"{res[n][2]:+.2f}", "2 decimals", "yes"))
    lang = [res[n][2] for n in LANGS]
    for name, t, got in [("F094 rho chant word", "+0.94", res["Chant, word"][2]),
                         ("F094 rho chant syllable", "+0.89", res["Chant, syllable"][2]),
                         ("F094 rho chant neume", "+0.86", res["Chant, neume"][2]),
                         ("F094 rho Voynich A", "+0.46", res["Voynich A"][2]),
                         ("F094 rho Voynich B", "+0.62", res["Voynich B"][2]),
                         ("F094 lowest language rho", "-0.18", min(lang)),
                         ("F094 highest language rho", "+0.09", max(lang)),
                         ("F094 rho Timm", "+0.12", res["Timm generator"][2])]:
        rows.append((name, t, f"{got:+.2f}", "2 decimals", "yes"))
    word = res["Chant, word"][2]
    rows.append(("gate: chant word rho >= +0.30", "shares", "shares" if word >= 0.30 else
                 "does not" if word <= 0.10 else "between", "exact", "yes"))
    call = "supported" if word >= 0.30 else "refuted" if word <= 0.10 else "between"
    rows.append(("F094 call", "supported", call, "exact", "yes"))
    return [r + ("pass" if str(r[1]) == str(r[2]) else "fail",) for r in rows]


def write(name, header, rows):
    with open(f"{OUT}/{name}", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    rows = chant_rows()
    langs = {n: language(n) for n in LANGS}
    chants, res = run(rows, langs)
    table = checks(chants, res)
    write("checks.csv", ["name", "T097", "recount", "tolerance", "deciding", "pass"], table)
    write("values.csv", ["text", "units", "cells", "rho"],
          [(n, u, c, f"{r:+.4f}") for n, (u, c, r) in res.items()])
    alt = run(rows, langs, loader="kept")[1]
    write("loader.csv", ["text", "units deleted", "rho deleted", "units kept", "rho kept"],
          [(n, res[n][0], f"{res[n][2]:+.4f}", alt[n][0], f"{alt[n][2]:+.4f}")
           for n in ("Voynich A", "Voynich B")])
    flips = [("glyphs", "letters"), ("within20", True), ("zeros", True), ("ties", "average"),
             ("cross", True), ("count", "units"), ("order", "file"), ("accidentals", "kept"),
             ("timm", "dl"), ("words", "no ?"), ("loader", "kept"), ("seed", 0), ("seed", 2), ("seed", 3)]
    out = []
    for key, val in flips:
        c, r = run(rows, langs, **{key: val})
        bad = sum(x[-1] == "fail" for x in checks(c, r))
        out.append([key, val, c, bad] + [f"{r[n][2]:+.4f}" for n in TARGET])
    write("variants.csv", ["step", "value", "chants", "failing rows"] + list(TARGET), out)
    print(f"{sum(x[-1] == 'pass' for x in table)}/{len(table)} rows pass")
    for x in table:
        if x[-1] == "fail":
            print("fail", *x[:3], sep="\t")


main()
