"""Recount T974's rank-frequency curvature from its stated rule.

usage: t1003_recount.py DL MEDIEVAL OUT
Writes phase1/ (choices made before reading T974's code), then the recount under T974's
conventions, one-step ablations and checks.csv.
"""
from collections import Counter
from hashlib import sha256
from html import unescape
from io import BytesIO
from math import floor, log
from pathlib import Path
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from zipfile import ZipFile

HERNE = "t652_herne/spreadsheets.zip"
DUTCH = {"1805-1808": ("dialogenGreg1_3", "dialogenGreg4"), "2485": ("regelBened",),
         "2849-51": ("handelingenapostelen",), "2877-78": ("HadBrief",), "2879-80": ("HadBrief",),
         "2979": ("evangMat",), "3091": ("tabernRuusbr",), "941": ("HadBrief",),
         "920": ("sevenslotenRuus",), "8224": ("horlogium",),
         "O 256": ("evangMath", "evangLuc", "evangMarc", "evangJoh"), "12.857": ("evang",),
         "65": ("horlogium",)}
CELLS = [(reading, lang) for reading in ("ZL3b", "IT2a") for lang in "AB"]
BIBLES = ("French", "Dutch")
# phase 1 pattern, then T974's: (page header, locus line)
PATTERNS = {False: (r"<(f\w+)>\s*<!(.*)>", r"<(f\w+)\.\w+,[@+*=&~/](\w\w)[^>]*>\s*(.*)"),
            True: (r"<(f\d+[rv]\d?)>\s*<!(.*)>", r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?(\w+)>\s*(.*)")}
STEPS = {"join": "<-> and <~> removed without splitting the word",
         "ids": "page and locus patterns: numbered folios only, no / position",
         "body": "Bible read from <text, header left out",
         "entity": "Bible entities left encoded",
         "cont": "H1 words that continue across a line are dropped, with the fragment above"}
ALL = frozenset(STEPS)


def voynich_words(text, on):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[-~]>", "" if "join" in on else " ", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}]", "", text)
    # @123; holds no separator, so the word that carries it fails the a-z test below
    return [w for w in re.split(r"[\s.,]+", text) if re.fullmatch("[a-z]+", w)]


def cells_of(path, reading, on):
    page_re, locus_re = (re.compile(p) for p in PATTERNS["ids" in on])
    lang, out = {}, {"A": [], "B": []}
    for line in path.read_text(encoding="utf-8").splitlines():
        if m := page_re.match(line):
            found = re.search(r"\$L=(\w)", m[2])
            lang[m[1]] = found[1] if found else None
        elif (m := locus_re.match(line)) and m[2].startswith("P") and lang.get(m[1]) in out:
            out[lang[m[1]]] += voynich_words(m[3], on)
    return {(reading, k): v for k, v in out.items()}


def bible_words(path, on):
    text = path.read_text(encoding="utf-8")
    if "body" in on:
        text = text[text.index("<text"):]
    text = re.sub(r"<[^>]*>", " ", text)
    if "entity" not in on:
        text = unescape(text)
    return re.findall(r"[^\W\d_]+", text.lower())


def sheet_rows(data):
    with ZipFile(BytesIO(data)) as book:
        strings = ["".join(e.itertext()) for e in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        for e in ET.fromstring(book.read("xl/worksheets/sheet1.xml")).findall(".//{*}row"):
            row = {}
            for c in e.findall("{*}c"):
                value = "".join(c.itertext())
                col = "".join(ch for ch in c.get("r") if ch.isalpha())
                row[col] = strings[int(value)] if c.get("t") == "s" else value
            yield row


def letters(line):
    base = unicodedata.normalize("NFD", line.casefold())
    return "".join(c if c.isalpha() else " " for c in base
                   if not unicodedata.category(c).startswith("M")).split()


# the T652 reader's Herne rows; with "cont", T942's treatment of continued words
def h1_words(folder, on):
    with ZipFile(folder / HERNE) as archive:
        records = sheet_rows(archive.read("spreadsheets/manuscript_data_metadata.xlsx"))
    header = next(records)
    if [header[c] for c in "BHKRS"] != ["codex_sig", "region_type", "text", "content", "language"]:
        raise ValueError("unexpected spreadsheet columns")
    herne = {shelf: [] for shelf in DUTCH}
    for row in records:
        shelf = row["B"].split(", ")[-1]
        if (shelf in DUTCH and row.get("R") in DUTCH[shelf]
                and row.get("H", "paragraph") == "paragraph" and row.get("S") == "middledutch"):
            block = [(t.strip(), w) for t in row.get("K", "").splitlines() if (w := letters(t))]
            if block:
                herne[shelf].append(block)
    h1 = herne["1805-1808"]
    if "cont" not in on:
        return [w for block in h1 for _, words in block for w in words]
    vocab = Counter(w for blocks in herne.values() for b in blocks for _, ws in b for w in ws[1:-1])
    out = []
    for block in h1:
        lines = []
        for i, (text, words) in enumerate(block):
            if i and not text.startswith(("¶", "⁋")):
                prev, before = block[i - 1]
                if (prev.endswith(tuple("-‐‑⸗=¬")) or vocab[before[-1] + words[0]] > vocab[words[0]]
                        or (not vocab[words[0]] and not unicodedata.category(prev[-1]).startswith("P"))):
                    words = words[1:]
                    if lines:
                        lines[-1] = lines[-1][:-1]
            if words:
                lines.append(words)
        out += [w for line in lines for w in line]
    return out


def slope(freq, a, b):
    xs = [log(r) for r in range(a, b + 1)]
    ys = [log(f) for f in freq[a - 1:b]]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def fit(tokens):
    ranked = sorted(Counter(tokens).items(), key=lambda kv: (-kv[1], kv[0]))
    freq = [n for _, n in ranked]
    if len(freq) < 300:
        raise ValueError(f"only {len(freq)} types")
    head, body = slope(freq, 1, 10), slope(freq, 11, 300)
    return ranked, head, body, body - head


def cut(words, n):
    if len(words) < n:
        raise ValueError(f"text of {len(words)} tokens is shorter than {n}")
    start = floor(.45 * (len(words) - n))
    return words[start:start + n]


def save(path, header, rows):
    path.write_text("".join(",".join(map(str, r)) + "\n" for r in [header, *rows]), encoding="utf-8")


def recount(dl, meddl, on):
    cells = {}
    for reading in ("ZL3b", "IT2a"):
        cells |= cells_of(dl / f"ivtff/{reading}-n.txt", reading, on)
    texts = {b: bible_words(dl / f"bible/{b}.xml", on) for b in BIBLES}
    texts["H1"] = h1_words(meddl, on)
    rows, ranks = {}, {}
    for reading, lang in CELLS:
        name = f"{reading}-{lang}"
        tokens = cells[reading, lang]
        for text, words in [("manuscript", tokens), *((t, cut(w, len(tokens))) for t, w in texts.items())]:
            ranked, head, body, c = fit(words)
            rows[name, text] = (len(words), len(ranked), head, body, c)
            if text == "manuscript":
                ranks[name] = ranked
    return rows, ranks, {k: len(v) for k, v in texts.items()}


def write_run(out, rows, ranks, lengths):
    out.mkdir(parents=True, exist_ok=True)
    for name, ranked in ranks.items():
        save(out / f"ranks_{name}.csv", ["rank", "type", "count"],
             [[i, w, n] for i, (w, n) in enumerate(ranked, 1)])
    save(out / "recount.csv", ["cell", "text", "tokens", "types", "head_slope", "body_slope", "C"],
         [[*k, *v] for k, v in rows.items()])
    save(out / "lengths.csv", ["text", "tokens"], lengths.items())


def table(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    header = lines[0].split(",")
    return [(n, dict(zip(header, line.split(",")))) for n, line in enumerate(lines[1:], 2)]


def published(repo):
    """[(cell, text, quantity, expected, file:line)] from T974's stored results."""
    want, t974 = [], repo / "results/t974"
    for n, r in table(t974 / "scores.csv"):
        where = f"results/t974/scores.csv:{n}"
        for q in ("tokens", "types", "C", "natural_min"):
            text = "French" if q == "natural_min" else "manuscript"
            want.append((r["cell"], text, "C" if q == "natural_min" else q, r[q], where))
    for reading, lang in CELLS:
        name = f"{reading}-{lang}"
        rows = table(t974 / f"natural_{name}.csv")
        n, low = min(rows, key=lambda x: float(x[1]["C"]))
        want.append((name, "natural", "minimum_text", low["text"], f"results/t974/natural_{name}.csv:{n}"))
        for n, r in rows:
            text = r["text"].split(":")[-1]
            if text in (*BIBLES, "H1"):
                for q in ("tokens", "types", "C"):
                    want.append((name, text, q, r[q], f"results/t974/natural_{name}.csv:{n}"))
    return want


def compare(rows, want, phase):
    out = []
    for cell, text, q, expected, where in want:
        if q == "minimum_text":
            got = min((t for c, t in rows if c == cell and t != "manuscript"), key=lambda t: rows[cell, t][4])
            ok = expected == f"bible:{got}"
            got = f"bible:{got}"
        elif q == "C":
            got = f"{rows[cell, text][4]:.6f}"
            ok = abs(rows[cell, text][4] - float(expected)) < .0005
        else:
            got = rows[cell, text][("tokens", "types").index(q)]
            ok = got == int(expected)
        out.append([phase, cell, text, q, expected, got, "pass" if ok else "FAIL", where])
    return out


def main(dl, meddl, out):
    repo = Path(__file__).resolve().parents[1]
    out.mkdir(parents=True, exist_ok=True)
    inputs = [dl / "ivtff/ZL3b-n.txt", dl / "ivtff/IT2a-n.txt",
              *(dl / f"bible/{b}.xml" for b in BIBLES), meddl / HERNE]
    save(out / "inputs.csv", ["file", "sha256"],
         [[p.parent.name + "/" + p.name, sha256(p.read_bytes()).hexdigest()] for p in inputs])

    first = recount(dl, meddl, frozenset())
    final = recount(dl, meddl, ALL)
    write_run(out / "phase1", *first)
    write_run(out, *final)

    ablation = []
    for step, what in STEPS.items():
        rows = recount(dl, meddl, ALL - {step})[0]
        for key, v in rows.items():
            base = final[0][key]
            if v != base:
                ablation.append([step, *key, base[0], v[0], base[1], v[1], f"{base[4]:.6f}", f"{v[4]:.6f}"])
    save(out / "ablation.csv", ["step_reverted", "cell", "text", "tokens", "tokens_reverted", "types",
                               "types_reverted", "C", "C_reverted"], ablation)

    want = published(repo)
    checks = compare(first[0], want, 1) + compare(final[0], want, 2)
    save(out / "checks.csv", ["phase", "cell", "text", "quantity", "expected", "got", "result", "where"], checks)
    for phase in (1, 2):
        mine = [r for r in checks if r[0] == phase]
        print(f"phase {phase}: {sum(r[6] == 'pass' for r in mine)} of {len(mine)} checks pass")
    for k, v in final[0].items():
        print(f"{k[0]:8} {k[1]:10} {v[0]:6} {v[1]:5} {v[4]:+.6f}")
    print("ablation rows:", dict(Counter(r[0] for r in ablation)))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))
