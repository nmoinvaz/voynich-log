"""T1572: blind recount of the T097 stream rho. Usage: t1572_blind.py DL"""
import collections
import csv
import random
import re
import sys
import xml.etree.ElementTree as ET

csv.field_size_limit(10**9)
DL = sys.argv[1] if __name__ == "__main__" else None
PITCH = set("9abcdefghjklmnopqrs")
MARKS = ("77", "3", "4", "5", "6", "7")


def chant_units(vol, level):
    """units of one chant as (broken_before, glyphs)"""
    seps = {"word": r"-{3,}", "syllable": r"-{2,}", "neume": r"-+"}
    out, broken = [], False
    for part in re.split(seps[level], vol.lower()):
        glyphs = ""
        for tok in re.findall(r"77|.", part):
            if tok in PITCH:
                glyphs += tok
            elif tok in MARKS:
                if glyphs:
                    out.append((broken, glyphs))
                    glyphs, broken = "", False
                broken = True
        if glyphs:
            out.append((broken, glyphs))
            broken = False
    return out


def chant_sample():
    eligible = []
    with open(DL + "/cantus/csv/chant.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            v = row["volpiano"]
            if v:
                n = len(chant_units(v, "word"))
                if n >= 8:
                    eligible.append((v, n))
    random.Random(1).shuffle(eligible)
    sample, total = [], 0
    for v, n in eligible:
        sample.append(v)
        total += n
        if total >= 30000:
            break
    return sample


def voynich():
    lang, out = None, {"A": [], "B": []}
    for raw in open(DL + "/ivtff/ZL3b-n.txt", encoding="utf-8", errors="replace"):
        head = re.match(r"<f[^.>]+>\s+<!(.*)>", raw)
        if head:
            m = re.search(r"\$L=(\w)", head.group(1))
            lang = m.group(1) if m else None
            continue
        m = re.match(r"<f[^>]*?,.(P.)[^>]*>\s+(.*)", raw)
        if not m or lang not in out:
            continue
        t = re.sub(r"<[^>]*>", "", m.group(2))
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = t.replace("{", "").replace("}", "")
        words = [w for w in re.split(r"[.,\s]+", t) if w and "?" not in w]
        out[lang].append([(False, w) for w in words])
    return out


def timm():
    path = DL + "/timm_gen/repo/executable/generate/generated_text.txt"
    return [[(False, w) for w in re.split(r"[.\s]+", line) if w]
            for line in open(path, encoding="utf-8") if line.strip()]


def language(name):
    words = []
    for seg in ET.parse(f"{DL}/bible/{name}.xml").getroot().iter("seg"):
        words += re.findall(r"[^\W\d_]+", (seg.text or "").lower())
        if len(words) >= 30000:
            break
    words = words[:30000]
    return [[(False, w) for w in words[i:i + 8]] for i in range(0, len(words), 8)]


def ranks(xs):
    order = sorted(range(len(xs)), key=xs.__getitem__)
    out, i = [0.0] * len(xs), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            out[k] = (i + j) / 2
        i = j + 1
    return out


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return num / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5


def rho(pages):
    across, within = collections.Counter(), collections.Counter()
    units = 0
    for page in pages:
        units += len(page)
        for i, (broken, u) in enumerate(page):
            within.update(zip(u, u[1:]))
            if i and not broken:
                across[page[i - 1][1][-1], u[0]] += 1
    tables = []
    for c in (across, within):
        rows, cols, n = collections.Counter(), collections.Counter(), sum(c.values())
        for (a, b), k in c.items():
            rows[a] += k
            cols[b] += k
        tables.append({(a, b): (c[a, b], rows[a] * cols[b] / n) for a in rows for b in cols})
    ta, tw = tables
    cells = sorted(k for k in ta if k in tw and ta[k][1] >= 20 and tw[k][1] >= 20)
    xs = [ta[k][0] / ta[k][1] for k in cells]
    ys = [tw[k][0] / tw[k][1] for k in cells]
    return units, len(cells), pearson(ranks(xs), ranks(ys))


def main():
    sample = chant_sample()
    print(f"chants\t{len(sample)}")
    v = voynich()
    texts = [("Voynich A", v["A"]), ("Voynich B", v["B"]), ("Timm generator", timm())]
    texts += [(n, language(n)) for n in ("Latin", "Italian", "German", "Finnish", "Vietnamese")]
    texts += [(f"Chant, {lv}", [chant_units(s, lv) for s in sample])
              for lv in ("word", "syllable", "neume")]
    print("text\tunits\tcells\trho")
    for name, pages in texts:
        u, c, r = rho(pages)
        print(f"{name}\t{u}\t{c}\t{r:+.4f}")


if __name__ == "__main__":
    main()
