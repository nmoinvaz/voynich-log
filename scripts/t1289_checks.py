"""Recount under the reviewed parse, compare with every reported figure, write checks.csv and unstated.csv.

Usage: t1289_checks.py [OUTDIR]"""
import csv
import hashlib
import html
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "results/t1289"
GLYPHS = ("p", "f", "cph", "cfh")
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
SHA = {"ZL3b-n": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
       "IT2a-n": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"}
# True is the reviewed convention, False is the blind first pass
REVIEWED = dict(at_starts=True, tilde_joins=True, body_partners=True)


def parse(tr, opt):
    """A+B paragraph lines as (language, starts_paragraph, words as glyph tuples)."""
    lang, out = {}, []
    for raw in (DL / "ivtff" / f"{tr}.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&/]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        s = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        if not opt["tilde_joins"]:
            s = s.replace("<~>", ".")
        start = "<%>" in s or (opt["at_starts"] and m[2] == "@")
        s = re.sub(r"<[^>]*>", "", s).replace("{", "").replace("}", "").replace(",", ".")
        ws = [tuple(UNIT.findall(w)) for w in s.split(".") if re.fullmatch(r"[a-z]+", w.strip())]
        if ws:
            out.append((lang[m[1]], start, ws))
    return out


def layout(rows, langs):
    return [(start, ws) for lang, start, ws in rows if lang in langs]


def split(lines):
    first, body = [], Counter()
    for start, ws in lines:
        if start:
            first += ws
        else:
            body.update(ws)
    return first, body


def swaps(lines, g, opt, place="first"):
    """Token count, written share and {partner: share} for first-line or body words holding g."""
    first, body = split(lines)
    words = first if place == "first" else list(body.elements())
    words = [w for w in words if g in w]
    seen = body if opt["body_partners"] else [w for _, ws in lines for w in ws]
    partners = sorted({x for w in seen for x in w} - {g})
    need = 1 if place == "first" else 2
    n = len(words)
    written = sum(body[w] >= need for w in words) / max(n, 1)
    shares = {x: sum(body[tuple(x if y == g else y for y in w)] > 0 for w in words) / max(n, 1)
              for x in partners}
    return n, written, shares


def ranked(shares):
    return sorted(((v, x) for x, v in shares.items()), reverse=True)


def call(n, written, shares):
    (s1, x1), (s2, _) = ranked(shares)[:2]
    return x1 if n >= 30 and s1 >= .5 and s1 - s2 >= .15 and s1 - written >= .15 else "-"


def latin(plain=False):
    raw = (DL / "bible/Latin.xml").read_text(encoding="utf-8")
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, re.S):
        if plain:
            yield from re.findall(r"[a-z]+", seg.lower())
            continue
        for w in re.findall(r"[^\W\d_]+", html.unescape(seg).lower()):
            t = "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")
            t = "".join({"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}.get(c, c)
                        for c in t)
            t = "".join(c for c in t if c.isalpha()).replace("w", "uu").replace("j", "i").replace("k", "c")
            if t:
                yield t


def pour(lines, plain=False):
    words = latin(plain)
    return [(start, [tuple(next(words)) for _ in ws]) for start, ws in lines]


def plant(poured, letters, seed, body_rate=0.0, rate=0.8):
    r = random.Random(seed)
    out = []
    for start, ws in poured:
        p = rate if start else body_rate
        out.append((start, [tuple("K" if p and y in letters and r.random() < p else y for y in w) for w in ws]))
    return out


def placebo(lines, seed, draws):
    """Rule calls when random body lines stand in for first lines: per glyph hits and tries."""
    body = [ws for start, ws in lines if not start]
    nfirst = sum(start for start, _ in lines)
    r = random.Random(seed)
    hits, tried = Counter(), Counter()
    for _ in range(draws):
        chosen = set(r.sample(range(len(body)), nfirst))
        fake = [(i in chosen, ws) for i, ws in enumerate(body)]
        first, rest = split(fake)
        cnt = Counter(y for w in first for y in w)
        for g in ["p", "f", "cph", "cfh", "t", "k", "cth", "ckh", "l", "r", "s", "d", "n", "m", "o", "a",
                  "y", "q", "e"]:
            if cnt[g] < 30 or not any(g in w for w in rest):
                continue
            n, wr, sh = swaps(fake, g, REVIEWED)
            if n < 30:
                continue
            tried[g] += 1
            hits[g] += call(n, wr, sh) != "-"
    return hits, tried


def pct(x):
    """Integer percent, half up, free of binary rounding error."""
    return int(x * 100 + 0.5 + 1e-9)


class Checks:
    def __init__(self):
        self.rows = []

    def add(self, name, claimed, got, tolerance, deciding, ok):
        self.rows.append([name, claimed, got, tolerance, "yes" if deciding else "no", "yes" if ok else "no"])

    def count(self, name, claimed, got, deciding):
        self.add(name, claimed, got, "exact", deciding, claimed == got)

    def share(self, name, claimed, value, deciding):
        self.add(name, f"{claimed}%", f"{pct(value)}% ({value:.6f})", "same integer percent", deciding,
                 claimed == pct(value))

    def partner(self, name, claimed, rank, shares, value_claimed, deciding):
        """Named partner has the printed share and sits at the printed rank; equal percents may swap."""
        order = ranked(shares)
        at_rank = order[rank][1]
        ok = pct(shares[claimed]) == value_claimed and pct(order[rank][0]) == value_claimed
        self.add(name, claimed, at_rank, "partner at rank, printed percent", deciding, ok)


# layout, glyph, tokens, written, best, share, second, share: the two T376 reports
REPORT = {
    "ZL3b-n": """latin K 852 0 c 72 s 8
A+B p 1061 32 t 54 k 53
A+B f 274 14 k 54 t 49
A+B cph 124 45 k 69 cth 67
A+B cfh 44 20 cth 75 ckh 73
A p 262 6 t 50 k 50
A f 83 4 k 45 t 40
A cph 68 41 ckh 68 k 65
A cfh 22 18 t 68 cth 68
B p 799 33 t 49 l 48
B f 191 16 k 49 t 45
B cph 56 32 cth 68 k 62
B cfh 22 5 ckh 64 cth 59""",
    "IT2a-n": """latin K 906 0 c 75 s 8
A+B p 1069 33 t 55 k 55
A+B f 288 13 k 50 t 48
A+B cph 128 41 k 67 ckh 66
A+B cfh 47 19 ckh 64 cth 62
A p 262 5 t 52 k 50
A f 90 3 t 37 k 37
A cph 71 37 t 66 ckh 63
A cfh 25 24 ckh 60 ch 60
B p 807 34 t 49 k 48
B f 198 16 k 48 t 43
B cph 57 30 cth 65 k 58
B cfh 22 0 d 55 ckh 55"""}
BODY = {"ZL3b-n": [("p", 197, 49, 71, 67), ("f", 66, 27, 59, 59)],
        "IT2a-n": [("p", None, 46, 69, 63)]}


def report_checks(c, rows, tr, opt):
    lat = {}
    for line in REPORT[tr].splitlines():
        where, g, n, wr, x1, s1, x2, s2 = line.split()
        if where == "latin":
            lines = plant(pour(layout(rows, "AB")), "c", 376)
        else:
            lines = layout(rows, where.replace("+", ""))
        got_n, got_wr, shares = swaps(lines, g, opt)
        name = f"{tr} {where} {g}"
        in_finding = where == "latin" and tr == "ZL3b-n"
        core = where == "A+B" and (tr == "ZL3b-n" or g in ("p", "f"))
        deciding = core or in_finding
        c.count(f"{name} first-line tokens", int(n), got_n, core)
        c.share(f"{name} written", int(wr), got_wr, deciding)
        for rank, x, s in ((0, x1, int(s1)), (1, x2, int(s2))):
            which = "best" if rank == 0 else "second"
            c.share(f"{name} {which} share ({x})", s, shares[x], deciding)
            c.partner(f"{name} {which} partner", x, rank, shares, s, deciding)
        got_call = call(got_n, got_wr, shares)
        want = "c" if where == "latin" else "-"
        c.add(f"{name} rule call", want, got_call, "exact", where in ("A+B", "latin"), got_call == want)
        if where == "latin":
            lat = (got_n, got_wr, shares)
    return lat


def body_checks(c, rows, tr, opt):
    lines = layout(rows, "AB")
    for g, n, wr, t, k in BODY[tr]:
        got_n, got_wr, shares = swaps(lines, g, opt, "body")
        name = f"{tr} A+B {g} body"
        if n:
            c.count(f"{name} tokens", n, got_n, True)
        c.share(f"{name} written (seen again)", wr, got_wr, True)
        c.share(f"{name} to t", t, shares["t"], True)
        c.share(f"{name} to k", k, shares["k"], True)


def extra_checks(c, rows):
    lines = layout(rows, "AB")
    for g, partner, claimed, place in (("f", "body", 32, "body"), ("f", "t", 35, "first"), ("f", "k", 40, "first")):
        x = "t" if partner == "body" else partner
        _, wr, sh = swaps(lines, g, REVIEWED, place)
        if partner == "body":
            x = ranked(sh)[0][1]
        got = pct(sh[x]) - pct(wr)
        c.add(f"ZL3b-n f point gain, {place} lines, to {x}", claimed, got, "difference of printed percents",
              False, got == claimed)
    poured = pour(lines)
    for letters, want in (("cs", "s"), ("ct", "t"), ("ae", "-"), ("ei", "-"), ("ts", "-"), ("co", "-")):
        got = call(*swaps(plant(poured, letters, 5), "K", REVIEWED))
        c.add(f"F390 caveat: planted class {'|'.join(letters)} call", want, got, "exact", False, got == want)
    hits, tried = placebo(lines, 1, 100)
    total = (sum(hits.values()), sum(tried.values()))
    each = " ".join(f"{g}={hits[g]}/{tried[g]}" for g in tried)
    same = [g for g in tried if (hits[g], tried[g]) == (1, 98)]
    c.add("F390 caveat: placebo false positives (review seed 1)", "1/98",
          f"all glyphs {total[0]}/{total[1]}; glyphs at 1/98: {' '.join(same) or 'none'}; {each}",
          "exact", False, total == (1, 98) or bool(same))
    return total


def control_readings(rows):
    """ZL control figures under each blind reading alone: rows for unstated.csv."""
    lines = layout(rows, "AB")

    def figures(plain=False, rate=0.8):
        n, _, sh = swaps(plant(pour(lines, plain), "c", 376, rate=rate), "K", REVIEWED)
        return n, pct(sh["c"]), pct(sh["s"])

    base = figures()
    out = []
    for got, key, what, readings in (
            (figures(plain=True), "control_text", "Latin text and word cleaning for the control",
             "Blind: Vulgate, a-z runs only. Reviewed: accents stripped, ligatures split, j>i, k>c, w>uu."),
            (figures(rate=1.0), "control_rate", "Share of first-line c written K",
             "Blind: every c. Reviewed: each c with p = .8, Random(376). Makes the control figures draw-based.")):
        moved = sum(a != b for a, b in zip(base, got))
        dec = sum(a != b for a, b in zip(base[1:], got[1:]))
        out.append([key, what, readings, moved, dec,
                    f"tokens, c, s: {got[0]}, {got[1]}%, {got[2]}% against {base[0]}, {base[1]}%, {base[2]}%"])
    return out


def own_draws(rows):
    """Own seeds: how far the two draw-based figures move."""
    out = []
    poured = pour(layout(rows, "AB"))
    vals = {"tokens": [], "c": [], "s": []}
    for seed in range(12890, 13090):
        n, _, sh = swaps(plant(poured, "c", seed), "K", REVIEWED)
        vals["tokens"].append(n)
        vals["c"].append(100 * sh["c"])
        vals["s"].append(100 * sh["s"])
    for key, claimed in (("tokens", 852), ("c", 72), ("s", 8)):
        v = vals[key]
        mean = sum(v) / len(v)
        sd = (sum((a - mean) ** 2 for a in v) / (len(v) - 1)) ** .5
        out.append(f"control {key}: reported {claimed}, own 200 seeds mean {mean:.3f} sd {sd:.3f} "
                   f"min {min(v):.3f} max {max(v):.3f} z {(claimed - mean) / sd:+.2f}")
    hits, tried = placebo(layout(rows, "AB"), 1289, 300)
    h, t = hits["p"], tried["p"]
    p = h / t
    se = (p * (1 - p) / 98) ** .5
    out.append(f"placebo for p: own 300 draws {h}/{t} = {p:.5f}; reported 1/98 = {1 / 98:.5f}; "
               f"3 SE at n=98 is {3 * se:.5f}; within: {abs(1 / 98 - p) <= 3 * se}; "
               f"all glyphs {sum(hits.values())}/{sum(tried.values())}")
    out.append("placebo per glyph: " + " ".join(f"{g}={hits[g]}/{tried[g]}" for g in tried))
    return out


UNSTATED = [
    ("first_line", "at_starts", "Which lines open a paragraph",
     "Blind: lines holding <%>. Reviewed: also every locus marked @, with or without <%>."),
    ("tilde", "tilde_joins", "How <~> splits words",
     "Blind: word break. Reviewed: tag deleted, so the two sides join."),
    ("partners", "body_partners", "Which glyphs may be swap partners",
     "Blind: every other unit in the text. Reviewed: every other unit in body words."),
]


def deciding_values(rows_by_tr, opt_over):
    c = Checks()
    opt = {**REVIEWED, **opt_over}
    for tr in SHA:
        rows = parse(tr, opt)
        report_checks(c, rows, tr, opt)
        body_checks(c, rows, tr, opt)
    return c.rows


def write(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for tr, want in SHA.items():
        got = hashlib.sha256((DL / "ivtff" / f"{tr}.txt").read_bytes()).hexdigest()
        print(f"{tr} sha256 {got} {'as planned' if got == want else 'DIFFERS'}")
        if got != want:
            return 1
    c = Checks()
    parsed = {tr: parse(tr, REVIEWED) for tr in SHA}
    for tr, rows in parsed.items():
        report_checks(c, rows, tr, REVIEWED)
        body_checks(c, rows, tr, REVIEWED)
    extra_checks(c, parsed["ZL3b-n"])
    write(OUT / "checks.csv", ["name", "T376", "recount", "tolerance", "deciding", "pass"], c.rows)

    base = deciding_values(parsed, {})
    table = []
    for key, flag, what, readings in UNSTATED:
        alt = deciding_values(parsed, {flag: False})
        moved = [a for a, b in zip(base, alt) if a[2] != b[2]]
        flipped = [b for a, b in zip(base, alt) if a[5] != b[5]]
        dec = [b for b in flipped if b[4] == "yes" and b[5] == "no"]
        example = f"e.g. {dec[0][0]}: {dec[0][2]} against {dec[0][1]}" if dec else ""
        table.append([key, what, readings, len(moved), len(dec), example])
    table += control_readings(parsed["ZL3b-n"])
    table += [
        ["control_units", "Glyph units of the Latin control", "Both: single letters.", 0, 0, ""],
        ["weighting", "Shares over tokens or types", "Both: tokens.", 0, 0, ""],
        ["body_seen_again", "Attestation of a body word as written",
         "Blind and reviewed: another body token. Stated only in F390's caveat.", 0, 0, ""],
        ["ab_pages", "Meaning of A+B", "Both: pages with $L=A or B, one pooled body list.", 0, 0, ""],
        ["glyph_units", "p and f inside cph and cfh", "Both: cth ckh cph cfh ch sh are single units.", 0, 0, ""],
        ["uncertain", "Comma, alternate reading, unreadable word",
         "Both: comma splits, first reading kept, word dropped.", 0, 0, ""],
        ["loci", "Which loci count", "Both: P* loci only.", 0, 0, ""]]
    write(OUT / "unstated.csv",
          ["id", "step", "readings", "values_moved", "deciding_failures_under_blind_reading", "case"], table)

    for line in own_draws(parsed["ZL3b-n"]):
        print(line)
    for flag in (True, False):
        print(f"checks {'deciding' if flag else 'not deciding'}: "
              f"{sum(r[5] == 'yes' for r in c.rows if (r[4] == 'yes') == flag)} pass of "
              f"{sum((r[4] == 'yes') == flag for r in c.rows)}")
    for r in c.rows:
        if r[5] == "no":
            print("FAIL", r[0], "| claimed", r[1], "| got", r[2], "| deciding", r[4])
    return 0


if __name__ == "__main__":
    sys.exit(main())
