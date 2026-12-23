"""T1342 judged recount: T678's numbers under the reviewed code's convention, written afresh.

Usage: t1342_reviewed.py IVTFF_DIR OUT_DIR
"""

import csv
import json
import math
import random
import re
import sys
from pathlib import Path
from statistics import mean, pstdev, stdev

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1342_recount as first  # noqa: E402

HANDS, FILES, SEED = first.HANDS, first.FILES, first.SEED
SHUFFLES, RESAMPLES, CENTER, REPLICATES = 500, 200, 20, 20
ALPHA = 0.5
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
HEADER = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")

# True is the reviewed code's convention, False the first pass's choice
CODE = {
    "skip_paragraph_end": True,
    "mid_has_first": True,
    "gap_apart": True,
    "mid_smoothed": True,
    "two_glyphs": True,
    "letters_only": True,
    "tilde_joins": True,
    "needs_language": True,
    "own_header": True,
    "one_centre_stream": True,
}


def headers(path):
    out = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        if found := HEADER.match(raw):
            out[found[1]] = dict(re.findall(r"\$(\w)=(\w+)", found[2]))
    return out


def words(text, use):
    """(words as glyph tuples, drawing gap before each, paragraph ends here)"""
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".GAP.")
    if not use["tilde_joins"]:
        text = text.replace("<~>", ".")
    ends = "<$>" in text
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\{([^}]*)\}", r"\1", text).replace(",", ".")
    out, gaps, gap = [], [], False
    for word in text.split("."):
        if word == "GAP":
            gap = True
            continue
        if not use["letters_only"]:
            word = re.sub(r"@\d+;", "\x01", word.strip())
        if not word or (use["letters_only"] and not re.fullmatch(r"[a-z]+", word)):
            continue
        glyphs = tuple(GLYPH.findall(word) if use["letters_only"] else
                       re.findall(GLYPH.pattern + "|.", word))
        gaps.append(gap and bool(out))
        out.append(glyphs)
        gap = False
    return out, gaps, ends


def lines_of(path, heads, use):
    out = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not (found := LOCUS.match(raw)):
            continue
        page = found[1]
        got, gaps, ends = words(found[4], use)
        if got and (heads.get(page, {}).get("L") in ("A", "B") or not use["needs_language"]):
            out.append((page, got, gaps, ends))
    return out


def in_hand(lines, heads, hand):
    for line in lines:
        header = heads.get(line[0], {})
        scribe = header.get("H")
        if scribe is None:
            continue
        if (header.get("L") == "A" and scribe != "1") if hand == "A-1" else scribe == hand:
            yield line


def labelled(line, use):
    """(head, final glyph, position) per token; position is line, gap or in."""
    _, got, gaps, ends = line
    out = []
    for j, word in enumerate(got):
        if use["two_glyphs"] and len(word) < 2:
            continue
        if j == len(got) - 1:
            if use["skip_paragraph_end"] and ends:
                continue
            position = "line"
        elif use["gap_apart"] and gaps[j + 1]:
            position = "gap"
        elif j == 0 and not use["mid_has_first"]:
            continue
        else:
            position = "in"
        out.append((word[:-1], word[-1], position))
    return out


def tally(tokens):
    """head -> [tokens, line, in, m, line m, in m]"""
    table = {}
    for head, glyph, position in tokens:
        row = table.setdefault(head, [0, 0, 0, 0, 0, 0])
        is_m = glyph == "m"
        row[0] += 1
        row[1] += position == "line"
        row[2] += position == "in"
        row[3] += is_m
        row[4] += is_m and position == "line"
        row[5] += is_m and position == "in"
    return table


class Head:
    """One head's labels and the expected m share its line-end tokens are held against."""

    def __init__(self, row, size, use):
        n, line, mid, m, _, _ = row
        self.n, self.line, self.mid, self.m = n, line, mid, m
        if use["mid_smoothed"]:
            self.weight, self.prior = line / (mid + ALPHA * size), ALPHA
        else:
            self.weight, self.prior = None, 0.0

    def value(self, line_m, mid_m):
        if self.weight is None:
            return line_m - self.line * self.m / self.n
        return line_m - self.weight * (mid_m + self.prior)


def heads_of(table, order, size, use):
    """(line-end token count, scored heads)"""
    k, scored = 0, []
    for head in order:
        row = table[head]
        if row[1] and (row[2] or not use["mid_smoothed"]):
            k += row[1]
            scored.append((Head(row, size, use), row))
    return k, scored


def null_sums(scored, rng, draws):
    """Summed excess counts after shuffling positions within each head."""
    fixed, mixed = 0.0, []
    for head, _ in scored:
        if not head.m:
            fixed += head.value(0, 0)
        elif head.m == head.n:
            fixed += head.value(head.line, head.mid)
        else:
            flip = head.m > head.n / 2
            mixed.append((head, range(head.n), head.n - head.m if flip else head.m, flip))
    sample = rng.sample
    out = []
    for _ in range(draws):
        total = fixed
        for head, population, size, flip in mixed:
            line_m = mid_m = 0
            for i in sample(population, size):
                if i < head.line:
                    line_m += 1
                elif i < head.line + head.mid:
                    mid_m += 1
            if flip:
                line_m, mid_m = head.line - line_m, head.mid - mid_m
            total += head.value(line_m, mid_m)
        out.append(total)
    return out


def observed(scored):
    return sum(head.value(row[4], row[5]) for head, row in scored)


def exact(scored, k):
    """Excess and z from the hypergeometric moments, with no draws."""
    centre = variance = 0.0
    for head, _ in scored:
        p = head.m / head.n
        centre += head.value(head.line * p, head.mid * p)
        if head.n < 2:
            continue
        unit = p * (1 - p) / (head.n - 1)
        line = head.line * (head.n - head.line) * unit
        if head.weight is None:
            variance += line
        else:
            w = head.weight
            variance += (line + w * w * head.mid * (head.n - head.mid) * unit
                         + 2 * w * head.line * head.mid * unit)
    obs = observed(scored)
    return (obs - centre) / k, (obs - centre) / math.sqrt(variance)


def bootstrap(pages, rng, use, key):
    centre = random.Random()
    names = sorted(pages)
    m_heads = {h for name in names for h, row in pages[name][0].items() if row[3]}
    order = sorted({h for name in names for h in pages[name][0]})
    rank = {h: i for i, h in enumerate(order)}
    values = []
    for _ in range(RESAMPLES):
        if use["one_centre_stream"]:
            centre.seed(key)
        total, finals = {}, set()
        for name in rng.choices(names, k=len(names)):
            table, glyphs = pages[name]
            finals |= glyphs
            for head, row in table.items():
                if (have := total.get(head)) is None:
                    total[head] = row[:]
                else:
                    for i in range(6):
                        have[i] += row[i]
        k, scored = heads_of(total, sorted((h for h in total if h in m_heads), key=rank.get),
                             len(finals), use)
        # heads that never end in m only add line-end tokens, their excess being fixed
        k += sum(row[1] for head, row in total.items()
                 if head not in m_heads and (row[2] or not use["mid_smoothed"]))
        values.append((observed(scored) - mean(null_sums(scored, centre if use["one_centre_stream"] else rng, CENTER))) / k)
    values.sort()
    return values[int(0.025 * RESAMPLES)], values[int(0.975 * RESAMPLES) - 1]


def measure(lines, label, use, draws=True, interval=True):
    pages = {}
    for line in lines:
        pages.setdefault(line[0], []).extend(labelled(line, use))
    tokens = [t for page in pages.values() for t in page]
    table = tally(tokens)
    size = len({g for _, g, _ in tokens})
    k, scored = heads_of(table, sorted(table), size, use)
    out = {"lines": len(lines), "tokens": len(tokens), "end_tokens": k,
           "planted": round(0.071 * k)}
    out["exact_excess"], out["exact_z"] = exact(scored, k)
    if not draws:
        return out
    null = null_sums(scored, random.Random(f"{SEED}:{label}:shuffle"), SHUFFLES)
    centre, spread, obs = mean(null), pstdev(null), observed(scored)
    out["excess"] = (obs - centre) / k
    out["z"] = (obs - centre) / spread
    out["se_excess"] = spread / k / math.sqrt(SHUFFLES)
    out["se_z"] = math.sqrt((1 + out["z"] ** 2 / 2) / SHUFFLES)
    if not interval:
        return out
    split = {page: (tally(got), {g for _, g, _ in got}) for page, got in pages.items()}
    runs = [bootstrap(split, random.Random(f"{SEED}:{label}:boot{i}"), use,
                      f"{SEED}:{label}:centre{i}")
            for i in range(REPLICATES)]
    out["low"], out["high"] = runs[0]
    out["se_low"] = stdev(r[0] for r in runs)
    out["se_high"] = stdev(r[1] for r in runs)
    return out


def load(source, reading, use):
    path = source / FILES[reading]
    heads = headers(path if use["own_header"] else source / FILES["ZL3b"])
    return lines_of(path, heads, use), heads


def checks(results, out):
    rows, wanted = [], first.targets()
    gate_lines = {where for _, _, key, _, where in wanted if key == "planted"}
    for reading, hand, key, cell, where in wanted:
        value, tolerance, passed = first.check(reading, hand, key, cell, results[f"{reading} {hand}"])
        shown = value if isinstance(value, int) else f"{value:.4f}"
        gate = where in gate_lines and key == "end_tokens"
        name = f"{reading} hand {hand} {'gate ' if gate else ''}{key}"
        decides = first.deciding(reading, hand, key) and not gate
        rows.append([name, cell, shown, f"{tolerance:.4f}", "yes" if passed else "no",
                     "yes" if decides else "no", where])
    pooled = results["ZL3b pooled"]
    for name, cell, value, tolerance, where in [
        ("ZL3b pooled excess", "0.142", pooled["excess"],
         4 * math.sqrt(2) * pooled["se_excess"] + 0.0005, "results/t678/t678.md:48"),
        ("ZL3b pooled z", "36.2", pooled["z"],
         4 * math.sqrt(2) * pooled["se_z"] + 0.05, "results/t678/t678.md:48"),
        ("planted excess, half the pooled", "0.071", pooled["excess"] / 2,
         2 * math.sqrt(2) * pooled["se_excess"] + 0.0005, "findings.csv:780"),
    ]:
        passed = abs(value - float(cell)) <= tolerance
        rows.append([name, cell, f"{value:.4f}", f"{tolerance:.4f}", "yes" if passed else "no",
                     "no", where])
    for name, cell in [("gate hands 1-3 detected of 20", "20"), ("gate hands 1-3 false calls", "0"),
                       ("gate hand 5 and A-1 detected of 20", "5")]:
        rows.append([name, cell, "not run", "", "out of scope", "no", "findings.csv:780"])
    call = all(results[f"ZL3b {h}"]["z"] >= 2.326 for h in "123")
    rows.append(["call: ZL3b hands 1-3 all z >= 2.326", "shared", "shared" if call else "not shared",
                 "", "yes" if call else "no", "yes", "results/t678/t678.md:3"])
    with (out / "checks.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["name", "T678", "recount", "tolerance", "pass", "deciding", "source"])
        writer.writerows(rows)
    failed = [r for r in rows if r[4] == "no"]
    print(f"{len(rows)} rows, {sum(r[5] == 'yes' for r in rows)} deciding, {len(failed)} fail, "
          f"{sum(r[5] == 'yes' for r in failed)} deciding fail")


STEPS = [
    ("skip_paragraph_end", "last word of a paragraph-final line is left out", "it is a line-end token"),
    ("mid_has_first", "line-initial words are mid-line", "left out of mid-line"),
    ("gap_apart", "a word before a drawing gap is neither line-end nor mid-line, but is shuffled",
     "it is mid-line"),
    ("mid_smoothed", "expected share from mid-line words of the same head, 0.5 added per final glyph; "
     "heads never mid-line dropped", "hypergeometric over line-end and mid-line together"),
    ("two_glyphs", "words of one glyph are left out; ch sh cth ckh cph cfh are one glyph",
     "kept with an empty head; head is all but the last character"),
    ("letters_only", "words with ? @nnn; or an apostrophe are dropped", "kept"),
    ("tilde_joins", "<~> is removed, joining its two words", "word break"),
    ("needs_language", "pages without $L are dropped", "kept"),
    ("own_header", "each reading's own $H and $L headers", "ZL3b's headers for both readings"),
    ("one_centre_stream", "every resample is centered with the same shuffle seed, so a repeated "
     "page draw gets one value", "fresh centering draws for every resample"),
]


def unstated(source, out, results):
    """Each step alone set back to the first pass's choice."""
    with (out / "unstated.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["step", "reviewed code (judged)", "first pass", "reading", "hand",
                         "quantity", "judged", "first pass choice"])
        base = {}
        for key, code, other in STEPS:
            drawn = key == "one_centre_stream"
            for reading in FILES:
                lines, heads = load(source, reading, CODE | {key: False})
                for hand in ("1", "2", "3", "A-1") if drawn else "123":
                    use = CODE | {key: False}
                    label = f"{reading}:{hand}"
                    alt = measure(list(in_hand(lines, heads, hand)), label, use, draws=drawn)
                    if drawn:
                        was, names = results[f"{reading} {hand}"], ["low", "high"]
                    else:
                        if (reading, hand) not in base:
                            text, info = load(source, reading, CODE)
                            base[reading, hand] = measure(list(in_hand(text, info, hand)), label,
                                                          CODE, draws=False)
                        was, names = base[reading, hand], ["end_tokens", "exact_excess", "exact_z"]
                    for name in names:
                        cells = [f"{v[name]:.4f}" if isinstance(v[name], float) else v[name]
                                 for v in (was, alt)]
                        writer.writerow([key, code, other, reading, hand, name, *cells])


def main(source, out):
    source, out = Path(source), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    results = {}
    for reading in FILES:
        lines, heads = load(source, reading, CODE)
        for hand in HANDS:
            results[f"{reading} {hand}"] = measure(
                list(in_hand(lines, heads, hand)), f"{reading}:{hand}", CODE)
        if reading == "ZL3b":
            results["ZL3b pooled"] = measure(lines, "ZL3b:pooled", CODE, interval=False)
    (out / "recount.json").write_text(json.dumps(results, indent=1) + "\n")
    checks(results, out)
    unstated(source, out, results)


if __name__ == "__main__":
    main(*sys.argv[1:])
