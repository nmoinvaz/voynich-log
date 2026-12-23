"""Recount of T066: across-space against within-word glyph pair preferences in ZL3b."""
import re
import sys
from collections import Counter
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
GLYPH = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.")
EVA = re.compile(r"@\d+;|.")


def read_lines(braces, paragraph_only):
    lang = None
    out = {"A": [], "B": []}
    for raw in DATA.read_text(encoding="latin-1").splitlines():
        if raw.startswith("#"):
            continue
        head = re.match(r"<f\w+>\s", raw)
        if head:
            found = re.search(r"\$L=(\w)", raw)
            lang = found.group(1) if found else None
            continue
        locus = re.match(r"<f\w+\.\d+,(.)(\w)\w?>\s+(.*)", raw)
        if not locus or lang not in out:
            continue
        if paragraph_only and locus[2] != "P":
            continue
        text = re.sub(r"<![^>]*>|<%>|<\$>", "", locus[3])
        text = text.replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        if braces == "keep":
            text = text.replace("{", "").replace("}", "")
        else:
            text = re.sub(r"\{[^}]*\}", "", text)
        text = text.replace("'", "")
        words = [w for w in re.split(r"[.,\s]+", text) if w]
        out[lang].append([None if "?" in w or "*" in w else w for w in words])
    return out


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            result[k] = (i + j) / 2 + 1
        i = j + 1
    return result


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return num / den


def measure(lines, unit):
    across, within = Counter(), Counter()
    for line in lines:
        words = [unit.findall(w) if w else None for w in line]
        for w in words:
            if w:
                within.update(zip(w, w[1:]))
        for a, b in zip(words, words[1:]):
            if a and b:
                across[a[-1], b[0]] += 1
    margins = []
    for table in (across, within):
        first, second = Counter(), Counter()
        for (x, y), n in table.items():
            first[x] += n
            second[y] += n
        margins.append((first, second, sum(table.values())))
    (al, af, an), (wl, wf, wn) = margins
    xs, ys, cells, dropped = [], [], 0, 0
    for x in sorted(al):
        for y in sorted(af):
            expected = al[x] * af[y] / an
            if expected < 20:
                continue
            cells += 1
            within_expected = wl[x] * wf[y] / wn
            if not within_expected:
                dropped += 1
                continue
            xs.append(across[x, y] / expected)
            ys.append(within[x, y] / within_expected)
    return cells, pearson(ranks(xs), ranks(ys)), dropped, an, wn


def main(out):
    rows = ["braces\tloci\tunit\tlanguage\tcells\trho\twithout_within\tacross_pairs\twithin_pairs"]
    for braces in ("keep", "delete"):
        for paragraph_only in (False, True):
            lines = read_lines(braces, paragraph_only)
            for unit_name, unit in (("glyph", GLYPH), ("eva", EVA)):
                for lang in "AB":
                    cells, rho, dropped, an, wn = measure(lines[lang], unit)
                    loci = "paragraph" if paragraph_only else "all"
                    rows.append(f"{braces}\t{loci}\t{unit_name}\t{lang}\t{cells}\t{rho:+.6f}"
                                f"\t{dropped}\t{an}\t{wn}")
    Path(out).write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
