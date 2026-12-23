#!/usr/bin/env python3
"""Recount of T422b. Usage: t1450_recount.py ZL_FILE OUT.json

"blind" is the first pass, written before the reviewed code was read. "reviewed" takes the reviewed
code's conventions for parsing, positions, shuffle pool and control draws (unstated.csv).
"reviewed_drop" is the same with letters inside {} deleted (exploratory)."""
import json
import random
import re
import sys
from collections import defaultdict
from statistics import mean, stdev

NBOOT, NSE, NRUN = 1000, 40, 200
BENCH = re.compile(r"ch|sh|cth|ckh|cph|cfh|.")
BASE = {"units": "bench", "mid": "first1-last2", "classes": "three", "shown": "all"}


def clean(text, loader):
    text = text.replace("<->", "|").replace("<~>", ".").replace("<$>", "").replace("<%>", "")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"@\d+;", "@", text)
    if loader == "drop":
        text = re.sub(r"\{[^}]*\}", "", text)
    return re.sub(r"[{}\s]", "", text)


def parse(path, loader):
    pages, lines = {}, []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            if raw.startswith("#"):
                continue
            head = re.match(r"<(f\w+)>\s*<!(.*)>", raw)
            if head:
                lang = re.search(r"\$L=(\w)", head[2])
                pages[head[1]] = lang[1] if lang else "-"
                continue
            loc = re.match(r"<(f\w+)\.\w+,.(\w)\w>\s+(.*)", raw)
            if not loc or loc[2] != "P":
                continue
            page, body = loc[1], loc[3]
            words, seps, pending = [], [], None
            for i, tok in enumerate(re.split(r"([.,|])", clean(body, loader))):
                if i % 2:
                    if tok == "|" or pending is None:
                        pending = tok
                    elif pending != "|" and tok == ".":
                        pending = tok
                elif tok:
                    if words:
                        seps.append(pending)
                    words.append(tok)
                    pending = None
            lines.append((page, "<$>" in body, "<->" in body, words, seps))
    return pages, lines


LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")


def parse_reviewed(path, loader, alt=()):
    lang, rows = {}, []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
            if head:
                lang[head[1]] = head[2]
                continue
            loc = LOCUS.match(raw)
            if not loc or loc[1] not in lang:
                continue
            text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", loc[4]).replace("<->", ".GAP.")
            if "tilde" in alt:
                text = text.replace("<~>", ".")
            start, end = "<%>" in text or loc[3] == "@", "<$>" in text
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\{([^}]*)\}", "" if loader == "drop" else r"\1", text)
            words, seps, sep, gap = [], [], "", False
            for tok in re.split(r"([.,])", text):
                if tok in (".", ","):
                    if not (sep in ("gap", ".") and tok == ","):
                        sep = "gap" if sep == "gap" else tok
                elif tok == "GAP":
                    sep = "gap" if words else ""
                    gap = gap or bool(words)
                elif tok:
                    if words:
                        seps.append("|" if sep == "gap" else sep)
                    words.append(tok if "unread" in alt or re.fullmatch(r"[a-z]+", tok)
                                 else None)
                    sep = ""
            if words:
                rows.append([loc[1], start, end, gap, words, seps])
    lines = []
    for i, (page, start, end, gap, words, seps) in enumerate(rows):
        final = end if "final" in alt else end or i == len(rows) - 1 or rows[i + 1][0] != page or rows[i + 1][1]
        lines.append((page, final, gap, words, seps))
    return lang, lines


def spaces_reviewed(words, seps, gapline, final):
    n = len(words)
    out = []
    for j in range(2, n):
        i = j - 1
        if words[i] is None or words[j] is None or seps[i] not in (".", ","):
            continue
        nxt = seps[j] if j + 1 < n else None
        if not gapline:
            pos = "k1" if j == n - 1 else "k2" if j == n - 2 else "ref"
        elif j == n - 1:
            pos = "k1m"
        elif nxt == "|":
            pos = "k1s"
        elif j + 2 < n and seps[j + 1] == "|" and nxt in (".", ","):
            pos = "k2s"
        elif seps[i - 1] == "|":
            pos = "kp"
        elif j == n - 2 or final:
            continue
        else:
            pos = "ref"
        if pos != "k2" and not (final and (pos == "ref" or not gapline)):
            out.append((pos, i))
    return out


def glyphs(word, cfg):
    return BENCH.findall(word) if cfg["units"] == "bench" else list(word)


def lclass(word, cfg):
    g = word[-1]
    if g == "o":
        return "o"
    if g in "ynrlmsg":
        return "c" if cfg["classes"] == "three" else g
    return "x"


def lbin(word, cfg):
    n = len(glyphs(word, cfg))
    return 0 if n <= 2 else 1 if n <= 4 else 2


def spaces(words, seps, gapline, cfg):
    """(position, index) for every focal and reference space of one line."""
    n = len(words)
    gaps = [i for i, s in enumerate(seps) if s == "|"]
    out = []
    near = {i for g in gaps for i in (g, g + 1)}
    first, last = {"first1-last2": (1, 2), "first2-last2": (2, 2), "first1-last1": (1, 1)}[cfg["mid"]]
    for i, s in enumerate(seps):
        if s == "|":
            continue
        w = {i, i + 1}
        if not (w & near) and i >= first and i + 1 < n - last:
            out.append(("ref", i))
    if seps and seps[-1] != "|" and n > 2:
        out.append(("k1m" if gapline else "k1", n - 2))
    start = 0
    for g in gaps:
        for pos, i in (("k1s", g - 1), ("k2s", g - 2)):
            if i >= start and i > 0:
                out.append((pos, i))
        start = g + 1
    for g in gaps:
        i = g + 1
        if i < len(seps) and seps[i] != "|":
            out.append(("kp", i))
    return out


def collect(data, cfg, reviewed=False):
    pages, lines = data
    out = []
    for page, final, gap, words, seps in lines:
        lang = pages.get(page, "-")
        if lang not in "AB":
            continue
        side = re.match(r"f\d+([rv])", page)
        if reviewed:
            found = spaces_reviewed(words, seps, gap, final)
        else:
            found = spaces(words, seps, gap, cfg)
        for pos, i in found:
            if final and (pos == "ref" or not gap):
                continue
            left, right = words[i], words[i + 1]
            out.append({
                "page": page, "lang": lang, "side": side[1] if side else "-", "final": final,
                "pos": pos, "u": int(seps[i] == ","),
                "key": (page, lclass(left, cfg), lbin(right, cfg)),
                "fine": (page, left[-1], right[0], lbin(right, cfg)),
                "long": lbin(right, cfg) == 2,
            })
    return out


def strata(focal, ref):
    tab = defaultdict(lambda: [0, 0, 0, 0])
    for s in focal:
        tab[s["key"]][0 if s["u"] else 1] += 1
    for s in ref:
        if s["key"] in tab:
            tab[s["key"]][2 if s["u"] else 3] += 1
    return tab


def per_page(tab, pages):
    index = {p: i for i, p in enumerate(pages)}
    num, den = [0.0] * len(pages), [0.0] * len(pages)
    for key, (a, b, c, d) in tab.items():
        n = a + b + c + d
        num[index[key[0]]] += a * d / n
        den[index[key[0]]] += b * c / n
    return num, den


def ratio(num, den):
    return num / den if den else (float("inf") if num else 0.0)


def boot(num, den, rng, ndraw=NBOOT):
    n = len(num)
    pop = range(n)
    out = []
    for _ in range(ndraw):
        pick = rng.choices(pop, k=n)
        out.append(ratio(sum(map(num.__getitem__, pick)), sum(map(den.__getitem__, pick))))
    out.sort()
    return out[int(.025 * ndraw)], out[int(.975 * ndraw)]


def reading(lo, hi):
    return "supported" if lo > 1 else "refuted" if hi < 1.2 else "undecided"


def cell(focal, ref, seed, se=True):
    pages = sorted({s["page"] for s in focal} | {s["page"] for s in ref})
    num, den = per_page(strata(focal, ref), pages)
    lo, hi = boot(num, den, random.Random(seed))
    ends = [boot(num, den, random.Random(f"{seed}/{i}")) for i in range(NSE)] if se else []
    return {
        "n": len(focal), "rate": sum(s["u"] for s in focal) / len(focal),
        "ref_n": len(ref), "ref_rate": sum(s["u"] for s in ref) / len(ref),
        "or": ratio(sum(num), sum(den)), "lo": lo, "hi": hi,
        "se_lo": stdev(e[0] for e in ends) if se else None,
        "se_hi": stdev(e[1] for e in ends) if se else None,
        "reading": reading(lo, hi),
    }


def voynich(sp, seed="v", ref_nogap=()):
    nonfinal = [s for s in sp if not s["final"]]
    ref = [s for s in nonfinal if s["pos"] == "ref"]
    rows = {}
    for lay, langs in (("A+B", "AB"), ("A", "A"), ("B", "B")):
        r = [s for s in ref if s["lang"] in langs]
        for pos in ("k1m", "k1s", "k2s", "kp"):
            f = [s for s in nonfinal if s["pos"] == pos and s["lang"] in langs]
            rows[f"gap {lay} {pos}"] = cell(f, r, f"{seed} {lay} {pos}")
    for pos in ("k1m", "k1s", "k2s", "kp"):
        f = [s for s in sp if s["final"] and s["pos"] == pos]
        rows[f"final {pos}"] = cell(f, ref, f"{seed} final {pos}")
    rows["lead k1"] = cell([s for s in nonfinal if s["pos"] == "k1"], ref, f"{seed} lead")
    pool = [s for s in nonfinal if s["pos"] in ("k1", "k1m")]
    for side in "rv":
        f = [s for s in pool if s["side"] == side]
        rows[f"side {side}"] = cell(f, [s for s in ref if s["side"] == side], f"{seed} side {side}")
    rows["long5"] = cell([s for s in pool if s["long"]], ref, f"{seed} long5")
    fine = {s["fine"] for s in nonfinal if s["pos"] == "k1s"}
    have = {s["fine"] for s in ref}
    rows["fine strata"] = {"total": len(fine), "with_ref": len(fine & have),
                           "with_ref_nogap_lines_only": len(fine & set(ref_nogap))}
    return rows


def controls(sp, shuffled=("ref", "k1m", "k1s"), ndraw=NBOOT):
    nonfinal = [s for s in sp if not s["final"]]
    pools = defaultdict(list)
    for s in nonfinal:
        if s["pos"] in shuffled:
            pools[s["key"]].append(s)
    used = {k: v for k, v in sorted(pools.items()) if any(s["pos"] != "ref" for s in v)}
    pages = sorted({s["page"] for s in nonfinal if s["pos"] in shuffled})
    res = {}
    for kind in ("negative", "doubled"):
        runs = {"k1m": [], "k1s": []}
        for run in range(NRUN):
            rng = random.Random(f"ctl {kind} {run}")
            focal = {"k1m": [], "k1s": []}
            ref = []
            for v in used.values():
                marks = [s["u"] for s in v]
                rng.shuffle(marks)
                for s, u in zip(v, marks):
                    t = {"page": s["page"], "key": s["key"], "u": u}
                    if s["pos"] == "ref":
                        ref.append(t)
                    elif s["pos"] in focal:
                        focal[s["pos"]].append(t)
            for pos, f in focal.items():
                if kind == "doubled":
                    r0 = sum(s["u"] for s in f) / len(f)
                    for s in f:
                        if not s["u"] and rng.random() < r0 / (1 - r0):
                            s["u"] = 1
                num, den = per_page(strata(f, ref), pages)
                lo, hi = boot(num, den, rng, ndraw)
                runs[pos].append([ratio(sum(num), sum(den)), lo, hi])
        for pos, v in runs.items():
            res[f"{kind} {pos}"] = {
                "first10": v[:10],
                "mean": [mean(x[i] for x in v) for i in range(3)],
                "sd": [stdev(x[i] for x in v) for i in range(3)],
                "of10": sum(x[1] > 1 for x in v[:10]),
                "hits200": sum(x[1] > 1 for x in v),
            }
    return res


def main():
    path, out = sys.argv[1], sys.argv[2]
    result = {}
    for name, loader, reviewed in (("blind", "keep", False), ("blind_drop", "drop", False),
                                   ("reviewed", "keep", True), ("reviewed_drop", "drop", True)):
        data = (parse_reviewed if reviewed else parse)(path, loader)
        sp = collect(data, BASE, reviewed)
        nogap = (data[0], [x for x in data[1] if not x[2]])
        ref_nogap = [s["fine"] for s in collect(nogap, BASE, reviewed)
                     if s["pos"] == "ref" and not s["final"]]
        if reviewed:
            ctl = controls(sp, ("ref", "k1m", "k1s", "k2s", "kp"), NBOOT // 2)
        else:
            ctl = controls(sp)
        result[name] = {"voynich": voynich(sp, "v", ref_nogap),
                        "controls": ctl}
    with open(out, "w") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")


if __name__ == "__main__":
    main()
