"""T1269: recount T409 (closing glyphs in labels). Usage: t1269_count.py DL_DIR OUT_DIR"""

import collections
import csv
import itertools
import pathlib
import random
import re
import statistics
import sys

FILES = {"ZL": "ivtff/ZL3b-n.txt", "IT": "ivtff/IT2a-n.txt"}
CLOSERS = "ynrlmsg"
FIRSTS = ("o", "d", "y", "ch", "a", "s")
DRAWS = 2000
BOOTS = 1000
MIN_POOL = 300


def words(body, comma_joins, gap_joins, keep_q, keep_at):
    body = re.sub(r"<->|<~>", "" if gap_joins else ".", body)
    body = re.sub(r"<[^>]*>", "", body)
    body = re.sub(r"\[([^\]:]*)(?::[^\]]*)?\]", r"\1", body)
    body = re.sub(r"@\d+;", "@", body)
    body = re.sub(r"[{}']", "", body)
    if comma_joins:
        body = body.replace(",", "")
    for word in re.split(r"[.,\s]+", body):
        if word and (keep_q or "?" not in word) and (keep_at or "@" not in word):
            yield word


def read(path, comma_joins=False, gap_joins=False, keep_q=False, keep_at=True):
    """Label and text words, each as (word, illustration type, language)."""
    labels, text, page = [], [], {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        locus = re.match(r"<[^>,]+\.[^>,]+,.(\w)\w[^>]*>\s+(.*)$", line)
        if not locus:
            head = re.match(r"<[^>.,]+>\s*(.*)$", line)
            if not head:
                sys.exit(f"unparsed line in {path.name}: {line}")
            page = dict(re.findall(r"\$(\w)=(\S+?)(?=\s|>)", head[1]))
            continue
        kind, body = locus.groups()
        if kind not in "LPRC":
            sys.exit(f"unknown locus type in {path.name}: {line}")
        dest = labels if kind == "L" else text
        for word in words(body, comma_joins, gap_joins, keep_q, keep_at):
            dest.append((word, page.get("I"), page.get("L")))
    return labels, text


def closer(word):
    return word[-1] if word[-1] in CLOSERS else "other"


def first(word):
    return re.match(r"cth|ckh|cph|cfh|ch|sh|.", word)[0]


def cells(word):
    """The categories one word counts toward."""
    end = closer(word)
    out = ["end " + end]
    if end != "other":
        out.append("closer")
    if word[0] == "o":
        out.append("o")
    if first(word) in FIRSTS and first(word) != "o":
        out.append("first " + first(word))
    return out


NAMES = ["closer", "o"] + ["end " + c for c in (*CLOSERS, "other")] + ["first " + g for g in FIRSTS if g != "o"]


def pools(labels, text):
    """Each pool's key, its text words and the number of label words drawing from it."""
    by_type, by_lang = collections.defaultdict(list), collections.defaultdict(list)
    for word, kind, lang in text:
        by_type[kind].append(word)
        by_lang[lang].append(word)
    every = [word for word, _, _ in text]
    need, pool = collections.Counter(), {}
    for _, kind, lang in labels:
        if len(by_type[kind]) >= MIN_POOL:
            key, source = f"type {kind}", by_type[kind]
        elif lang is not None:
            key, source = f"language {lang} for type {kind}", by_lang[lang]
        else:
            key, source = f"all text for type {kind}", every
        need[key] += 1
        pool[key] = source
    return [(key, pool[key], need[key]) for key in sorted(need)]


def draw(groups, rng):
    coded = [([tuple(cells(w)) for w in source], n) for _, source, n in groups]
    total = sum(n for _, n in coded)
    shares = {name: [] for name in NAMES}
    for _ in range(DRAWS):
        tally = collections.Counter()
        for source, n in coded:
            tally.update(rng.choices(source, k=n))
        hits = collections.Counter()
        for names, count in tally.items():
            for name in names:
                hits[name] += count
        for name in NAMES:
            shares[name].append(hits[name] / total)
    return shares


def bounds(values):
    ordered = sorted(values)
    return ordered[10], ordered[1989]


def main():
    data, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    counts, variants, pool_rows = [], [], []
    for name, rel in FILES.items():
        labels, text = read(data / rel)
        total = len(labels)
        have = collections.Counter(c for word, _, _ in labels for c in cells(word))
        groups = pools(labels, text)
        for key, source, n in groups:
            pool_rows.append((name, key, len(source), n))
        counts.append((name, "label words", total, ""))
        counts.append((name, "text words", len(text), ""))
        for cell in NAMES:
            counts.append((name, "label " + cell, have[cell] / total, ""))

        shares = draw(groups, random.Random(1269))
        for cell in NAMES:
            se = statistics.stdev(shares[cell]) / DRAWS ** 0.5
            counts.append((name, "matched " + cell, statistics.fmean(shares[cell]), se))
            expected = sum(n * sum(cell in cells(w) for w in source) / len(source) for _, source, n in groups)
            counts.append((name, "expected " + cell, expected / total, ""))

        boot = random.Random(409)
        lows, highs = [], []
        for _ in range(BOOTS):
            low, high = bounds(boot.choices(shares["closer"], k=DRAWS))
            lows.append(low)
            highs.append(high)
        low, high = bounds(shares["closer"])
        counts.append((name, "interval low", low, statistics.stdev(lows)))
        counts.append((name, "interval high", high, statistics.stdev(highs)))
        share = have["closer"] / total
        answer = "less" if share < low else "more" if share > high else "as text"
        counts.append((name, "answer", answer, ""))

        for flags in itertools.product((False, True), repeat=4):
            comma_joins, gap_joins, keep_q, drop_at = flags
            labs, _ = read(data / rel, comma_joins, gap_joins, keep_q, not drop_at)
            variants.append((
                name,
                "joins" if comma_joins else "breaks",
                "joins" if gap_joins else "breaks",
                "kept" if keep_q else "dropped",
                "dropped" if drop_at else "kept",
                len(labs),
                f"{sum(closer(w) != 'other' for w, _, _ in labs) / len(labs):.6f}",
                f"{sum(w[0] == 'o' for w, _, _ in labs) / len(labs):.6f}",
            ))

    def save(filename, header, rows):
        with open(out / filename, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)

    fmt = lambda v: f"{v:.6f}" if isinstance(v, float) else v
    save("counts.csv", ("transcription", "name", "value", "se"), [(t, n, fmt(v), fmt(s)) for t, n, v, s in counts])
    save("pools.csv", ("transcription", "pool", "pool_words", "label_words"), pool_rows)
    save("variants.csv", ("transcription", "comma", "gap", "question", "at_code", "label_words",
                          "closer_share", "o_share"), variants)


if __name__ == "__main__":
    main()
