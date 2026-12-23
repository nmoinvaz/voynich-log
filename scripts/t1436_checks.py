import collections
import csv
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1436_recount import DATA, GLYPH, table  # noqa: E402

LOGGED = dict(braces="delete", bridge=True, lower=False, quote=False, tag_split=False, rosette=False,
              avoided_by_score=False, page_pooled=False)
COMMITTED = dict(LOGGED, braces="keep")
BLIND = dict(braces="keep", bridge=False, lower=True, quote=True, tag_split=True, rosette=True,
             avoided_by_score=True, page_pooled=False)


def lines(opt):
    head_re = r"<(f[^.>]+)>\s.*\$L=([AB])" if opt["rosette"] else r"<(f\d+[rv]\d?)>\s.*\$L=([AB])"
    page_re = r"f[^.>]+" if opt["rosette"] else r"f\d+[rv]\d?"
    locus_re = rf"<({page_re})\.\d+,[@+*=~&]?P\w?>\s*(.*)"
    lang = {}
    with open(DATA, encoding="utf-8") as f:
        for row in f:
            head = re.match(head_re, row)
            if head:
                lang[head[1]] = head[2]
                continue
            m = re.match(locus_re, row)
            if m and m[1] in lang:
                yield lang[m[1]], m[1], m[2].rstrip()


def words(text, opt):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    t = re.sub(r"<[^>]*>", "." if opt["tag_split"] else "", t)
    t = re.sub(r"\{([^}]*)\}", "" if opt["braces"] == "delete" else r"\1", t)
    if opt["quote"]:
        t = t.replace("'", "")
    if opt["lower"]:
        t = t.lower()
    out = [w if re.fullmatch("[a-z]+", w) else None for w in t.replace(",", ".").split(".") if w]
    return [w for w in out if w] if opt["bridge"] else out


def count(opt):
    pairs = {"A": [], "B": []}
    units = collections.defaultdict(list)
    for num, (lang, page, text) in enumerate(lines(opt)):
        units[lang, page if opt["page_pooled"] else num] += words(text, opt)
    for (lang, _), w in units.items():
        for a, b in zip(w, w[1:]):
            if a and b:
                pairs[lang].append((GLYPH.findall(a)[-1], GLYPH.findall(b)[0]))
    out = {}
    for lang in "AB":
        n, mi, rows = table(pairs[lang])
        top = sorted(rows, key=lambda r: (r[4], r[0], r[1]), reverse=True)[:10]
        if opt["avoided_by_score"]:
            low = sorted(rows, key=lambda r: (r[4], r[0], r[1]))[:5]
        else:
            low = sorted((r for r in rows if r[2] and r[3] >= 40), key=lambda r: (r[2] / r[3], r[0], r[1]))[:5]
        out[lang] = dict(n=n, mi=mi, top=top, low=low, cells={(r[0], r[1]): r for r in rows})
    return out


def targets():
    """Printed values of results/t057.md, keyed by check name."""
    out, lang, rank = [], None, 0
    with open("results/t057.md", encoding="utf-8") as f:
        for num, row in enumerate(f, 1):
            src = f"results/t057.md:{num}"
            if m := re.match(r"\*\*Voynich ([AB])\*\* \(total edge MI ([\d.]+) bits, ([\d,]+) pairs\)", row):
                lang, rank = m[1], 0
                out += [(f"{lang} total MI", m[2], src, (lang, "mi")), (f"{lang} pairs", m[3], src, (lang, "n"))]
            elif m := re.match(r"\| -(\w+) \| (\w+)- \| (\d+) \| (\d+) \| ([\d.]+) \| (\d+%) \|", row):
                rank += 1
                out.append((f"{lang} top {rank} cell", f"{m[1]} {m[2]}", src, (lang, "top", rank, "cell")))
                for field, value in zip(("obs", "exp", "ratio", "share"), m.groups()[2:]):
                    out.append((f"{lang} top {rank} {field}", value, src, (lang, "top", rank, field)))
            elif row.startswith("Most avoided: "):
                for i, m in enumerate(re.finditer(r"-(\w+) (\w+)- (\d+) vs (\d+)", row), 1):
                    out.append((f"{lang} avoided {i} cell", f"{m[1]} {m[2]}", src, (lang, "low", i, "cell")))
                    out.append((f"{lang} avoided {i} obs", m[3], src, (lang, "low", i, "obs")))
                    out.append((f"{lang} avoided {i} exp", m[4], src, (lang, "low", i, "exp")))
    src = "findings.csv:62"
    out += [("F061 A total MI", "0.163", src, ("A", "mi")), ("F061 B total MI", "0.261", src, ("B", "mi"))]
    for lang, value in (("A", "19%"), ("B", "44%")):
        out.append((f"F061 {lang} -y q- share", value, src, (lang, "cell", "y q", "share")))
    for lang, cell, value in (("A", "o r", "10.8"), ("A", "o l", "9.4"), ("B", "o l", "5.0"),
                              ("A", "s a", "4.7"), ("B", "s a", "6.0")):
        out.append((f"F061 {lang} -{cell.replace(' ', ' ')}- ratio", value, src, (lang, "cell", cell, "ratio1")))
    out += [("F061 B -y a- obs", "99", src, ("B", "cell", "y a", "obs")),
            ("F061 B -y a- exp", "664", src, ("B", "cell", "y a", "exp"))]
    for cell in ("y a", "n r", "n k"):
        out.append((f"F061 B -{cell}- among avoided", "yes", src, ("B", "avoided", cell)))
    for rank, cell in enumerate(("y q", "r a", "n ch", "n o"), 1):
        out.append((f"F061 B rank {rank} cell", cell, src, ("B", "top", rank, "cell")))
    return out


def show(res, key):
    lang, kind = key[0], key[1]
    r = res[lang]
    if kind == "mi":
        return f"{r['mi']:.3f}"
    if kind == "n":
        return f"{r['n']:,}"
    if kind == "avoided":
        return "yes" if tuple(key[2].split()) in [(x[0], x[1]) for x in r["low"]] else "no"
    if kind == "cell":
        e, s, obs, exp, score = r["cells"][tuple(key[2].split())]
    else:
        e, s, obs, exp, score = r[kind][key[2] - 1]
    share = score / (r["n"] * r["mi"])
    return {"cell": f"{e} {s}", "obs": str(obs), "exp": f"{exp:.0f}", "ratio": f"{obs / exp:.2f}",
            "ratio1": f"{obs / exp:.1f}", "share": f"{share:.0%}"}[key[3]]


def passes(res, tg):
    return sum(show(res, key) == value for _, value, _, key in tg)


def main(out):
    tg = targets()
    logged, committed, blind = count(LOGGED), count(COMMITTED), count(BLIND)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "checks.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T057", "recount", "tolerance", "pass", "committed_loader", "committed_pass",
                    "blind", "blind_pass", "source"])
        for name, value, src, key in tg:
            a, b, c = show(logged, key), show(committed, key), show(blind, key)
            w.writerow([name, value, a, "exact as printed", "yes" if a == value else "no", b,
                        "yes" if b == value else "no", c, "yes" if c == value else "no", src])
    with open(os.path.join(out, "effects.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reading", "A_pairs", "B_pairs", "A_mi", "B_mi", "checks_passed", "checks"])
        readings = [("logged-time", LOGGED)]
        readings += [(f"logged-time but {k}={BLIND[k]}", dict(LOGGED, **{k: BLIND[k]}))
                     for k in LOGGED if BLIND[k] != LOGGED[k] or k == "lower"]
        readings += [("logged-time but page_pooled=True", dict(LOGGED, page_pooled=True)),
                     ("committed", COMMITTED), ("blind rules", BLIND)]
        for name, opt in readings:
            r = count(opt)
            w.writerow([name, r["A"]["n"], r["B"]["n"], f"{r['A']['mi']:.6f}", f"{r['B']['mi']:.6f}",
                        passes(r, tg), len(tg)])
    print(f"logged-time {passes(logged, tg)}/{len(tg)}, committed {passes(committed, tg)}/{len(tg)}, "
          f"blind rules {passes(blind, tg)}/{len(tg)}")


if __name__ == "__main__":
    main(sys.argv[1])
