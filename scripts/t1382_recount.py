#!/usr/bin/env python3
"""Independent recount of T196: topic carry across page turns.

usage: t1382_recount.py DL OUT [--set key=value ...]
"""
import csv
import math
import os
import random
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

DEFAULTS = {
    "braces": "keep",        # keep or delete the letters inside {..}
    "latin_pages": "299",
}
MIN_WORDS = 20
DRAWS, PAIRS = 200, 300

HEADER = re.compile(r"^<(f[^.>]+)>\s*(<!.*>)?\s*$")
LOCUS = re.compile(r"^<(f[^.>]+)\.(\d+),(.)(\w)(\w)(?:;\w+)?>\s*(.*)$")


def below_normal():
    if os.name == "nt":
        import ctypes
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)


def words_of(text, opt):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if opt["braces"] == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    text = text.replace("'", "")
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]


def read_zl(path, opt):
    """Pages in file order as dicts with page, lang and paragraphs."""
    pages, page, para = [], None, None
    with open(path, encoding="utf-8", errors="replace") as handle:
        for number, line in enumerate(handle, 1):
            line = line.rstrip("\r\n")
            head = HEADER.match(line)
            if head:
                lang = re.search(r"\$L=(\w)", head.group(2) or "")
                page = {"page": head.group(1), "lang": lang.group(1) if lang else None, "paras": []}
                pages.append(page)
                para = None
                continue
            locus = LOCUS.match(line)
            if not locus or locus.group(4) != "P":
                continue
            text = locus.group(6)
            if "<%>" in text:
                para = {"first": number, "last": number, "words": []}
                page["paras"].append(para)
            if para is None:
                continue
            para["words"] += words_of(text, opt)
            para["last"] = number
            if "<$>" in text:
                para = None
    return pages


def read_latin(path):
    words = []
    for seg in ET.parse(path).getroot().iter("seg"):
        words += re.findall(r"[^\W\d_]+", "".join(seg.itertext()).lower())
    return words


def latin_pages(words, count):
    pages = []
    for n in range(count):
        chunk = words[n * 200:(n + 1) * 200]
        assert len(chunk) == 200
        paras = [{"first": n * 200 + k * 40 + 1, "last": n * 200 + k * 40 + 40,
                  "words": chunk[k * 40:(k + 1) * 40]} for k in range(5)]
        pages.append({"page": "p%d" % (n + 1), "lang": "Latin", "paras": paras})
    return pages


def js(a, b):
    ca, cb = Counter(a), Counter(b)
    na, nb = len(a), len(b)
    terms = []
    for word in sorted(set(ca) | set(cb)):
        p, q = ca[word] / na, cb[word] / nb
        m = (p + q) / 2
        if p:
            terms.append(p * math.log2(p / m) / 2)
        if q:
            terms.append(q * math.log2(q / m) / 2)
    return math.fsum(terms)


def mean(values):
    return math.fsum(values) / len(values)


def turns_of(pages, lang):
    held = [p for p in pages if p["paras"]]
    return [(a, b) for a, b in zip(held, held[1:])
            if a["lang"] == lang and b["lang"] == lang
            and len(a["paras"][-1]["words"]) >= MIN_WORDS
            and len(b["paras"][0]["words"]) >= MIN_WORDS]


def pools(pages, lang):
    held = [p for p in pages if p["paras"] and p["lang"] == lang]
    lasts = [p for p in held if len(p["paras"][-1]["words"]) >= MIN_WORDS]
    firsts = [p for p in held if len(p["paras"][0]["words"]) >= MIN_WORDS]
    return lasts, firsts


def null_means(pages, lang, seed, pairs, draws=DRAWS):
    lasts, firsts = pools(pages, lang)
    rng, cache, means = random.Random(seed), {}, []
    for _ in range(draws):
        values = []
        while len(values) < pairs:
            i, j = rng.randrange(len(lasts)), rng.randrange(len(firsts))
            if lasts[i] is firsts[j]:
                continue
            if (i, j) not in cache:
                cache[i, j] = js(lasts[i]["paras"][-1]["words"], firsts[j]["paras"][0]["words"])
            values.append(cache[i, j])
        means.append(mean(values))
    return means


def summarize(observed, means):
    centre = mean(means)
    sd = math.sqrt(math.fsum((m - centre) ** 2 for m in means) / (len(means) - 1))
    hits = sum(m <= observed for m in means)
    return {"null_mean": centre, "null_sd": sd, "null_min": min(means),
            "hits": hits, "p": (1 + hits) / (1 + len(means))}


def measure(dl, opt):
    pages = read_zl(os.path.join(dl, "ivtff", "ZL3b-n.txt"), opt)
    latin = latin_pages(read_latin(os.path.join(dl, "bible", "Latin.xml")), int(opt["latin_pages"]))
    results, pair_rows = [], []
    for label, source, lang in (("Latin", latin, "Latin"), ("A", pages, "A"), ("B", pages, "B")):
        turns = turns_of(source, lang)
        values = [js(a["paras"][-1]["words"], b["paras"][0]["words"]) for a, b in turns]
        for (a, b), value in zip(turns, values):
            last, first = a["paras"][-1], b["paras"][0]
            pair_rows.append([label, a["page"], last["first"], last["last"], len(last["words"]),
                              b["page"], first["first"], first["last"], len(first["words"]),
                              "%.12f" % value])
        observed = mean(values)
        row = {"text": label, "turns": len(turns), "js": observed}
        row.update(summarize(observed, null_means(source, lang, "1382:" + label, PAIRS)))
        results.append(row)
    return results, pair_rows


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def main():
    dl, out = sys.argv[1], sys.argv[2]
    opt = dict(DEFAULTS)
    opt.update(a.split("=", 1) for a in sys.argv[3:] if a != "--set")
    below_normal()
    os.makedirs(out, exist_ok=True)
    results, pair_rows = measure(dl, opt)
    header = ["text", "turns", "js", "null_mean", "null_sd", "null_min", "hits", "p"]
    rows = [[r["text"], r["turns"]] + ["%.12f" % r[k] for k in header[2:6]]
            + [r["hits"], "%.6f" % r["p"]] for r in results]
    write_csv(os.path.join(out, "summary.csv"), header, rows)
    write_csv(os.path.join(out, "pairs.csv"),
              ["text", "page", "line_from", "line_to", "words", "next_page", "next_line_from",
               "next_line_to", "next_words", "js"], pair_rows)
    for row in [header] + rows:
        print(",".join(map(str, row)))


if __name__ == "__main__":
    main()
