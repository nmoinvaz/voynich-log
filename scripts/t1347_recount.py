"""Glyph coupling across word gaps, doubtful spaces kept, joined, or random gaps joined."""
import argparse
import json
import math
import random
import re
from collections import Counter
from pathlib import Path

FILES = {"ZL": "ZL3b-n.txt", "GC2a": "GC2a-n.txt"}
EVA_UNIT = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.")
ONE_UNIT = re.compile(r"@\d+;|.")
BATCHES = 10


def parse_line(text, unit):
    """Return the words of a line and the gap kind between each two ('.', ',' or '|')."""
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[-~]>", "\x00", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "").replace(" ", "")
    words, gaps, pending = [], [], ""
    for part in re.split(r"([.,\x00])", text):
        if part in (".", ",", "\x00"):
            pending += part
        elif part:
            if words:
                gaps.append("|" if "\x00" in pending else "." if "." in pending else ",")
            words.append(tuple(unit.findall(part)))
            pending = ""
    return words, gaps


def read(path, reading):
    """{language: [page, ...]}, page = [(words, gaps), ...]."""
    unit = ONE_UNIT if reading == "GC2a" else EVA_UNIT
    out = {"A": {}, "B": {}}
    lang = None
    for raw in path.read_text(encoding="latin-1").splitlines():
        if raw.startswith("#"):
            continue
        head = re.match(r"<(f[0-9a-zRV]+)>\s*(.*)", raw)
        if head:
            m = re.search(r"\$L=(\w)", head.group(2))
            lang = m.group(1) if m else None
            continue
        locus = re.match(r"<(f[^.>]+)\.[^,>]+,.(\w)\w*[^>]*>\s*(.*)", raw)
        if not locus or locus.group(2) != "P" or lang not in out:
            continue
        words, gaps = parse_line(locus.group(3), unit)
        if words:
            out[lang].setdefault(locus.group(1), []).append((words, gaps))
    return {k: list(v.values()) for k, v in out.items()}


def join(words, gaps, chosen):
    out = [words[0]]
    for i, word in enumerate(words[1:]):
        if i in chosen:
            out[-1] = out[-1] + word
        else:
            out.append(word)
    return out


def variant(pages, how, rng=None):
    """Lines as word lists for 'original', 'all' or 'random'; also the number of joins."""
    result, joins = [], 0
    for page in pages:
        lines = []
        for words, gaps in page:
            doubtful = [i for i, g in enumerate(gaps) if g == ","]
            if how == "original":
                chosen = set()
            elif how == "all":
                chosen = set(doubtful)
            else:
                open_gaps = [i for i, g in enumerate(gaps) if g != "|"]
                chosen = set(rng.sample(open_gaps, len(doubtful)))
            joins += len(chosen)
            lines.append(join(words, gaps, chosen))
        result.append(lines)
    return result, joins


class Coder:
    def __init__(self):
        self.ids = {}

    def __call__(self, glyph):
        return self.ids.setdefault(glyph, len(self.ids))


def encode(lines_by_page, coder):
    """Each word as (first*256, last); -1 where the edge glyph is unreadable."""
    return [[[(-1 if w[0] == "?" else coder(w[0]) * 256, -1 if w[-1] == "?" else coder(w[-1]))
              for w in line] for line in page] for page in lines_by_page]


def page_cells(page):
    keys = []
    for line in page:
        for a, b in zip(line, line[1:]):
            if a[1] >= 0 and b[0] >= 0:
                keys.append(b[0] + a[1])
    return Counter(keys)


def stats(cells, flog, jackknife):
    """(MI in nats, same count) of all pages, then of all pages but each one."""
    total, row, col, same = Counter(), Counter(), Counter(), 0
    per_page = []
    for page in cells:
        prow, pcol, psame = {}, {}, 0
        for key, n in page.items():
            first, last = key >> 8, key & 255
            total[key] += n
            prow[last] = prow.get(last, 0) + n
            pcol[first] = pcol.get(first, 0) + n
            if first == last:
                psame += n
        for k, n in prow.items():
            row[k] += n
        for k, n in pcol.items():
            col[k] += n
        same += psame
        per_page.append((prow, pcol, psame, sum(page.values())))
    n_all = sum(row.values())
    s_cell = sum(flog[v] for v in total.values())
    s_row = sum(flog[v] for v in row.values())
    s_col = sum(flog[v] for v in col.values())
    out = [((s_cell - s_row - s_col + flog[n_all]) / n_all, same)]
    if jackknife:
        for page, (prow, pcol, psame, pn) in zip(cells, per_page):
            c, r, k = s_cell, s_row, s_col
            for key, n in page.items():
                v = total[key]
                c += flog[v - n] - flog[v]
            for key, n in prow.items():
                v = row[key]
                r += flog[v - n] - flog[v]
            for key, n in pcol.items():
                v = col[key]
                k += flog[v - n] - flog[v]
            m = n_all - pn
            out.append(((c - r - k + flog[m]) / m, same - psame))
    return out


def measure(coded, draws, rng, jackknife):
    """Observed statistics and one list of them per shuffle of word order within lines."""
    words = sum(len(line) for page in coded for line in page)
    flog = [0.0] + [n * math.log(n) for n in range(1, words + 1)]
    observed = stats([page_cells(p) for p in coded], flog, jackknife)
    work = [[list(line) for line in page] for page in coded]
    null = []
    shuffle = rng.shuffle
    for _ in range(draws):
        for page in work:
            for line in page:
                shuffle(line)
        null.append(stats([page_cells(p) for p in work], flog, jackknife))
    return observed, null


def mean_sd(values):
    mean = sum(values) / len(values)
    return mean, math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))


def zscores(observed, null, picks, half):
    """z and null mean for every replicate (0 = all pages) from the chosen draws."""
    out = []
    for i, obs in enumerate(observed):
        mean, sd = mean_sd([null[d][i][half] for d in picks])
        out.append(((obs[half] - mean) / sd, mean, obs[half]))
    return out


def jack_se(diffs):
    n = len(diffs)
    mean = sum(diffs) / n
    return math.sqrt((n - 1) / n * sum((d - mean) ** 2 for d in diffs))


def values_for(runs, picks):
    """Every reported number of one reading, from the chosen draws."""
    out, z = {}, {}
    for half, name in ((0, "mi_z"), (1, "same_z")):
        for lang in "AB":
            for how in ("original", "all"):
                z[lang, how] = zscores(*runs[lang, how], picks, half)
                if half == 1:
                    out[f"oe.{lang}.{how}"] = z[lang, how][0][2] / z[lang, how][0][1]
        # pages of A then pages of B, each dropped in turn from its own section
        pooled = {}
        for how in ("original", "all"):
            a, b = [v[0] for v in z["A", how]], [v[0] for v in z["B", how]]
            pooled[how] = [(a[0] + b[0]) / 2] + [(x + b[0]) / 2 for x in a[1:]] \
                + [(a[0] + y) / 2 for y in b[1:]]
        for section, orig, joined in [("P", pooled["original"], pooled["all"])] + [
                (l, [v[0] for v in z[l, "original"]], [v[0] for v in z[l, "all"]]) for l in "AB"]:
            diffs = [j - o for o, j in zip(orig[1:], joined[1:])]
            key = f"{section}.{name}"
            out[key + ".as_read"] = orig[0]
            out[key + ".joined"] = joined[0]
            out[key + ".change"] = joined[0] - orig[0]
            out[key + ".se"] = jack_se(diffs)
            out[key + ".ratio"] = out[key + ".change"] / out[key + ".se"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--draws", type=int, default=1000)
    ap.add_argument("--copies", type=int, default=20)
    ap.add_argument("--copy-draws", type=int, default=200)
    ap.add_argument("--readings", default="ZL,GC2a")
    args = ap.parse_args()
    result = {"draws": args.draws, "copies": args.copies, "copy_draws": args.copy_draws}
    for reading in args.readings.split(","):
        pages = read(args.data / FILES[reading], reading)
        coder, runs, inventory = Coder(), {}, {}
        for lang in "AB":
            for how in ("original", "all"):
                lines, joins = variant(pages[lang], how)
                flat = [line for page in lines for line in page]
                inventory[f"{lang}.{how}"] = {
                    "doubtful": sum(g.count(",") for p in pages[lang] for _, g in p),
                    "joined": joins, "lines": len(flat), "words": sum(map(len, flat)),
                    "pairs": sum(len(l) - 1 for l in flat)}
                rng = random.Random(f"t1347|{reading}|{lang}|{how}")
                runs[lang, how] = measure(encode(lines, coder), args.draws, rng, True)
                print(reading, lang, how, inventory[f"{lang}.{how}"],
                      "pages", len(lines), flush=True)
        size = args.draws // BATCHES
        full = values_for(runs, range(args.draws))
        batches = [values_for(runs, range(i * size, (i + 1) * size)) for i in range(BATCHES)]
        values = {k: {"value": v, "se": mean_sd([b[k] for b in batches])[1] / math.sqrt(BATCHES)}
                  for k, v in full.items()}
        changes = {"mi_z": [], "same_z": []}
        for copy in range(args.copies):
            z = {}
            for lang in "AB":
                rng = random.Random(f"t1347|{reading}|{lang}|random|{copy}")
                lines, _ = variant(pages[lang], "random", rng)
                observed, null = measure(encode(lines, coder), args.copy_draws, rng, False)
                for half, name in ((0, "mi_z"), (1, "same_z")):
                    z[lang, name] = zscores(observed, null, range(args.copy_draws), half)[0][0]
            for name in changes:
                changes[name].append((z["A", name] + z["B", name]) / 2
                                     - full[f"P.{name}.as_read"])
            print(reading, "copy", copy + 1, *(round(changes[n][-1], 3) for n in changes),
                  flush=True)
        for name, series in changes.items():
            if series:
                mean, sd = mean_sd(series)
                values[f"random.{name}"] = {"value": mean, "se": sd / math.sqrt(len(series)),
                                            "copies": series}
        result[reading] = {"inventory": inventory, "values": values}
    args.out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
