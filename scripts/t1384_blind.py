"""Inventory layout pages and candidate block pairs without fitting a distance."""
import argparse
import csv
import hashlib
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

LAGS = (1, 2, 4, 8)
SIZE = 24
ROOT = Path(__file__).resolve().parents[1]
UNIT = re.compile("c[ktfp]h|ch|sh|[a-z]")


@dataclass
class Page:
    name: str
    lang: str
    quire: str
    words: list

    def count(self):
        return len(self.words)//SIZE


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def save(out, name, fields, rows):
    out.mkdir(parents=True, exist_ok=True)
    with (out/(name+".csv")).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def load(text):
    pages = {}
    last = None
    ended = False
    for raw in text.splitlines():
        header = re.match(r"<(f\d+[rv]\d?)>", raw)
        if header:
            meta = dict(re.findall(r"\$(\w)=(\w+)", raw))
            if meta.get("L") in ("A", "B"):
                name = header[1]
                pages[name] = Page(name, meta["L"], meta.get("Q", ""), [])
            continue
        line = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&/!]?)P\w*>\s*(.*)", raw)
        if not line or line[1] not in pages:
            continue
        name, tag, body = line.groups()
        first = last != name or ended or tag == "@" or "<%>" in body
        last, ended = name, "<$>" in body
        if first:
            continue
        body = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", body)
        body = re.sub(r"<[^>]*>|[{}]", "", re.sub(r"<[-~]>", ".", body))
        words = [w for w in re.split("[.,]", body) if re.fullmatch("[a-z]+", w)]
        pages[name].words.extend(tuple(UNIT.findall(w)) for w in words)
    return [p for p in pages.values() if p.words]


def page_key(p):
    folio, side, suffix = re.fullmatch(r"f(\d+)([rv])(\d*)", p.name).groups()
    return int(folio), side, int(suffix or 0)


def digest(words):
    stream = " ".join(".".join(w) for w in words)
    return hashlib.sha256(stream.encode()).hexdigest()


def inventory(pages):
    ordered = sorted(pages, key=page_key)
    for i, p in enumerate(pages):
        yield (p.lang, i+1, p.name, p.quire, ordered[i].name, len(p.words), p.count(),
               len(p.words) % SIZE, digest(p.words))


def pairs(pages):
    for k in LAGS:
        for a, b in zip(pages, pages[k:]):
            yield (a.lang, k, a.name, b.name, "same" if a.quire == b.quire else "cross",
                   a.count()*b.count())


def run(data, out):
    raw = (data/"ZL3b-n.txt").read_bytes()
    save(out, "input", "file sha256", [("ZL3b-n.txt", hashlib.sha256(raw).hexdigest())])
    all_pages = load(raw.decode())
    items, edges, totals, headers = [], [], [], []
    for lg in "AB":
        pages = [p for p in all_pages if p.lang == lg]
        require(all(p.quire for p in pages), "missing quire")
        items.extend(inventory(pages))
        headers.extend((lg, q, n) for q, n in sorted(Counter(p.quire for p in pages).items()))
        edges.extend(pairs(pages))
        for k in LAGS:
            for group in ("same", "cross"):
                weights = [n for lang, lag, a, b, g, n in edges if (lang, lag, g) == (lg, k, group)]
                totals.append((lg, k, group, len(weights), sum(weights), "unresolved"))
    save(out, "pages", "layout index page quire numeric_order words blocks tail digest", items)
    save(out, "quires", "layout quire pages", headers)
    save(out, "pairs", "layout k left right group block_pairs", edges)
    save(out, "summary", "layout k group page_pairs block_pairs distance", totals)
    save(out, "status", "layout G lower upper contrasts call", [(l, *["unresolved"]*5) for l in "AB"])


def verify(mutate):
    text = ("<f1r> <! $L=A $Q=C>\n<f1r.1,@P0> p.a\n"
            "<f1r.2,+P0> {ckh},[sh:a]<->y.?.x<$>\n<f1r.3,*P0> f.a")
    pages = load(text)
    require(len(pages) == 1 and pages[0].words == [("ckh",), ("sh",), ("y",), ("x",)], "parse")
    tiny = [Page("f1r", "A", "C", ["x"]*49), Page("f1v", "A", "C", ["x"]*25),
            Page("f2r", "A", "D", ["x"]*72)]
    require([(r[1], r[4], r[5]) for r in pairs(tiny)] ==
            [(1, "same", 2), (1, "cross", 3), (2, "cross", 5 if mutate else 6)], "block products")


def cli(main, fixtures):
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--mutate", action="store_true")
    parser.add_argument("paths", type=Path, nargs="*")
    args = parser.parse_args()
    fixtures(args.mutate)
    if args.verify:
        print("fixtures passed")
    elif len(args.paths) == 2:
        main(*args.paths)
    else:
        parser.error("supply input and output directories")


if __name__ == "__main__":
    cli(run, verify)
