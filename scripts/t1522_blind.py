"""T1522 blind pass: recount T056 from its report only. Usage: t1522_blind.py DL OUT"""
import collections, ctypes, csv, math, os, random, re, statistics, sys, unicodedata
import xml.etree.ElementTree as ET

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LANGS = ["Latin", "Vietnamese", "Italian"]


def low_priority():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def voynich(path, braces, unit="paragraph"):
    """Currier language -> paragraphs -> lines -> words, each word a list of glyphs."""
    out = {"A": [], "B": []}
    lang = para = page = None
    for raw in open(path, encoding="utf-8", errors="replace"):
        head = re.match(r"<(f\w+)>\s", raw)
        if head:
            page = head.group(1)
            m = re.search(r"\$L=(\w)", raw)
            lang, para = (m.group(1) if m else None), None
            continue
        m = re.match(r"<f\w+\.\d+,.(\w)[^>]*>\s*(.*)", raw)
        if not m or m.group(1) != "P" or lang not in out or (unit == "page" and not re.fullmatch(r"f\d+[rv]\d?", page)):
            continue
        text = re.sub(r"<![^>]*>", "", m.group(2))
        start, end = "<%>" in text, "<$>" in text
        text = re.sub(r"<[-~]>", " ", text)
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
        text = re.sub(r"\{[^}]*\}", "", text) if braces == "delete" else text.replace("{", "").replace("}", "")
        words = [TOK.findall(w) for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]
        if unit == "page":
            start, end = False, False
        if start or para is None:
            para = []
            out[lang].append(para)
        if words:
            para.append(words)
        if end:
            para = None
    return out


def bible(path, n=30000, width=8, page=30):
    words = []
    for seg in ET.parse(path).getroot().iter("seg"):
        words += re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", seg.text or "").lower())
        if len(words) >= n:
            break
    lines = [[list(w) for w in words[i:i + width]] for i in range(0, n, width)]
    return [lines[i:i + page] for i in range(0, len(lines), page)]


def pairs(paragraphs):
    within, across = [], []
    for para in paragraphs:
        for line in para:
            within += [(a[-1], b[0]) for a, b in zip(line, line[1:])]
        across += [(a[-1][-1], b[0][0]) for a, b in zip(para, para[1:])]
    return within, across


def mi(xs, ys):
    n = len(xs)
    cx, cy = collections.Counter(xs), collections.Counter(ys)
    return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in collections.Counter(zip(xs, ys)).items())


def excess(ps, rng, shuffles):
    xs, ys = [p[0] for p in ps], [p[1] for p in ps]
    null = []
    for _ in range(shuffles):
        s = ys[:]
        rng.shuffle(s)
        null.append(mi(xs, s))
    return mi(xs, ys) - sum(null) / shuffles


def draw(within, across, key, shuffles):
    rng = random.Random(key)
    sample = rng.sample(within, len(across))
    return excess(sample, rng, shuffles), excess(across, rng, shuffles)


def main(dl, out, seeds=200, shuffles=5):
    low_priority()
    texts = []
    for unit in ("paragraph", "page"):
        for braces in ("delete", "keep"):
            v = voynich(os.path.join(dl, "ivtff", "ZL3b-n.txt"), braces, unit)
            texts += [(f"Voynich {k}", f"{braces} {unit}", v[k]) for k in "AB"]
    texts += [(name, "-", bible(os.path.join(dl, "bible", name + ".xml"))) for name in LANGS]
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "blind.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("text braces within_pairs across_pairs within_mean within_sd across_mean across_sd "
                   "kept_of_means kept_sd".split())
        for name, braces, paragraphs in texts:
            within, across = pairs(paragraphs)
            d = [draw(within, across, f"1522:blind:{name}:{s}", shuffles) for s in range(seeds)]
            wi, ac = [x for x, _ in d], [y for _, y in d]
            w.writerow([name, braces, len(within), len(across),
                        f"{statistics.mean(wi):.5f}", f"{statistics.stdev(wi):.5f}",
                        f"{statistics.mean(ac):.5f}", f"{statistics.stdev(ac):.5f}",
                        f"{statistics.mean(ac) / statistics.mean(wi):.4f}",
                        f"{statistics.stdev(y / x for x, y in d):.4f}"])
            f.flush()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
