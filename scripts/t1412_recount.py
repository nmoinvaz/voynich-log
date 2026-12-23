import random
import re
import statistics
import sys
from pathlib import Path

GLYPH = re.compile("ckh|cth|cph|cfh|ch|sh|[a-z]")


def load(path, keep_braces=True):
    pages = {"A": [], "B": []}
    lang = None
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        head = re.match(r"<(f[^.>]+)>\s*<!(.*)>", line)
        if head:
            m = re.search(r"\$L=(.)", head.group(2))
            lang = m.group(1) if m else None
            if lang in pages:
                pages[lang].append([])
            continue
        locus = re.match(r"<f[^>]+\.[^>]+>\s*(.*)", line)
        if not locus or lang not in pages:
            continue
        text = re.sub(r"<[-~]>", " ", locus.group(1))
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", text).replace("'", "")
        pages[lang][-1] += [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]
    return pages


def neighbors(types):
    """Types at glyph edit distance exactly 1."""
    units = {w: tuple(GLYPH.findall(w)) for w in types}
    by_units = {u: w for w, u in units.items()}
    out = {w: set() for w in types}
    slots = {}
    for w, u in units.items():
        for i in range(len(u)):
            rest = u[:i] + u[i + 1:]
            slots.setdefault((i, rest), []).append(w)
            if rest in by_units:
                out[w].add(by_units[rest])
                out[by_units[rest]].add(w)
    for group in slots.values():
        for w in group:
            out[w].update(x for x in group if x != w)
    return out


def distances(tokens, near):
    last, found = {}, []
    for i, w in enumerate(tokens):
        seen = [last[n] for n in near[w] if n in last]
        found.append(i - max(seen) if seen else None)
        last[w] = i
    return found


def summary(tokens, near):
    d = distances(tokens, near)
    have = [x for x in d if x is not None]
    return 100 * sum(x <= 10 for x in have) / len(d), statistics.median(have), len(have)


def shuffled(pages, near, draws, seed):
    rng = random.Random(seed)
    shares, medians = [], []
    for _ in range(draws):
        stream = []
        for page in pages:
            p = page[:]
            rng.shuffle(p)
            stream += p
        share, median, _ = summary(stream, near)
        shares.append(share)
        medians.append(median)
    return shares, medians


def main():
    path, long_draws = sys.argv[1], int(sys.argv[2])
    for keep in (True, False):
        pages = load(path, keep)
        for lang in "AB":
            tokens = [w for p in pages[lang] for w in p]
            near = neighbors(set(tokens))
            share, median, have = summary(tokens, near)
            sh, med = shuffled(pages[lang], near, 5, 1412)
            mean, sd = statistics.mean(sh), statistics.stdev(sh)
            print(f"braces={'kept' if keep else 'deleted'} {lang} pages={len(pages[lang])} "
                  f"tokens={len(tokens)} types={len(near)} with_relative={have} median={median} "
                  f"share={share:.4f} shuffled5={mean:.4f} sd={sd:.4f} excess={share - mean:+.4f} "
                  f"shuffled_median={statistics.mean(med)}")
            if long_draws:
                sh, med = shuffled(pages[lang], near, long_draws, 9000)
                mean = statistics.mean(sh)
                print(f"  diagnostic draws={long_draws} shuffled={mean:.4f} "
                      f"sd={statistics.stdev(sh):.4f} excess={share - mean:+.4f}")


if __name__ == "__main__":
    main()
