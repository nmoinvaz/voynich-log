"""T667's D, rewritten from the reviewed conventions (listed in results/t1721/unstated.csv)."""
import collections
import re
import statistics
from pathlib import Path

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def length(word):
    return len(GLYPH.findall(word))


def voynich(path, language):
    """Blocks of (page, lines); a word with anything but a-z is None."""
    lang, blocks, previous, vocab = {}, [], None, collections.Counter()
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if head:
            lang[head[1]] = dict(re.findall(r"\$(\w)=(\w+)", head[2])).get("L")
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)", raw)
        if not locus:
            continue
        page, mark, kind, text = locus.groups()
        if lang[page] != language or not kind.startswith("P"):
            continue
        start = "<%>" in text or mark == "@"
        end = "<$>" in text
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
        text = re.sub(r"<!.*?>|<@[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1", text).replace("<->", " . ").replace("<~>", " . ")
        text = re.sub(r"<[^>]*>", "", text)
        words = ["".join(w.split()) for w in re.split(r"[.,]", text)]
        words = [w if re.fullmatch("[a-z]+", w) else None for w in words if w]
        if previous != page or start:
            blocks.append((page, []))
        blocks[-1][1].append(words)
        vocab.update(w for w in words[1:-1] if w)
        previous = None if end else page
    return blocks, vocab


def vocabulary(blocks):
    return collections.Counter(w for _, lines in blocks for line in lines for w in line[1:-1] if w)


def measure(blocks, vocab):
    main, final = [], []
    for _, lines in blocks:
        cut = [False] * len(lines)
        for i in range(1, len(lines)):
            words, before = lines[i], lines[i - 1]
            if not words or not words[0] or not before or not before[-1]:
                continue
            cut[i] = vocab[before[-1] + words[0]] > vocab[words[0]] or not vocab[words[0]]
        for i, line in enumerate(lines):
            words = line[1:] if cut[i] else line
            if not words or not words[-1]:
                continue
            last = i == len(lines) - 1
            if not last and (cut[i + 1] or not lines[i + 1] or not lines[i + 1][0]):
                continue
            sizes = [length(w) for w in words if w]
            if len(sizes) >= 4:
                (final if last else main).append((sizes, bool(words[0])))
    sd = statistics.pstdev(x for sizes, _ in main for x in sizes)

    def mean(rows, pos):
        values = []
        for sizes, _ in rows:
            k = sizes[pos]
            values.append((k - (sum(sizes) - k) / (len(sizes) - 1)) / sd)
        return statistics.fmean(values)

    return {"lines": len(main), "final_lines": len(final), "D": mean(main, -1), "final_D": mean(final, -1),
            "first_D": mean([r for r in main if r[1]], 0)}
