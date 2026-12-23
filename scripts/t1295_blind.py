"""Blind first pass: edge excess, R and split share from the stated definitions only."""
import json, math, random, re, statistics, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|.")
N, M = 100, 2000


def generated(path):
    return [[tuple(w) for w in json.loads(line)] for line in path.read_text().splitlines()]


def voynich(path, language):
    lines, lang = [], None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if raw.startswith("#"):
            continue
        header = re.match(r"<f[^.>]+>\s*<!(.*)>", raw)
        if header:
            found = re.search(r"\$L=(\w)", header.group(1))
            lang = found.group(1) if found else None
            continue
        locus = re.match(r"<[^>,]+,[@+*=]P\w?>\s*(.*)", raw)
        if not locus or lang != language:
            continue
        text = re.sub(r"<[^>]*>", "", locus.group(1))
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"@\d+;|[{}']", "", text)
        words = [tuple(GLYPH.findall(w)) for w in re.split(r"[.,\s]+", text) if w and "?" not in w]
        if words:
            lines.append(words)
    return lines


def mi(left, right):
    total = len(left)

    def entropy(counts):
        return -sum(c / total * math.log2(c / total) for c in counts.values())

    return entropy(Counter(left)) + entropy(Counter(right)) - entropy(Counter(zip(left, right)))


def draws(pairs, rng):
    left = [a for a, _ in pairs]
    right = [b for _, b in pairs]
    observed = mi(left, right)
    shuffled = []
    for _ in range(M):
        rng.shuffle(right)
        shuffled.append(mi(left, right))
    return observed, shuffled


def split_share(lines):
    counts = Counter(w for line in lines for w in line)
    once = [w for w, c in counts.items() if c == 1]
    split = sum(any(counts[w[:i]] >= 5 and counts[w[i:]] >= 5 for i in range(1, len(w))) for w in once)
    return split, len(once)


def measure(lines):
    edge = [(a[-1], b[0]) for line in lines for a, b in zip(line, line[1:])]
    within = [(a, b) for line in lines for w in line for a, b in zip(w, w[1:])]
    eo, es = draws(edge, random.Random(1295))
    wo, ws = draws(within, random.Random(12950))
    excess = eo - statistics.fmean(es)
    ratio = excess / (wo - statistics.fmean(ws))
    blocks = [(eo - statistics.fmean(es[i:i + N])) / (wo - statistics.fmean(ws[i:i + N])) for i in range(0, M, N)]
    split, once = split_share(lines)
    return {"lines": len(lines), "words": sum(map(len, lines)), "edge_pairs": len(edge), "within_pairs": len(within),
            "edge": excess, "edge_se": statistics.stdev(es) * math.sqrt(1 / N + 1 / M),
            "R": ratio, "R_se": statistics.stdev(blocks) * math.sqrt(1 + N / M),
            "split": split, "once": once, "split_share": split / once}


def main():
    dl = Path(sys.argv[1]).expanduser()
    out = {}
    for dose in ("000", "005", "010", "020"):
        for section in "AB":
            name = f"h{dose}_{section}"
            out[name] = measure(generated(ROOT / "results/t563" / f"{name}_seed780.lines.jsonl"))
            print(name, out[name]["edge"], out[name]["R"], out[name]["split_share"], flush=True)
    for section in "AB":
        out[f"voynich_{section}"] = measure(voynich(dl / "ivtff/ZL3b-n.txt", section))
        print(section, out[f"voynich_{section}"], flush=True)
    (ROOT / "results/t1295/blind.json").write_text(json.dumps(out, indent=1) + "\n")


main()
