#!/usr/bin/env python3
"""T1474: the recount under the conventions of T412b's code (results/t1474/unstated.csv).

Usage: t1474_code.py PART OUTDIR, PART one of controls redraw voynich other agree explore common.
"""
import collections
import csv
import html
import math
import random
import re
import sys
import time
import unicodedata
from operator import add
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1474_count import DL, NAIBBE, NLOGN, TIMM, Group, mean_sd  # noqa: E402

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LANGS = ("Latin", "Italian", "German")
FULL_DRAWS, BLOCKS, BLOCK_DRAWS, SUB_SHUFFLES, SEED = 1000, 5, 200, 5, 4122


def ivtff(name):
    """Paragraph lines of A and B pages as (page, language, words)."""
    lang, lines = {}, []
    for raw in (DL / "ivtff" / name).read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
        words = [w for w in text.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words and m[1] in lang:
            lines.append((m[1], lang[m[1]], words))
    return lines


def bible(name):
    raw = (DL / "bible" / f"{name}.xml").read_text(encoding="utf-8")
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        for word in re.findall(r"[^\W\d_]+", html.unescape(seg).lower()):
            word = "".join(c for c in unicodedata.normalize("NFD", word)
                           if unicodedata.category(c).startswith("L"))
            if word:
                yield word


def pour(name, layout):
    words = bible(name)
    return [(page, lang, [next(words) for _ in old]) for page, lang, old in layout]


def natural_letters(lines):
    doubled = collections.Counter(m[1] for l in lines for w in l[2] for m in re.finditer(r"(.)\1+", w))
    return [g for g, k in doubled.most_common() if k >= 400]


def runs(lines, letter):
    """(page, frame, length, line index, word index) for words with exactly one run of the letter."""
    out = []
    pattern = re.compile(re.escape(letter) + "+")
    for li, (page, _, words) in enumerate(lines):
        for wi, word in enumerate(words):
            found = list(pattern.finditer(word))
            if len(found) == 1:
                a, b = found[0].span()
                out.append((page, word[:a] + "#" + word[b:], min(b - a, 4), li, wi))
    return out


def words_source(path, keep_comment_lines):
    text = path.read_text(encoding="utf-8")
    if not keep_comment_lines:
        text = "\n".join(l for l in text.splitlines() if not l.startswith("#"))
    return ["".join(GLYPH.findall(w)) for w in text.split() if w.isalpha()]


def pseudo(words):
    return [(f"p{i // 300}", "B", [w]) for i, w in enumerate(words)]


def measure(out, label, rows):
    """R with 1000 shuffles, and the delete-half interval in blocks of T412b's size."""
    rng = random.Random(f"1474c:{label}")
    group = Group(rows)
    r, sd = group.share(rng, FULL_DRAWS)
    by_page = collections.defaultdict(list)
    for x in rows:
        by_page[x[0]].append(x)
    pages = list(by_page)
    halves = []
    for _ in range(BLOCKS):
        draws = []
        for _ in range(BLOCK_DRAWS):
            sub = Group([x for p in rng.sample(pages, len(pages) // 2) for x in by_page[p]])
            draws.append(sub.share(rng, SUB_SHUFFLES)[0])
        mean = sum(draws) / len(draws)
        halves.append(math.sqrt(sum((x - mean) ** 2 for x in draws) / len(draws)))
    se, se_sd = mean_sd(halves)
    out(label, "R", f"{r:.6f}", f"{sd / math.sqrt(FULL_DRAWS):.6f}", f"{sd:.6f}")
    for name, end in (("low", r - 1.96 * se), ("high", r + 1.96 * se)):
        out(label, name, f"{end:.6f}", f"{1.96 * se_sd / math.sqrt(BLOCKS):.6f}", f"{1.96 * se_sd:.6f}")


def cell(out, label, rows):
    group = Group(rows)
    shares = collections.Counter(group.lens)
    out(label, "runs", group.n)
    out(label, "shares", " / ".join(f"{shares[k] / group.n:.2f}" for k in (1, 2, 3, 4)))
    out(label, "H", f"{group.h:.6f}")
    measure(out, label, rows)


def controls(out, zl):
    for name in LANGS:
        lines = pour(name, zl)
        letters = natural_letters(lines)
        out(name, "letters", " ".join(letters))
        for letter in letters:
            cell(out, f"{name} {letter}", runs(lines, letter))


def redrawn(lines, letter, dist, rate, rng):
    def length(m):
        return letter * rng.choice(dist) if rng.random() < rate else m[0]

    return [(page, lang, [re.sub(f"{letter}+", length, w) for w in words]) for page, lang, words in lines]


def redraw(out, zl):
    latin = pour("Latin", zl)
    letter = natural_letters(latin)[0]
    dist = [r[2] for r in runs(latin, letter)]
    out("redrawn", "letter", letter)
    for label, rate in (("redrawn all", 1.0), ("redrawn half", 0.5)):
        rng = random.Random(f"1474c:{label}")
        values = [Group(runs(redrawn(latin, letter, dist, rate, rng), letter)).share(rng, 100)[0]
                  for _ in range(100)]
        mean, sd = mean_sd(values)
        out(label, "R", f"{mean:.6f}", f"{sd / 10:.6f}", f"{sd:.6f}")
        out(label, "draws", " ".join(f"{v:.6f}" for v in values))
        own = Group(runs(redrawn(latin, letter, dist, rate, random.Random(SEED)), letter))
        r, null_sd = own.share(rng, FULL_DRAWS)
        out(label, "R at T412b's redraw seed", f"{r:.6f}", f"{null_sd / math.sqrt(FULL_DRAWS):.6f}",
            f"{null_sd:.6f}")


def voynich_cells(zl, it):
    for tr, lines in (("ZL", zl), ("IT", it)):
        for lang in "AB":
            part = [l for l in lines if l[1] == lang]
            for letter in "ei":
                yield f"{tr} {lang} {letter}", part, runs(part, letter)


def voynich(out, zl, it):
    for label, _, rows in voynich_cells(zl, it):
        cell(out, label, rows)


def other(out, zl):
    for name, words in (("Timm", words_source(TIMM, False)), ("Naibbe", words_source(NAIBBE, True))):
        for letter in "ei":
            cell(out, f"{name} {letter}", runs(pseudo(words), letter))


def agree(out, zl, it):
    by = [collections.defaultdict(list), collections.defaultdict(list)]
    for side, lines in zip(by, (zl, it)):
        for line in lines:
            side[line[0]].append(line)
    for letter in "ei":
        total = zl_longer = it_longer = 0
        for page, mine in by[0].items():
            theirs = by[1].get(page, [])
            if len(mine) != len(theirs):
                continue
            for a, b in zip(mine, theirs):
                if len(a[2]) != len(b[2]):
                    continue
                for wa, wb in zip(a[2], b[2]):
                    x, y = (runs([("", "", [w])], letter) for w in (wa, wb))
                    if x and y and x[0][1] == y[0][1]:
                        total += 1
                        zl_longer += x[0][2] > y[0][2]
                        it_longer += y[0][2] > x[0][2]
        out(f"agree {letter}", "pairs", total)
        out(f"agree {letter}", "rate", f"{(zl_longer + it_longer) / total:.6f}")
        out(f"agree {letter}", "zl_longer", zl_longer)
        out(f"agree {letter}", "it_longer", it_longer)


def explore(out, zl, it):
    for cell_name, part, rows in voynich_cells(zl, it):
        label = f"explore {cell_name}"
        glyphs = [[GLYPH.findall(w) for w in l[2]] for l in part]
        xs = {"last word": [], "next first": [], "prev last": [], "page": []}
        for page, _, _, li, wi in rows:
            words = glyphs[li]
            last = wi == len(words) - 1
            xs["last word"].append(last)
            xs["next first"].append("|" if last else words[wi + 1][0])
            xs["prev last"].append("|" if wi == 0 else words[wi - 1][-1])
            xs["page"].append(page)
        frames = {}
        fid = [frames.setdefault(r[1], len(frames)) for r in rows]
        order = sorted(range(len(rows)), key=fid.__getitem__)
        sf = [fid[i] for i in order]
        sl = [rows[i][2] for i in order]
        ft = sum(NLOGN[c] for c in collections.Counter(sf).values())
        fl = sum(NLOGN[c] for c in collections.Counter(f * 8 + l for f, l in zip(sf, sl)).values())
        for name, x in xs.items():
            rng = random.Random(f"1474c:{label}:{name}")
            cats = {}
            base = [(fid[i] * 1000 + cats.setdefault(x[i], len(cats))) * 8 for i in order]
            fx = sum(NLOGN[c] for c in collections.Counter(base).values())

            def info(values):
                joint = collections.Counter(map(add, base, values))
                return ((ft - fl) - (fx - sum(map(NLOGN.__getitem__, joint.values())))) / len(rows)

            null = []
            for _ in range(FULL_DRAWS):
                keys = list(map(add, sf, [rng.random() for _ in sf]))
                perm = sorted(range(len(rows)), key=keys.__getitem__)
                null.append(info(map(sl.__getitem__, perm)))
            mean = sum(null) / len(null)
            sd = math.sqrt(sum((v - mean) ** 2 for v in null) / len(null))
            excess = info(sl) - mean
            z = excess / (sd or 1e-9)
            out(label, name + " bits", f"{excess:.6f}", f"{sd / math.sqrt(FULL_DRAWS):.6f}", f"{sd:.6f}")
            out(label, name + " z", f"{z:.4f}", f"{math.sqrt((1 + z * z / 2) / FULL_DRAWS):.4f}")


def common(out, zl, it):
    cells = []
    for name in LANGS:
        lines = pour(name, zl)
        cells += [(f"common {name} {g}", runs(lines, g)) for g in natural_letters(lines)]
    cells += [(f"common {label}", rows) for label, _, rows in voynich_cells(zl, it)]
    for label, rows in cells:
        size = collections.Counter(r[1] for r in rows)
        kept = [r for r in rows if size[r[1]] >= 10]
        r, sd = Group(rows).share(random.Random(f"1474c:all:{label}"), FULL_DRAWS)
        out(label, "runs", len(kept))
        out(label, "kept", f"{len(kept) / len(rows):.6f}")
        out(label, "R all", f"{r:.6f}", f"{sd / math.sqrt(FULL_DRAWS):.6f}", f"{sd:.6f}")
        measure(out, label, kept)


def main():
    part, outdir = sys.argv[1], Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    zl, it = ivtff("ZL3b-n.txt"), ivtff("IT2a-n.txt")
    start = time.time()
    with open(outdir / f"{part}.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["cell", "name", "value", "se", "sd"])

        def out(label, name, *values):
            writer.writerow([label, name, *values])
            handle.flush()
            print(f"{time.time() - start:7.1f}s {label} {name} {values[0]}", file=sys.stderr, flush=True)

        args = {"controls": (zl,), "redraw": (zl,), "other": (zl,)}.get(part, (zl, it))
        globals()[part](out, *args)


if __name__ == "__main__":
    main()
