"""T1458: effect of each step the report leaves unstated, and the causes of the failing checks.
Usage: t1458_effects.py DL_DIR OUT_CSV"""
import csv
import itertools
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1458_recount as own  # noqa: E402
import t1458_reviewed as rv  # noqa: E402

CELLS = (("A", "H"), ("A", "P"), ("B", "B"), ("B", "H"), ("B", "S"))


def load(path, at_opens=True, drop_unreadable=True):
    lang, out = {}, []
    for raw in path.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        start = "<%>" in text or (at_opens and m[2] == "@")
        end = "<$>" in text
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
        if drop_unreadable:
            parts = [w for w in text.split(".") if re.fullmatch(r"[a-z]+", w)]
        else:
            parts = [re.sub(r"[^a-z]", "", w.lower()) for w in re.sub(r"@\d+;", "", text).split(".")]
        words = [rv.GLYPH.findall(w) for w in parts if w]
        if words:
            out.append({"lang": lang[m[1]], "page": m[1], "words": words, "start": start, "end": end})
    return out


def letters(words):
    text = "".join(g for w in words for g in w)
    return (text.count("p") + text.count("f")) / len(text) if text else 0.0


def first_long_heads(lines):
    long = {}
    for para in rv.paragraphs(lines):
        if len(para) >= 2:
            long.setdefault(lines[para[0]]["page"], []).append(para[0])
    return {p: h for p, h in long.items() if len(h) >= 2}


def cells(dl, fname, sec, **kw):
    lines = load(dl / "ivtff" / fname, **kw)
    out = {}
    for lang in "AB":
        pages, vals = rv.page_values(lines, lang, sec)
        secs = own.by_section(pages, vals, lang)
        for lg, s in CELLS:
            if lg == lang:
                out[lg, s] = (len(secs[s]), own.mean([v["d"] for v in secs[s]]))
    return out


def main():
    dl, out = Path(sys.argv[1]).expanduser(), Path(sys.argv[2])
    sec = rv.sections(dl / "ivtff" / own.ZL)
    rows = []

    def compare(step, sec_it=None, patch=None, **kw):
        saved = {k: getattr(rv, k) for k in (patch or {})}
        for k, v in (patch or {}).items():
            setattr(rv, k, v)
        for name, fname in (("ZL", own.ZL), ("IT2a", own.IT)):
            use = sec_it if sec_it and name == "IT2a" else sec
            for (lg, s), (n, d) in cells(dl, fname, use, **kw).items():
                rows.append((step, f"{name} {lg} {s}", n, f"{d:.6f}"))
        for k, v in saved.items():
            setattr(rv, k, v)

    compare("reviewed reading")
    compare("share over letters, not glyph units", patch={"share": letters})
    compare("page's first paragraph may be one line", patch={"head_indices": first_long_heads})
    compare("only <%> opens a paragraph", at_opens=False)
    compare("unreadable words stripped, not dropped", drop_unreadable=False)
    compare("IT2a sections from its own headers", sec_it=rv.sections(dl / "ivtff" / own.IT))

    zl = rv.load_lines(dl / "ivtff" / own.ZL)
    words = rv.latin_words(dl / "bible" / "Latin.xml")
    step = len(words) // rv.POURS
    pours = [rv.pour(zl, words, k * step) for k in range(rv.POURS)]
    base = [rv.mean_b(x, sec) for x in pours]
    tokens = [w for w in words if "p" in w or "f" in w]
    for name, pool in (("types", sorted(set(tokens))), ("tokens", tokens)):
        added = [rv.mean_b(x, sec, rv.plant(x, pool, 0.14, lambda page: True,
                                            random.Random(f"t1458 uniform {k}"))) - b
                 for k, (x, b) in enumerate(zip(pours, base))]
        rows.append((f"Latin p/f {name} as plant pool", "added D, B, q .14", len(pool),
                     f"{own.mean(added):.6f}"))

    lines = rv.load_lines(dl / "ivtff" / own.IT)
    pages, vals = rv.page_values(lines, "B", sec)
    ds = [v["d"] for v in own.by_section(pages, vals, "B")["T"]]
    boots = sorted(own.mean(c) for c in itertools.product(ds, repeat=len(ds)))
    below = sum(x < 0.09475 for x in boots) / len(boots)
    upto = sum(x <= 0.09485 for x in boots) / len(boots)
    rows.append(("exact bootstrap, IT2a B T upper end", "97.5% point", len(boots),
                 f"{boots[int(0.975 * len(boots))]:.6f}"))
    rows.append(("exact bootstrap, IT2a B T upper end", "quantile range printing .0948",
                 sum(0.09475 <= x <= 0.09485 for x in boots), f"{below:.6f} to {upto:.6f}"))

    for name, fname in (("ZL", own.ZL), ("IT2a", own.IT)):
        got = cells(dl, fname, sec)
        for lg, s in (("B", "B"), ("B", "H")):
            rows.append(("unrounded D", f"{name} {lg} {s}", got[lg, s][0], f"{got[lg, s][1]:.9f}"))

    with out.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("step", "cell", "n", "value"))
        w.writerows(rows)


main()
