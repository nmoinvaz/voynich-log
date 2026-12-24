"""T230 recounted under the reviewed code's conventions, compared with the logged values.
Usage: t1743_code.py OUTDIR"""
import csv
import math
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path.home() / "Source/voynich-research"
ROOT = Path(__file__).resolve().parent.parent
ZL = REPO / "voynich_20261028/data/ZL3b-n.txt"
NAIBBE = REPO / "voynich_20261028/controls/generated/naibbe_ciphertext.txt"
TIMM = REPO / "voynich_phase6/data/timm_generated_text.txt"
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")
KEYS = ["glyphs", "h1", "h2", "len", "sd"]
LABELS = ["Glyph types (>= 0.1%)", "h1 (bits)", "h2, conditional (bits)", "Mean word length",
          "SD of word length"]
BAND = {"h1": .3, "h2": .25, "len": .5, "sd": .4}
LOADERS = {"braces_deleted": True, "braces_kept": False}


def voynich(language, delete_braces):
    """Pages -> paragraphs -> lines -> words (glyph lists)."""
    languages, pages, last = {}, [], None
    for raw in ZL.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            languages[head[1]] = head[2]
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not locus or languages.get(locus[1]) != language:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[3]).replace("<->", ".")
        starts = "<%>" in text or locus[2] == "@"
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{[^}]*\}", "", text) if delete_braces else re.sub(r"\{([^}]*)\}", r"\1", text)
        words = [GLYPH.findall(w) for w in text.replace(",", ".").split(".")
                 if re.fullmatch("[a-z]+", w)]
        if not words:
            continue
        if locus[1] != last:
            pages.append([])
            last = locus[1]
        if starts or not pages[-1]:
            pages[-1].append([])
        pages[-1][-1].append(words)
    return pages


def stream(path, skip_comments):
    return [GLYPH.findall(w) for line in path.read_text(encoding="utf-8").splitlines()
            if not (skip_comments and line.startswith("#")) for w in line.split()]


def flat(pages):
    return [w for page in pages for para in page for line in para for w in line]


def mean(values):
    return sum(values) / len(values)


def wrap(tokens, layout):
    """Fill the layout's paragraphs, each wrapped at its scaled line width; whole pages only."""
    scale = mean([len(w) for w in tokens[:20000]]) / mean([len(w) for w in flat(layout)])
    out, at = [], 0
    for page in layout:
        if at + sum(len(line) for para in page for line in para) > len(tokens):
            break
        new_page = []
        for para in page:
            body = para[:-1] if len(para) > 1 else para
            width = sum(sum(map(len, line)) for line in body) / len(body)
            count = sum(map(len, para))
            lines, line, used = [], [], 0
            for word in tokens[at:at + count]:
                if line and used + len(word) > width * scale:
                    lines.append(line)
                    line, used = [], 0
                line.append(word)
                used += len(word)
            lines.append(line)
            new_page.append(lines)
            at += count
        out.append(new_page)
    return out


def traits(pages):
    words = flat(pages)
    glyphs = Counter(g for w in words for g in w)
    total = sum(glyphs.values())
    symbols = [s for w in words for s in (*w, " ")]
    pairs = Counter(zip(symbols, symbols[1:]))
    first = Counter(symbols[:-1])
    count = sum(pairs.values())
    lengths = [len(w) for w in words]
    mu = mean(lengths)
    return {"tokens": len(words),
            "glyphs": sum(c >= .001 * total for c in glyphs.values()),
            "h1": -sum(c / total * math.log2(c / total) for c in glyphs.values()),
            "h2": -sum(c / count * math.log2(c / first[a]) for (a, _), c in pairs.items()),
            "len": mu,
            "sd": math.sqrt(mean([(n - mu) ** 2 for n in lengths]))}


def inside(key, value, target):
    return abs(value - target) <= (.25 * target if key == "glyphs" else BAND[key])


def show(key, value):
    return str(value) if key == "glyphs" else f"{value:.2f}"


def count(delete_braces):
    out = {}
    for language in "AB":
        layout = voynich(language, delete_braces)
        out[language] = {"Voynich": traits(layout),
                         "Naibbe": traits(wrap(stream(NAIBBE, False), layout)),
                         "Timm": traits(wrap(stream(TIMM, True), layout))}
    return out


def logged():
    """Cells of the two t230.md tables as {(layout, row label, column): text}."""
    cells, layout = {}, None
    for line in (ROOT / "results/t230.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("### Layout"):
            layout = line.split()[-1]
        elif line.startswith("|") and layout:
            parts = [p.strip() for p in line.strip("|").split("|")]
            for column, text in zip(("Voynich", "Naibbe", "Timm"), parts[1:]):
                cells[layout, parts[0], column] = text
    return cells


def token_counts():
    """Token counts printed in the T209 report's table headers."""
    out, layout = {}, None
    for line in (ROOT / "results/t209_scorecard.md").read_text(encoding="utf-8").splitlines():
        head = re.match(r"## T209: scorecard, ([AB]) layout", line)
        if head:
            layout = head[1]
        for name, number in re.findall(r"(Timm|Naibbe) \(([\d,]+)\)", line):
            out[layout, name] = int(number.replace(",", ""))
    return out


def t209_core_misses():
    """Crosses in the non-layout rows of the T209 tables."""
    out, layout, names = Counter(), None, []
    for line in (ROOT / "results/t209_scorecard.md").read_text(encoding="utf-8").splitlines():
        head = re.match(r"## T209: scorecard, ([AB]) layout", line)
        if head:
            layout = head[1]
        elif line.startswith("## "):
            layout = None
        if not layout or not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if parts[0] == "Trait":
            names = [p.split(" (")[0] for p in parts]
        elif "(layout)" not in line and not parts[0].startswith(("Core", "-")):
            for name, cell in zip(names[2:], parts[2:]):
                out[layout, name] += "✗" in cell
    return out


def main():
    outdir = Path(sys.argv[1])
    target, counts = logged(), {name: count(flag) for name, flag in LOADERS.items()}
    with open(outdir / "values.txt", "w", encoding="utf-8") as f:
        for loader, result in counts.items():
            for language, texts in result.items():
                for text, values in texts.items():
                    f.write(f"{loader} {language} {text} " + " ".join(
                        f"{k}={v:.4f}" if isinstance(v, float) else f"{k}={v}"
                        for k, v in values.items()) + "\n")
    rows = []

    def add(name, want, got, tolerance="exact", deciding="yes"):
        rows.append([name, want, got, tolerance, deciding, "yes" if str(want) == str(got) else "no"])

    for loader, result in counts.items():
        deciding = "yes" if loader == "braces_kept" else "no"
        for language, texts in result.items():
            voy = texts["Voynich"]
            for key, label in zip(KEYS, LABELS):
                for text, values in texts.items():
                    cell = target[language, label, text]
                    number = cell.split()[0]
                    add(f"{loader} {language} {text} {key}", number, show(key, values[key]),
                        "exact" if key == "glyphs" else "last printed digit", deciding)
                    if text != "Voynich":
                        mark = "✓" if inside(key, values[key], voy[key]) else "✗"
                        add(f"{loader} {language} {text} {key} mark", cell.split()[1], mark,
                            deciding=deciding)
            for text in ("Naibbe", "Timm"):
                missed = sum(not inside(k, texts[text][k], voy[k]) for k in KEYS)
                add(f"{loader} {language} {text} misses",
                    target[language, "Distribution traits missed (of 5)", text], missed,
                    deciding=deciding)
        # the F230 row's numbers
        a, b = result["A"], result["B"]
        add(f"{loader} F230 length Naibbe A", "4.79", f"{a['Naibbe']['len']:.2f}", deciding=deciding)
        add(f"{loader} F230 length Voynich A", "4.15", f"{a['Voynich']['len']:.2f}", deciding=deciding)
        for text, want in (("Naibbe", "2.15/2.16"), ("Timm", "2.17/2.18"), ("Voynich", "2.32/2.09")):
            add(f"{loader} F230 h2 {text}", want, f"{a[text]['h2']:.2f}/{b[text]['h2']:.2f}",
                deciding=deciding)
        for language in "AB":
            for text in ("Timm", "Naibbe"):
                add(f"{loader} {language} {text} tokens (T209)", token_counts()[language, text],
                    result[language][text]["tokens"], deciding="no")
    core = t209_core_misses()
    for text, want in (("Naibbe", "7/7"), ("Timm", "7/5")):
        add(f"F230 core misses {text}", want, f"{core['A', text]}/{core['B', text]}")
    with open(outdir / "checks.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["name", "target", "recount", "tolerance", "deciding", "pass"])
        out.writerows(rows)
    print((outdir / "values.txt").read_text(), end="")
    for deciding in ("yes", "no"):
        part = [r for r in rows if r[4] == deciding]
        print(f"deciding={deciding}: {sum(r[5] == 'yes' for r in part)}/{len(part)} pass")
    for row in rows:
        if row[5] == "no":
            print("FAIL", row)


main()
