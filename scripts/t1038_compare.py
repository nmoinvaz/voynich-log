"""T1038: compare every number of T391's result file and of findings row F402 with the replayed result file.
Usage: t1038_compare.py OLD.md NEW.md findings.csv OUT.md"""
import csv, re, sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

LANGS = ["Latin", "Italian", "German", "French", "Spanish", "Czech", "Polish", "Hungarian", "Finnish", "Turkish"]
FEATS = ["A*", "V first", "V interior", "V last", "3-runs", "template H"]
VOY = ["Voynich ZL A", "Voynich ZL B", "Voynich IT A", "Voynich IT B"]


def parse(path):
    """{(row, column): (value, line number)} for every table cell that holds a number or a glyph set, and the control line."""
    out, table = {}, None
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("### "): table = line[4:]
        if line.startswith("Sukhotin control:"):
            out[("controls", "line")] = (line, n)
        if line.startswith("Verdict:"):
            out[("verdict", "line")] = (line, n)
        c = [x.strip() for x in line.split("|")[1:-1]]
        if not c or c[0] in ("Language", "Text") or c[0].startswith("-"): continue
        if table and table.startswith("Sukhotin"):
            out[(c[0], "vowels found")] = (c[1], n); out[(c[0], "token agreement")] = (c[2], n)
        elif table == "Features":
            out[(c[0], "group")] = (c[1], n)
            if c[2]: out[(c[0], "vowel-like symbols")] = (c[2], n)
            for f, x in zip(FEATS, c[3:9]): out[(c[0], f)] = (x, n)
            m = re.match(r"(\w+) \(([\d.]+) vs ([\d.]+)\)", c[9])
            if m:
                out[(c[0], "nearest")] = (m[1], n); out[(c[0], "distance to letter")] = (m[2], n)
                out[(c[0], "distance to verbose")] = (m[3], n)
    return out


def rnd(x, places):
    return str(Decimal(x).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP))


def claims(t):
    """(label, text as F402 writes it, value rebuilt from a result table, decisive)."""
    get = lambda r, f: t[(r, f)][0]
    names = sorted({r for r, f in t if f == "A*"})
    verb = [r for r in names if get(r, "group") == "verbose"]
    short = lambda s: s[1:] if s.startswith("0.") else s

    def span(rows, f, places, sep="-"):
        v = [Decimal(get(r, f)) for r in rows]
        return sep.join(short(rnd(x, places)) for x in (min(v), max(v)))

    def pair(f, places):
        return "/".join(short(rnd(get(r, f), places)) for r in VOY[:2])

    agree = [int(get(l, "token agreement").rstrip("%")) for l in LANGS]
    loo = re.search(r"classification (\d+/\d+)", t[("controls", "line")][0])[1]
    out = [
        ("vowel-like glyphs", " ".join(get(VOY[0], "vowel-like symbols").split()), " ".join(get(VOY[0], "vowel-like symbols").split()), True),
        ("Voynich A* range", "A* 1.26-1.30", "A* " + span(VOY, "A*", 2), True),
        ("language A* range", "languages 1.22-1.47", "languages " + span(LANGS, "A*", 2), True),
        ("Voynich first share", "first .25-.30", "first " + span(VOY, "V first", 2), True),
        ("Voynich interior share", "interior .49-.53", "interior " + span(VOY, "V interior", 2), True),
        ("Voynich last share", "last .53-.69", "last " + span(VOY, "V last", 2), True),
        ("Voynich 3-runs", "one class .09-.14", "one class " + span(VOY, "3-runs", 2), True),
        ("language 3-runs", "(languages .01-.12)", "(languages " + span(LANGS, "3-runs", 2) + ")", True),
        ("Voynich template H", "entropy 5.5-5.9 bits", "entropy " + span(VOY, "template H", 1) + " bits", True),
        ("language template H", "(5.2-6.4)", "(" + span(LANGS, "template H", 1) + ")", True),
        ("distance to letter centroid", "distance 1.2-1.5", "distance " + span(VOY, "distance to letter", 1), True),
        ("distance to verbose centroid", "(3.1-3.5)", "(" + span(VOY, "distance to verbose", 1) + ")", True),
        ("verbose 3-runs", "(.20-.29)", "(" + span(verb, "3-runs", 2) + ")", True),
        ("verbose template H", "(7.7-9.3)", "(" + span(verb, "template H", 1) + ")", True),
        ("ZL A A*", "A* ZL A 1.262", "A* ZL A " + get(VOY[0], "A*"), True),
        ("ZL B A*", "ZL B 1.303", "ZL B " + get(VOY[1], "A*"), True),
        ("ZL first A/B", ".251/.298", pair("V first", 3), True),
        ("ZL interior A/B", ".525/.491", pair("V interior", 3), True),
        ("ZL last A/B", ".532/.690", pair("V last", 3), True),
        ("ZL 3-runs A/B", ".094/.136", pair("3-runs", 3), True),
        ("ZL template H A/B", "5.50/5.91", pair("template H", 2), True),
        ("ZL letter distance A/B", "1.22/1.51", pair("distance to letter", 2), True),
        ("ZL verbose distance A/B", "3.53/3.08", pair("distance to verbose", 2), True),
        ("token agreement range", "94-100%", f"{min(agree)}-{max(agree)}%", True),
        ("leave-one-out", "19/19", loo, True),
        ("A 3-runs, ZL / IT", ".094 / .095", " / ".join(short(get(r, "3-runs")) for r in (VOY[0], VOY[2])), False),
        ("B 3-runs, ZL / IT", ".136 / .140", " / ".join(short(get(r, "3-runs")) for r in (VOY[1], VOY[3])), False),
        ("top of natural 3-runs", "Polish .116, Turkish .113", f"Polish {short(get('Polish', '3-runs'))}, Turkish {short(get('Turkish', '3-runs'))}", False),
    ]
    gaps = [(abs(Decimal(get(a, f)) - Decimal(get(b, f))), f, a[-1])
            for a, b in zip(VOY[:2], VOY[2:]) for f in FEATS + ["distance to letter", "distance to verbose"]]
    g = max(gaps)
    return out, g


def main():
    oldp, newp, ledger, outp = sys.argv[1:]
    old, new = parse(oldp), parse(newp)
    md = ["## Result file, cell by cell\n", "| Row | Column | T391 (line) | Replay (line) | Same |", "|---|---|---:|---:|---|"]
    bad = 0
    for k in list(old) + [k for k in new if k not in old]:
        a, b = old.get(k, ("missing", "-")), new.get(k, ("missing", "-"))
        same = a[0] == b[0]; bad += not same
        md.append(f"| {k[0]} | {k[1]} | {a[0]} ({a[1]}) | {b[0]} ({b[1]}) | {'yes' if same else 'NO'} |")
    rows = [(n, r) for n, r in enumerate(csv.reader(open(ledger, encoding="utf-8", newline="")), 1) if r and r[0] == "F402"]
    assert len(rows) == 1
    n, row = rows[0]; text = " ".join(row)
    cl, gap = claims(new)
    md += [f"\n## Findings row F402 (findings.csv record {n})\n", "| Quantity | F402 says | Replay gives | Decisive | Same |", "|---|---|---|---|---|"]
    fbad = 0
    for label, said, got, dec in cl:
        assert said in text, f"F402 does not hold {said!r}"
        same = said == got; fbad += not same
        md.append(f"| {label} | {said} | {got} | {'yes' if dec else 'no'} | {'yes' if same else 'NO'} |")
    assert "IT2a within .02" in text
    md.append(f"| largest ZL to IT2a gap | within .02 | {gap[0]} ({gap[1]}, {gap[2]}) | no | {'yes' if gap[0] <= Decimal('0.02') else 'NO'} |")
    head = [f"Result file: {len(old)} cells, {bad} differ. F402: {len(cl) + 1} quantities, {fbad + (gap[0] > Decimal('0.02'))} differ "
            f"({fbad} of them other than the ZL to IT2a bound).\n"]
    Path(outp).write_text("\n".join(head + md) + "\n", encoding="utf-8")
    print(head[0])


if __name__ == "__main__":
    main()
