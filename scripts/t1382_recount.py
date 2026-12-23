#!/usr/bin/env python3
"""Independent recount of T196: topic carry across page turns.

usage: t1382_recount.py DL OUT [--set key=value ...]
"""
import csv
import html
import math
import os
import random
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter

DEFAULTS = {
    "braces": "keep",        # keep or delete the letters inside {..}
    "latin_pages": "299",
    "latin_words": "letters",  # letters, or marks to also keep combining marks
    "pageid": "all",         # all pages, or rv to skip fRos
    "loci": "all",           # all P loci, or marked for the markers @ + * = ~ & only
    "paras": "tags",         # tags (<%> to <$>) or starts (<%>, @ or a new page)
    "tilde": "split",        # <~> splits or joins words
    "apostrophe": "delete",  # delete the apostrophe or drop the word
    "select": "edge",        # page's own first and last paragraph, or first and last long one
    "adjacency": "held",     # pages with paragraphs, or all page headers
    "null": "edge",          # last against first paragraphs, or any two paragraphs
}
# The reviewed code's convention for each step the task row leaves open.
REVIEWED = {
    "latin_words": "marks", "pageid": "rv", "loci": "marked", "paras": "starts", "tilde": "join",
    "apostrophe": "drop", "select": "long", "adjacency": "headers", "null": "pool",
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
    text = text.replace("<->", ".")
    if opt["tilde"] == "split":
        text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if opt["braces"] == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    if opt["apostrophe"] == "delete":
        text = text.replace("'", "")
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]


def read_zl(path, opt):
    """Pages in file order as dicts with page, lang and paragraphs."""
    pages, page, para = [], None, None
    with open(path, encoding="utf-8", errors="replace") as handle:
        for number, line in enumerate(handle, 1):
            line = line.rstrip("\r\n")
            head = HEADER.match(line)
            if head and opt["pageid"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", head.group(1)):
                page = None
                continue
            if head:
                lang = re.search(r"\$L=(\w)", head.group(2) or "")
                page = {"page": head.group(1), "lang": lang.group(1) if lang else None, "paras": []}
                pages.append(page)
                para = None
                continue
            locus = LOCUS.match(line)
            if page is None or not locus or locus.group(4) != "P":
                continue
            if opt["loci"] == "marked" and locus.group(3) not in "@+*=~&":
                continue
            text = locus.group(6)
            if opt["paras"] == "starts":
                words = words_of(text, opt)
                if not words:
                    continue
                if "<%>" in text or locus.group(3) == "@" or not page["paras"]:
                    page["paras"].append({"first": number, "last": number, "words": []})
                page["paras"][-1]["words"] += words
                page["paras"][-1]["last"] = number
                continue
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


def read_latin(path, opt):
    if opt["latin_words"] == "marks":
        with open(path, encoding="utf-8") as handle:
            raw = handle.read()
        words = []
        for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
            text = unicodedata.normalize("NFC", html.unescape(seg).lower())
            words += "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in text).split()
        return words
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


def long_enough(para):
    return len(para["words"]) >= MIN_WORDS


def edge(page, end, opt):
    """The paragraph at end 0 (first) or -1 (last) of a page, or None if it does not count."""
    paras = page["paras"]
    if opt["select"] == "long":
        paras = [p for p in paras if long_enough(p)]
    return paras[end] if paras and long_enough(paras[end]) else None


def turns_of(pages, lang, opt, lag=1):
    """(page, last paragraph, next page, first paragraph) for each page turn."""
    held = [p for p in pages if p["paras"] or opt["adjacency"] == "headers"]
    out = []
    for a, b in zip(held, held[lag:]):
        if a["lang"] != lang or b["lang"] != lang:
            continue
        last, first = edge(a, -1, opt), edge(b, 0, opt)
        if last and first:
            out.append((a, last, b, first))
    return out


def pools(pages, lang, opt):
    """The two lists a random pair draws from, as (page number, words)."""
    held = [(n, p) for n, p in enumerate(pages) if p["paras"] and p["lang"] == lang]
    if opt["null"] == "pool":
        every = [(n, q["words"]) for n, p in held for q in p["paras"] if long_enough(q)]
        return every, every
    lasts = [(n, q["words"]) for n, q in ((n, edge(p, -1, opt)) for n, p in held) if q]
    firsts = [(n, q["words"]) for n, q in ((n, edge(p, 0, opt)) for n, p in held) if q]
    return lasts, firsts


def null_means(pages, lang, opt, seed, pairs, draws=DRAWS):
    lasts, firsts = pools(pages, lang, opt)
    rng, cache, means = random.Random(seed), {}, []
    for _ in range(draws):
        values = []
        while len(values) < pairs:
            if opt["null"] == "pool":
                i, j = rng.sample(range(len(lasts)), 2)
            else:
                i, j = rng.randrange(len(lasts)), rng.randrange(len(firsts))
            if lasts[i][0] == firsts[j][0]:
                continue
            if (i, j) not in cache:
                cache[i, j] = js(lasts[i][1], firsts[j][1])
            values.append(cache[i, j])
        means.append(mean(values))
    return means


def summarize(observed, means):
    centre = mean(means)
    sd = math.sqrt(math.fsum((m - centre) ** 2 for m in means) / (len(means) - 1))
    hits = sum(m <= observed for m in means)
    return {"null_mean": centre, "null_sd": sd, "null_min": min(means),
            "hits": hits, "p": (1 + hits) / (1 + len(means))}


def texts(dl, opt):
    pages = read_zl(os.path.join(dl, "ivtff", "ZL3b-n.txt"), opt)
    words = read_latin(os.path.join(dl, "bible", "Latin.xml"), opt)
    latin = latin_pages(words, int(opt["latin_pages"]))
    return (("Latin", latin, "Latin"), ("A", pages, "A"), ("B", pages, "B"))


def measure(dl, opt, seed="1382:"):
    results, pair_rows = [], []
    for label, source, lang in texts(dl, opt):
        turns = turns_of(source, lang, opt)
        values = [js(last["words"], first["words"]) for _, last, _, first in turns]
        for (a, last, b, first), value in zip(turns, values):
            pair_rows.append([label, a["page"], last["first"], last["last"], len(last["words"]),
                              b["page"], first["first"], first["last"], len(first["words"]),
                              "%.12f" % value])
        observed = mean(values)
        row = {"text": label, "turns": len(turns), "js": observed}
        row.update(summarize(observed, null_means(source, lang, opt, seed + label, PAIRS)))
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
