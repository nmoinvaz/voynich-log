"""Inventory initial-word tests under the published description alone."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import csv
import math
import re
import xml.etree.ElementTree as ET


def write(path, fields, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        out = csv.writer(stream, lineterminator="\n")
        out.writerow(fields.split())
        out.writerows(rows)


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def fisher(x, n, y, m):
    """Conditional right tail with integer weights through the final division."""
    total = x+y
    other = n+m-total
    weight = math.comb(total, x)*math.comb(other, n-x)
    tail = weight
    for k in range(x, min(total, n)):
        weight = weight*(total-k)*(n-k)//((k+1)*(other-n+k+1))
        tail += weight
    return tail / math.comb(n+m, n)


def transform(word, mode):
    if mode == "drop":
        return word[1:]
    if mode == "raw":
        return word
    return dict(zip("pf", mode)).get(word[0], word[0])+word[1:]


class Report:
    def __init__(self):
        self.rows = []
        self.values = {}

    def value(self, name, text, hits="", n=""):
        require(name not in self.values, name)
        self.values[name] = str(text)
        self.rows.append((name, text, hits, n))

    def rate(self, name, hits, n):
        self.value(name, f"{100*hits/n:.1f}%", hits, n)

    def pair(self, key, titles, middle, lex, mode, ordinary, accept=None):
        x, y = [sum(transform(w, mode) in lex for w in group) for group in (titles, middle)]
        n, m = len(titles), len(middle)
        p = fisher(x, n, y, m)
        for position, h, size in (("first", x, n), ("middle", y, m)):
            label = key+"."+position
            self.value(label+".count", size)
            self.rate(label+".known", h, size)
            self.rate(label+".ordinary", *ordinary)
        self.value(key+".p", format(p, ".2g"), x, y)
        base = ordinary[0]/ordinary[1]
        if accept:
            return accept(x/n, y/m, base, p)
        return abs(x/n-base) <= .10 and x/n > y/m and p < .01

    def save(self, out, name):
        write(out/(name+".csv"), "name printed hits_or_first_hits n_or_middle_hits", self.rows)


def ordinary(words):
    counts = Counter(words)
    return counts, (sum(c for c in counts.values() if c > 1), len(words))


def latin(data, report):
    raw = (data/"bible/Latin.xml").read_text()
    verses = re.findall(r"<seg\b[^>]*>(.*?)</seg>", raw, re.S)
    words = re.findall("[a-z]+", " ".join(verses).lower())[:60000]
    require(len(words) == 60000, "short Latin sample")
    titles = ["!"+w for w in words[::40]]
    rest = [w for j, w in enumerate(words) if j % 40]
    lex, base = ordinary(rest)
    return report.pair("Latin", titles, rest, lex, "drop", base)


def chapters(data, report):
    doc = ET.parse(data/"dioscorides/dioscorides.xml")
    groups = []
    for chapter in doc.iterfind(".//{*}div[@subtype='chapter']"):
        if chapter.get("n") == "preface":
            continue
        words = re.findall(r"[^\W\d_]+", "".join(chapter.itertext()).casefold())
        if words:
            groups.append(words)
    report.value("Dioscorides.count", len(groups))
    report.rate("Dioscorides.raw", sum(g[0] in g[1:] for g in groups), len(groups))


def read(data):
    attrs = {}
    previous = None
    ended = True
    for row in (data/"ivtff/ZL3b-n.txt").read_text().splitlines():
        header = re.match(r"<(f\d+[rv]\d?)>", row)
        if header:
            attrs[header[1]] = dict(re.findall(r"\$(\w)=(\w+)", row))
        line = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&/!]?)P\w*>\s*(.*)", row)
        if not line:
            continue
        page, mark, text = line.groups()
        meta = attrs.get(page, {})
        if meta.get("L") not in ("A", "B"):
            continue
        plain = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
        plain = re.sub(r"<[^>]*>|[{}]", "", re.sub(r"<[-~]>", ".", plain))
        words = [w for w in re.split("[.,]", plain) if re.fullmatch("[a-z]+", w)]
        if not words:
            continue
        first = previous != page or ended or mark == "@" or "<%>" in text
        ended = "<$>" in text
        previous = page
        yield meta["L"], page, meta.get("I"), first, words


def positions(report, lang, buckets, contains):
    for tag, words in zip(("first", "rest", "later"), buckets):
        report.rate(lang+".pf."+tag, sum(contains(w) for w in words), len(words))


def run(data, out):
    report = Report()
    passed = latin(data, report)
    report.value("Latin.call", "passes" if passed else "fails")
    chapters(data, report)
    report.save(out, "blind")
    require(passed, "Latin failed before manuscript scoring")
    lines = list(read(data))
    for lang in "AB":
        titles, rest, later, middle = [], [], [], []
        for lg, page, section, first, words in lines:
            if lg != lang:
                continue
            if first:
                titles.append(words[0])
                rest.extend(words[1:])
            else:
                later.extend(words)
            middle.extend(words[1:-1])
        report.value(lang+".paragraphs", len(titles))
        lex, base = ordinary(rest+later)
        for initial, mode in (("pf", "drop"), ("pf", "tk"), ("pf", "kt"), ("tk", "drop")):
            groups = [[w for w in group if w[0] in initial] for group in (titles, middle)]
            report.pair(".".join((lang, initial, mode)), *groups, lex, mode, base)
        positions(report, lang, (titles, rest, later), lambda w: "p" in w or "f" in w)
    pages = defaultdict(list)
    for lg, page, section, first, words in lines:
        if lg == "A" and section == "H":
            pages[page].extend(words)
    report.value("Herbal.count", len(pages))
    for mode in ("raw", "drop", "tk"):
        hits = sum(transform(v[0], mode if v[0][0] in "pftk" else "raw") in v[1:]
                   for v in pages.values())
        report.rate("Herbal."+mode, hits, len(pages))
    report.save(out, "blind")


def verify(mutate):
    require(fisher(2, 2, 0, 2) == 1/6 and fisher(0, 2, 2, 2) == 1, "upper tail")
    require(fisher(1, 2, 1, 2) == 5/6, "inclusive tail")
    require(transform("pof", "kt") == ("kot" if mutate else "kof"), "initial only")
    require(ordinary(["aa", "aa", "x"])[1] == (2, 3), "ordinary denominator")
    r = Report()
    require(r.pair("toy", ["!a"]*6, ["a"]*6, {"a"}, "drop", (6, 6)), "planted prefix")


def cli(main, test):
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--mutate", action="store_true")
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args()
    test(args.mutate)
    if args.verify:
        print("fixtures passed")
    elif len(args.paths) == 2:
        main(*args.paths)
    else:
        parser.error("supply data and output directories")


if __name__ == "__main__":
    cli(run, verify)
