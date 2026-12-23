"""Independent recount of T075, T076 and T077. Usage: t1437_recount.py DL_DIR OUT.json"""
import json
import math
import random
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path


def voynich(path, braces):
    lang, out = None, {"A": [], "B": []}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head = re.match(r"<f\w+>\s+<!(.*)>", line)
        if head:
            m = re.search(r"\$L=(\w)", head.group(1))
            lang = m.group(1) if m else None
            continue
        m = re.match(r"<f\w+\.\w+,.(\w)\w?>\s+(.*)", line)
        if not m or m.group(1) != "P" or lang not in out:
            continue
        text = re.sub(r"<!.*?>", "", m.group(2))
        text = text.replace("<->", " ")
        text = re.sub(r"<.*?>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{[^}]*\}", "", text) if braces == "delete" else re.sub(r"[{}]", "", text)
        words = [w for w in re.split(r"[.,\s]+", text) if w and not re.search(r"[?@]", w)]
        if words:
            out[lang].append(words)
    return out


def latin(path, n_words=40000, width=8):
    words = []
    for seg in ET.parse(path).getroot().iter():
        if seg.tag.endswith("seg") and seg.get("type") == "verse" and seg.text:
            text = unicodedata.normalize("NFD", seg.text.lower())
            text = "".join(c for c in text if not unicodedata.combining(c))
            words += re.findall(r"[a-z]+", text)
        if len(words) >= n_words:
            break
    words = words[:n_words]
    return [words[i:i + width] for i in range(0, len(words), width)]


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(x, y):
    if len(x) < 3:
        return math.nan
    a, b = ranks(x), ranks(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    den = math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b))
    return num / den if den else math.nan


def first_glyph(word, glyph):
    return word.startswith(glyph) and not (glyph == "s" and word.startswith("sh"))


def split(lines):
    initial = [ln[0] for ln in lines]
    mid = [w for ln in lines for w in ln[1:-1]]
    final = [ln[-1] for ln in lines]
    return initial, mid, final


def top(counter, n):
    return sorted(counter, key=lambda k: (-counter[k], k))[:n]


def t075(lines):
    initial, mid, _ = split(lines)
    rest = lambda words, g: Counter(w[1:] for w in words if first_glyph(w, g))
    s0, md, ms = rest(initial, "s"), rest(mid, "d"), rest(mid, "s")
    keys = top(s0, 30)
    d = spearman([s0[k] for k in keys], [md[k] for k in keys])
    s = spearman([s0[k] for k in keys], [ms[k] for k in keys])
    return {"words": sum(s0.values()), "rho_other": d, "rho_same": s, "diff": d - s}


def t076(lines):
    _, mid, final = split(lines)
    stem = lambda words, g: Counter(w[:-1] for w in words if w.endswith(g))
    fm, mn, mm = stem(final, "m"), stem(mid, "n"), stem(mid, "m")
    keys = top(fm, 20)
    n = spearman([fm[k] for k in keys], [mn[k] for k in keys])
    m = spearman([fm[k] for k in keys], [mm[k] for k in keys])
    return {"words": sum(fm.values()), "rho_other": n, "rho_same": m, "diff": n - m}


def t077(lines, minimum=10):
    initial, mid, _ = split(lines)
    total = Counter(w for ln in lines for w in ln)
    ci, cm = Counter(initial), Counter(mid)
    rests = sorted({w[1:] for w in total if first_glyph(w, "s") and len(w) > 1
                    and total[w] >= minimum and total["d" + w[1:]] >= minimum})

    def surplus(w):
        return math.log((ci[w] + 0.5) / len(initial)) - math.log((cm[w] + 0.5) / len(mid))

    rho = spearman([surplus("s" + k) for k in rests], [surplus("d" + k) for k in rests])
    return {"rests": len(rests), "rho": rho}


def initial_d_to_s(lines, share=1.0, seed=0):
    rng = random.Random(seed)
    return [["s" + ln[0][1:] if ln[0].startswith("d") and (share == 1 or rng.random() < share)
             else ln[0]] + ln[1:] for ln in lines]


def final_n_to_m(lines):
    return [ln[:-1] + [ln[-1][:-1] + "m" if ln[-1].endswith("n") else ln[-1]] for ln in lines]


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, float):
        return None if math.isnan(x) else round(x, 6)
    return x


def main(dl, out):
    dl = Path(dl)
    lat = latin(dl / "bible" / "Latin.xml")
    result = {}
    for mode in ("keep", "delete"):
        voy = voynich(dl / "ivtff" / "ZL3b-n.txt", mode)
        texts = {"A": voy["A"], "B": voy["B"]}
        half = [t077(initial_d_to_s(lat, 0.5, seed)) for seed in range(200)]
        result[mode] = {
            "lines": {"A": len(voy["A"]), "B": len(voy["B"]), "latin": len(lat)},
            "T075": {"positive": t075(initial_d_to_s(lat)), "plain": t075(lat),
                     **{k: t075(v) for k, v in texts.items()}},
            "T076": {"positive": t076(final_n_to_m(lat)), "plain": t076(lat),
                     **{k: t076(v) for k, v in texts.items()}},
            "T077": {"positive_seed0": half[0], "plain": t077(lat),
                     "positive_rests_seen": sorted(Counter(h["rests"] for h in half).items()),
                     **{k: t077(v) for k, v in texts.items()}},
        }
    Path(out).write_text(json.dumps(clean(result), indent=1, sort_keys=True) + "\n")


main(*sys.argv[1:])
