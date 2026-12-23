#!/usr/bin/env python3
"""Exploratory, written after the blind counts: rebuild T194 under the conventions found in
scripts/t193_200.py, t156_161.py and t130_133.py, without importing them, and vary one step at a time."""
import contextlib
import io
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1320_recount as t  # noqa: E402

STEPS = ["paragraphs", "odd words", "lines under two words", "column mark <~>"]
PLAN = ("<%> to <$>", "keep", "keep", "break")
CODE = ("new at <%>, @ or page", "drop", "remove", "join")


def blocks(path, how):
    """Paragraphs as (language, page, [(locus, source line, raw text)])."""
    if how == PLAN[0]:
        with contextlib.redirect_stdout(io.StringIO()):  # skipped loci are listed in run1.log
            paras = t.read(path)
        return [(lang, page, [(x[0], x[3], x[2]) for x in lines]) for lang, page, lines in paras]
    lang, out, last = {}, [], None
    for num, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", line)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", line)
        if not m:
            continue
        page, locus, mark, text = m.groups()
        if "<%>" in text or mark == "@" or page != last:
            out.append((lang.get(page), page, []))
        out[-1][2].append((f"{page}.{locus}", num, text))
        last = page
    return out


def words(text, odd, column):
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    text = re.sub(r"<[^>]*>", "", text.replace("<~>", "." if column == "break" else ""))
    text = re.sub(r"\{([^}]*)\}", r"\1", text).replace(",", ".")
    out = [w.strip() for w in text.split(".") if w.strip()]
    if odd == "drop":
        return [w for w in out if re.fullmatch(r"[a-z]+", w)]
    return [re.sub(r"@\d+;", "#", w.replace("'", "")) for w in out]


def build(path, how, odd, short, column):
    out = []
    for lang, page, lines in blocks(path, how):
        if lang not in ("A", "B"):
            continue
        ws = [(locus, num, words(text, odd, column)) for locus, num, text in lines]
        if how != PLAN[0]:
            ws = [x for x in ws if x[2]]
        body = [(locus, num, sum(t.length(w, "benched") for w in x[:-1]), x[-1])
                for locus, num, x in ws[:-1] if x and (short == "keep" or len(x) >= 2)]
        out.append((lang, page, body))
    return out


def pvalue(rows):
    d = [x[4] - x[5] for x in rows]
    rng = random.Random(1)
    real = sum(d) / len(d)
    hits = sum(abs(sum(v * rng.choice((1, -1)) for v in d) / len(d)) >= abs(real) for _ in range(2000))
    return (1 + hits) / 2001


def row(path, choice):
    rows = t.cases(build(path, *choice), "all")
    out = []
    for lang in "AB":
        s = t.summary(rows[lang], "ratio-of-means")
        out += [s["n"], f"{s['before']:.4f}", f"{s['other']:.4f}", f"{s['change']:.4f}",
                f"{pvalue(rows[lang]):.4f}"]
    return rows, out


def main(data, outdir):
    path, out = Path(data), Path(outdir)
    header = ["variant", *STEPS, *(f"{lang} {k}" for lang in "AB" for k in ("n", "before", "other", "change", "p"))]
    variants = [("plan primary", PLAN), ("T194 code", CODE)]
    for i, step in enumerate(STEPS):
        variants.append((f"plan, code's {step}", PLAN[:i] + (CODE[i],) + PLAN[i + 1:]))
        variants.append((f"code, plan's {step}", CODE[:i] + (PLAN[i],) + CODE[i + 1:]))
    table, sets = [], {}
    for name, choice in variants:
        rows, vals = row(path, choice)
        sets[name] = {(lang, x[2]): x for lang in "AB" for x in rows[lang]}
        table.append([name, *choice, *vals])
    t.write(out / "convention.csv", header, table)
    for r in table:
        print(*r, sep=" | ")

    a, b = sets["plan primary"], sets["T194 code"]
    raw = path.read_text(encoding="utf-8").splitlines()
    diff = [[lang, locus, x[3], "plan only" if (lang, locus) in a else "code only", raw[x[3] - 1]]
            for (lang, locus), x in sorted({**a, **b}.items(), key=lambda kv: kv[1][3])
            if ((lang, locus) in a) != ((lang, locus) in b)]
    t.write(out / "line_differences.csv", ["lang", "locus", "source_line", "in", "text"], diff)
    for d in diff:
        x = {**a, **b}[d[0], d[1]]
        print(*d[:4], f"own {x[4]} others {x[5]:.2f} difference {x[4] - x[5]:+.2f}")

    rows = t.cases(build(path, *CODE), "all")
    checks = []
    for name, lang, key, val, dec, ref in t.T194:
        if key == "p":
            mine = t.signflip(rows[lang])["line", "two", "plus-one"]
        else:
            mine = t.summary(rows[lang], "ratio-of-means")[key]
        tol, ok = t.judge(val, mine, key, dec)
        checks.append([name, val, mine if key == "n" else f"{mine:.4f}", f"{tol:.5f}", "exploratory",
                       "yes" if ok else "no", ref])
    t.write(out / "checks_code_convention.csv",
            ["name", "T194", "recount", "tolerance", "deciding", "pass", "file_line"], checks)
    print("code convention, 10000 draws:", sum(c[5] == "yes" for c in checks), "of", len(checks), "pass")
    for c in checks:
        print("  ", *c[:3], c[5])

    last = [ls[-1] for _, _, ls in blocks(path, CODE[0])]
    unclosed = [x for x in last if "<$>" not in x[2]]
    print("code paragraphs:", len(last), "ending on a line without <$>:", len(unclosed), *(x[0] for x in unclosed))


if __name__ == "__main__":
    main(*sys.argv[1:])
