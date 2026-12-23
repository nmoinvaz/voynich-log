"""T403 under the reviewed conventions, one toggle per unstated step. Usage: t1339_compare.py DL OUT"""
import csv
import json
import os
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1339_recount as rc  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPORT = "results/t403/t403.md"
ROWS = ("ZL A", "ZL B", "IT A", "IT B")
FIELDS = ("pairs", "sub", "ins", "del", "swap")
REVIEWED = dict(pages="rv", loci="P", comma="split", gap="arrow", odd="drop",
                symbols="glyphs", pool="all", reading="first", braces="keep")
TOGGLES = (
    ("loci", "all", "Paragraph (P) loci only", "all loci"),
    ("pages", "all", "Pages f<n>r/v only, so fRos is skipped", "every page"),
    ("symbols", "letters", "A symbol is a glyph: cth ckh cph cfh ch sh or one letter", "one EVA letter"),
    ("comma", "join", "A comma splits words", "a comma joins"),
    ("gap", "none", "<-> splits words", "<-> joins"),
    ("gap", "both", "<~> joins words", "<~> splits"),
    ("odd", "keep", "A word with any non a-z character is dropped", "it is kept"),
    ("pool", "nonbase", "Base types are also variants, so two base types one edit apart count twice",
     "only non-base variants"),
    ("reading", "second", "[a:b] takes the first reading", "the second"),
    ("braces", "drop", "{..} keeps its letters", "the word is dropped"),
)
F427 = (("ZL A", "swap", ".0080", "ZL A .0080"), ("ZL B", "swap", ".0084", "B .0084"),
        ("IT A", "swap", ".0081", ".0081/"), ("IT B", "swap", ".0086", "/.0086"),
        ("ZL A", "pairs", "6783", "6,783"), ("ZL B", "pairs", "5628", "and 5,628"))


def read(path):
    """Yield (page, language, locus type, text)."""
    lang = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\r\n")
            m = rc.PAGE.match(line)
            if m:
                found = rc.re.search(r"\$L=([AB])", m.group(2) or "")
                lang[m.group(1)] = found.group(1) if found else None
                continue
            m = rc.LOCUS.match(line)
            if m:
                yield m.group(1), lang.get(m.group(1)), m.group(2), m.group(3)


def cell(data, cfg):
    out = {}
    for name in ROWS:
        src, lang = name.split()
        rows = []
        for page, row_lang, kind, text in data[src]:
            if cfg["pages"] == "rv" and not rc.re.fullmatch(r"f\d+[rv]\d?", page):
                continue
            if cfg["reading"] == "second":
                text = rc.re.sub(r"\[[^\]:]*:([^\]:]*)[^\]]*\]", r"\1", text)
            if cfg["braces"] == "drop":
                text = text.replace("{", "?{")
            if cfg["gap"] == "arrow":
                text = text.replace("<->", ".")
            rows.append((row_lang, kind, text))
        inner = dict(cfg, gap="split" if cfg["gap"] == "both" else "join")
        out[name] = rc.count(rc.tokens(rows, lang, inner), inner)
    return out


def share(row):
    return Fraction(row["swap"], row["pairs"])


def checks(res):
    lines = (ROOT / REPORT).read_text(encoding="utf-8").splitlines()
    out, printed_rows = [], {}
    for n, line in enumerate(lines, 1):
        for name in ROWS:
            if line.startswith(f"| Voynich {name} |"):
                v = [x.strip() for x in line.strip("|").split("|")][1:]
                printed_rows[name] = n
                for field, value in zip(FIELDS, v):
                    got = res[name][field]
                    out.append((f"{name} {field}", f"{REPORT}:{n}", value, got, "exact", got == int(value)))
                ok = abs(share(res[name]) - Fraction(v[5])) <= Fraction(1, 20000)
                out.append((f"{name} T", f"{REPORT}:{n}", v[5], f"{float(share(res[name])):.6f}", ".00005", ok))
    assert set(printed_rows) == set(ROWS)
    n, line = next((n, t) for n, t in enumerate(lines, 1) if "highest plain T" in t)
    bar = line.split("highest plain T ")[1].rstrip(".")
    top = max(share(res["ZL A"]), share(res["ZL B"]))
    out.append(("call: ZL A and B T <= highest plain T", f"{REPORT}:{n}", bar, f"{float(top):.6f}",
                "exact", top <= Fraction(bar)))
    ledger = (ROOT / "findings.csv").read_text(encoding="utf-8").splitlines()
    n, line = next((n, t) for n, t in enumerate(ledger, 1) if t.startswith("F427,"))
    for name, field, value, quote in F427:
        assert quote in line, quote
        if field == "pairs":
            got, tol, ok = res[name]["pairs"], "exact", res[name]["pairs"] == int(value)
        else:
            got, tol = f"{float(share(res[name])):.6f}", ".00005"
            ok = abs(share(res[name]) - Fraction(value)) <= Fraction(1, 20000)
        out.append((f"F427 {name} {'T' if field == 'swap' else field}", f"findings.csv:{n}",
                    value, got, tol, ok))
    return out


def call(res, bar=Fraction("0.0139")):
    """Not dyslexic-like needs ZL A and B T <= the highest plain T, as printed."""
    return "holds" if max(share(res["ZL A"]), share(res["ZL B"])) <= bar else "fails"


def letter_swaps(data):
    """Count EVA-letter swaps per ZL language, and those that cross a bench and a gallows."""
    cfg = dict(REVIEWED, symbols="letters", gap="join")
    rows = [(lang, kind, text.replace("<->", ".")) for page, lang, kind, text in data["ZL"]
            if rc.re.fullmatch(r"f\d+[rv]\d?", page)]
    bench = {frozenset(a + b) for a in "ch" for b in "ktpf"}
    out = {}
    for lang in "AB":
        freq = rc.Counter(tuple(t) for t in rc.tokens(rows, lang, cfg))
        alphabet = sorted({c for w in freq for c in w})
        total = inside = 0
        for b in sorted(w for w, c in freq.items() if c >= 5):
            for v in rc.neighbours(b, alphabet)["swap"] & set(freq):
                i = next(i for i in range(len(b)) if b[i] != v[i])
                total += 1
                inside += frozenset(b[i:i + 2]) in bench
        out[f"ZL {lang}"] = dict(swaps=total, bench_gallows=inside)
    return out


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    rc.lower_priority()
    dl, out = sys.argv[1], sys.argv[2]
    data = {k: list(read(os.path.join(dl, v))) for k, v in rc.SOURCES.items()}
    res = cell(data, REVIEWED)
    base = checks(res)
    os.makedirs(out, exist_ok=True)
    write_csv(os.path.join(out, "checks.csv"),
              ("check", "file_line", "printed", "recount", "tolerance", "verdict"),
              [r[:5] + ("pass" if r[5] else "fail",) for r in base])
    unstated, toggles = [], {}
    for key, value, chosen, other in TOGGLES:
        alt = cell(data, dict(REVIEWED, **{key: value}))
        toggles[f"{key}={value}"] = alt
        unstated.append((chosen, other, sum(not r[5] for r in checks(alt)), call(alt),
                         *(f"{alt[n]['pairs']}/{alt[n]['swap']}" for n in ROWS),
                         f"{float(share(alt['ZL A'])):.4f}", f"{float(share(alt['ZL B'])):.4f}"))
    write_csv(os.path.join(out, "unstated.csv"),
              ("reviewed_convention", "alternative", "failed_checks", "call",
               *(f"{n.replace(' ', '_')}_pairs/swaps" for n in ROWS), "ZL_A_T", "ZL_B_T"), unstated)
    blind = json.loads((Path(out) / "blind.json").read_text()) if (Path(out) / "blind.json").exists() else None
    with open(os.path.join(out, "reviewed.json"), "w", newline="\n") as f:
        json.dump(dict(cfg=REVIEWED, rows=res, toggles=toggles, letter_swaps=letter_swaps(data)),
                  f, indent=1, sort_keys=True)
        f.write("\n")
    print("checks", len(base), "failed", sum(not r[5] for r in base))
    if blind:
        print("negative control (blind default) failed", sum(not r[5] for r in checks(blind["default"])))
    for name in ROWS:
        r = res[name]
        print(name, r, f"sub+ins {(r['sub'] + r['ins']) / r['pairs']:.4f} del {r['del'] / r['pairs']:.4f}")
    print(letter_swaps(data))
    for u in unstated:
        print(u)


if __name__ == "__main__":
    main()
