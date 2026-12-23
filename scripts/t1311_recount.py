"""Recount of T294: page and quire endings against the next openings."""
import os, random, re, statistics, sys

SRC = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
NEXT_DRAWS, REPLICATES, SEED = 20, 2000, 1311


def clean(text):
    text = re.sub(r"<![^>]*>|<%>|<\$>", "", text)
    text = text.replace("<->", " ").replace("<~>", " ")
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"@\d+;", "*", text)
    return re.sub(r"[{}']", "", text)


def load():
    pages = []
    for number, line in enumerate(open(SRC, encoding="latin-1"), 1):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", line)
        if head:
            quire = re.search(r"\$Q=(\w)", head.group(2)).group(1)
            pages.append(dict(name=head.group(1), quire=quire, line=number, para=[], labels=[]))
            continue
        locus = re.match(r"<(f\w+)\.\w+,.(\w)\w>\s+(.*)", line.rstrip("\n"))
        if locus:
            assert locus.group(1) == pages[-1]["name"]
            words = [w for w in re.split(r"[.,\s]+", clean(locus.group(3))) if w]
            if locus.group(2) == "P":
                pages[-1]["para"].append(words)
            elif locus.group(2) == "L":
                pages[-1]["labels"].extend(words)
    return pages


def foot(page):
    return (page["para"][-1][-3:] if page["para"] else []) + page["labels"]


def opening(page):
    return [w for words in page["para"] for w in words][:3]


def one_edit(a, b):
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i + (len(a) == len(b)):] == b[i + 1:]


def match(a, b):
    left = [w for w in foot(a) if len(w) >= 4]
    right = [w for w in opening(b) if len(w) >= 4]
    exact = any(x == y for x in left for y in right)
    return exact, exact or any(one_edit(x, y) for x in left for y in right)


def draw(seed, count):
    rng = random.Random(seed)
    for i in range(count - 1):
        for _ in range(NEXT_DRAWS):
            j = rng.randrange(count)
            if j not in (i, i + 1):
                yield i, j


def totals(pairs, table):
    n = e = o = 0
    for i, j in pairs:
        n += 1
        e += table[i][j][0]
        o += table[i][j][1]
    return n, e, o


def main():
    pages = load()
    count = len(pages)
    table = [[match(a, b) for b in pages] for a in pages]
    print("pages", count)
    nxt = [(i, i + 1) for i in range(count - 1)]
    last = [i for i in range(count - 1) if pages[i]["quire"] != pages[i + 1]["quire"]]
    for name, pairs in (("next", nxt), ("quire", [(i, i + 1) for i in last])):
        n, e, o = totals(pairs, table)
        print(f"{name} pairs {n} exact {e} {100 * e / n:.1f}% one-edit {o} {100 * o / n:.1f}%")
        for i, j in pairs:
            if table[i][j][1]:
                print(f"  {name} hit {pages[i]['name']}->{pages[j]['name']} exact={table[i][j][0]:d}"
                      f" line {pages[i]['line']}")
    n, e, o = totals(draw(SEED, count), table)
    print(f"random seed {SEED} pairs {n} exact {e} {100 * e / n:.1f}% one-edit {o} {100 * o / n:.1f}%")
    sets = [totals(draw(s, count), table) for s in range(REPLICATES)]
    series = dict(pairs=[s[0] for s in sets], exact=[s[1] for s in sets], one_edit=[s[2] for s in sets],
                  exact_rate=[100 * s[1] / s[0] for s in sets],
                  one_edit_rate=[100 * s[2] / s[0] for s in sets])
    for name, values in series.items():
        print(f"random {name} mean {statistics.mean(values):.4f} sd {statistics.stdev(values):.4f}")
    other = [(i, j) for i in range(count - 1) for j in range(count) if j not in (i, i + 1)]
    n, e, o = totals(other, table)
    print(f"all other pairs {n} exact {100 * e / n:.4f}% one-edit {100 * o / n:.4f}%")
    for i in last:
        print(f"quire {pages[i]['name']}->{pages[i + 1]['name']} | {' '.join(foot(pages[i]))}"
              f" | {' '.join(opening(pages[i + 1]))}")


if __name__ == "__main__":
    main()
