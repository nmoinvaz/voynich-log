"""Independent transcription counts and in-line word junctions."""
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
import argparse
import csv
import hashlib
import math
import re
import statistics as st


def save(out, name, fields, rows):
    with (out / (name + ".csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)


def headers(lines):
    pages = {}
    for s in lines:
        match = re.match(r"<(f\d+[rv]\d*)>", s)
        if match:
            pages[match[1]] = dict(re.findall(r"\$(\w)=(\w+)", s))
    return pages


def cells(zl, own):
    return {p: h for p, tags in own.items()
            if (h := zl.get(p, {}).get("H")) in ("1", "2", "3")
            and tags.get("L") == ("A" if h == "1" else "B")}


def tokens(s):
    clean = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", s)
    clean = re.sub(r"<[^>]*>|[{}]", "", clean.replace("<->", "."))
    return [w for w in re.split(r"[.,]", clean.strip()) if re.fullmatch("[a-z]+", w)]


def read(lines, selected):
    result = defaultdict(list)
    last, ended, par = None, True, 0
    for i, s in enumerate(lines, 1):
        match = re.match(r"<(f\d+[rv]\d*)\.\d+[a-z]?,(.)?P\w>\s*(.*)", s)
        if not match or match[1] not in selected:
            continue
        page, marker, text = match.groups()
        words = tokens(text)
        if not words:
            continue
        if page != last or ended or marker == "@" or "<%>" in text:
            par += 1
        result[selected[page]].append((page, par, i, words))
        last, ended = page, "<$>" in text
    return result


def glyphs(word):
    return re.findall("c[ktpf]h|[cs]h|.", word)


def bounds(word):
    g = glyphs(word)
    return g[0], g[-1]


def table(lines, left=1, right=0):
    return Counter((a[left], b[right]) for row in lines for a, b in zip(row, row[1:]))


def metrics(counts):
    x, y = Counter(), Counter()
    n = sum(counts.values())
    for (a, b), k in counts.items():
        x[a] += k
        y[b] += k
    mi = math.fsum(k * math.log2(k*n/(x[a]*y[b])) for (a,b), k in counts.items()) / n
    return mi, sum(k for (a, b), k in counts.items() if a == b)


def draws(lines, seed):
    rng = Random(seed)
    for _ in range(200):
        shuffled = []
        for line in lines:
            copy = line[:]
            mid = copy[1:-1]
            rng.shuffle(mid)
            copy[1:-1] = mid
            shuffled.append(copy)
        yield metrics(table(shuffled))


def stats(obs, sample, sd=st.pstdev):
    out = []
    for v, values in zip(obs, zip(*sample)):
        m, s = st.mean(values), sd(values)
        out.extend([v, m, s, (v-m)/s, v/m])
    return out


def check(ok, name):
    if not ok:
        raise SystemExit(name)


def verify(mutate):
    raw = ["<f1r> $H=1 $L=A", "<f1r.1,@P0> a.ch,*.{sh}<->[ckh:x]<$>",
           "<f1r.2,+P0> a.b", "<f1r.3,+P0> yo.a", "<f1r.4,@L0> e",
           "<f2v> $H=3 $L=A", "<f3v> $H=2 $L=B", "<f4v> $L=B"]
    head = headers(raw)
    keep = cells(head, head)
    check(keep == {"f1r":"1", "f3v":"2"}, "hand or language")
    rows = read(raw, keep)["1"]
    check([p for _, p, _, _ in rows] == [1,2,2], "paragraph")
    check(rows[0][-1] == ["a", "ch", "sh", "ckh"], "word parse")
    lines = [[bounds(w) for w in row[-1]] for row in rows]
    check(bounds("ckhsh") == ("ckh", "sh"), "glyphs")
    counts = table(lines)
    check(sum(counts.values()) == 5 and counts["o","a"] == 1, "junction")
    check(metrics(Counter({("a","a"):2, ("b","b"):2})) == (1., 4), "MI")
    check(next(draws(lines, 20))[1] == (1 if mutate else 0), "mutated equality count")


def cli(run, tests=verify):
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--mutate", action="store_true")
    ap.add_argument("paths", type=Path, nargs="*")
    args = ap.parse_args()
    tests(args.mutate)
    if args.verify:
        print("fixtures passed")
    elif len(args.paths) == 2:
        run(*args.paths)
    else:
        ap.error("provide DATA/ivtff and output directory")


def sources(dl, out):
    out.mkdir(parents=True, exist_ok=False)
    files = []
    data = {}
    for edition in ("ZL3b", "IT2a"):
        f = dl / (edition + "-n.txt")
        raw = f.read_bytes()
        files.append([f.name, hashlib.sha256(raw).hexdigest()])
        data[edition] = raw.decode().splitlines()
    save(out, "inputs", "file sha256", files)
    return data


def page_counts(edition, hand, rows):
    pages = defaultdict(list)
    for page, par, i, words in rows:
        pages[page].append((par, len(words)))
    for page, v in pages.items():
        yield edition, hand, page, len(set(p for p, _ in v)), len(v), sum(n for _, n in v)


def run(dl, out):
    data = sources(dl, out)
    zl = headers(data["ZL3b"])
    summary, pages, counts, null = [], [], [], []
    for ed, raw in data.items():
        head = headers(raw)
        selected = cells(zl, head)
        for h, rows in sorted(read(raw, selected).items()):
            pages.extend(page_counts(ed, h, rows))
            lines = [[bounds(w) for w in r[-1]] for r in rows]
            n = sum(map(len, lines))
            for code, a, b in [("es",1,0), ("ee",1,1), ("ss",0,0)]:
                pairs = table(lines, a, b)
                counts.extend((ed,h,code,x,y,k) for (x,y),k in sorted(pairs.items()))
            obs = metrics(table(lines))
            sample = list(draws(lines, 20 if h == "1" else 1020))
            null.extend((ed,h,i,*t) for i,t in enumerate(sample,1))
            ids = set(r[0] for r in rows)
            diff = sum(zl[p].get("H") != head[p].get("H") for p in ids)
            row = [ed,h,len(ids),diff,len(set(r[1] for r in rows)),len(lines),n,n-len(lines),
                   *stats(obs,sample),"unresolved"]
            summary.append(row)
            print(*row[:8], row[11], row[17], flush=True)
    save(out, "pages", "edition hand page paragraphs lines words", pages)
    save(out, "summary", "edition hand pages hand_diff paragraphs lines words pairs "
         "mi mi_mean mi_sd mi_z mi_ratio same same_mean same_sd same_z oe item7", summary)
    save(out, "tables", "edition hand pair left right count", counts)
    save(out, "null", "edition hand draw mi same", null)


if __name__ == "__main__":
    cli(run)
