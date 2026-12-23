"""Recount of line-end and line-start letter forms from the IVTFF transcriptions."""
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LOCUS = re.compile(r"<f[^.>]+\.[^,>]+,.(\w\w)[^>]*>\s+(.*)")
BATCHES, DRAWS = 20, 500


def read_lines(path):
    lines = []
    for raw in path.read_text(encoding="latin-1").splitlines():
        match = LOCUS.match(raw)
        if not match or not match[1].startswith("P"):
            continue
        text = match[2]
        starts, ends = "<%>" in text, "<$>" in text
        text = re.sub(r"<![^>]*>|<%>|<\$>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text).replace("{", "").replace("}", "")
        parts = [re.sub(r"<[^>]*>", "", p) for p in text.split("<->")]
        words, gap_after = [], set()
        for number, part in enumerate(parts):
            if number and words:
                gap_after.add(len(words) - 1)
            for word in re.split(r"[.,]", part):
                word = word.strip()
                if word:
                    words.append(GLYPH.findall(word) if re.fullmatch(r"[a-z]+", word) else None)
        if words:
            lines.append((words, gap_after, starts, ends))
    return lines


def positions(lines, side):
    edge, stem, mid = [], [], []
    for words, gap_after, starts, ends in lines:
        last = len(words) - 1
        for i, word in enumerate(words):
            if word is None:
                continue
            item = (tuple(word[:-1]), word[-1]) if side == "end" else (tuple(word[1:]), word[0])
            if side == "end" and i == last and not ends:
                edge.append(item)
            if side == "start" and i == 0 and not starts:
                edge.append(item)
            if (side == "end" and i in gap_after and i != last) or (side == "start" and i - 1 in gap_after):
                stem.append(item)
            if 0 < i < last and i not in gap_after and i - 1 not in gap_after:
                mid.append(item)
    return edge, stem, mid


class Excess:
    def __init__(self, target, mid, glyphs):
        inside = defaultdict(list)
        for head, glyph in mid:
            inside[head].append(glyph)
        at = defaultdict(list)
        for head, glyph in target:
            if head in inside:
                at[head].append(glyph)
        self.n = sum(map(len, at.values()))
        self.glyphs = glyphs
        self.base = dict.fromkeys(glyphs, 0.0)
        self.raw = dict.fromkeys(glyphs, 0.0)
        self.cells = []
        for head in sorted(at):
            here, there = at[head], inside[head]
            k, m = len(here), len(there)
            pool = here + there
            total = Counter(pool)
            seen = Counter(here)
            weight = (1 + k / m) / self.n
            for glyph, count in total.items():
                self.base[glyph] -= k * count / m / self.n
                self.raw[glyph] += seen[glyph] * weight - k * count / m / self.n
            if len(total) > 1:
                self.cells.append((pool, k, weight))

    def draw(self, rng):
        values = dict(self.base)
        for pool, k, weight in self.cells:
            for glyph in rng.sample(pool, k):
                values[glyph] += weight
        # heads with a single final glyph never move
        for glyph, value in self.fixed.items():
            values[glyph] += value
        return values

    def prepare(self):
        moving = dict(self.base)
        for pool, k, weight in self.cells:
            for glyph, count in Counter(pool).items():
                moving[glyph] += weight * k * count / len(pool)
        # the null mean of every head is zero, so what is left over belongs to fixed heads
        self.fixed = {g: -v for g, v in moving.items()}


def mean(xs):
    return sum(xs) / len(xs)


def sd(xs):
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def pearson(a, b):
    ma, mb = mean(a), mean(b)
    top = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    bottom = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return top / bottom if bottom else 0.0


def estimate(function, batches):
    """Value over all draws and its standard error at one batch's size."""
    everything = [d for batch in batches for d in batch]
    return function(everything), sd([function(batch) for batch in batches])


def side_result(lines, side, seed):
    edge, stem, mid = positions(lines, side)
    glyphs = sorted({g for _, g in edge + stem + mid})
    out = {"mid_tokens": len(mid)}
    arms = {}
    for name, target in (("line", edge), ("stem", stem)):
        arm = Excess(target, mid, glyphs)
        arm.prepare()
        rng = random.Random(f"{seed}-{side}-{name}")
        batches = [[arm.draw(rng) for _ in range(DRAWS)] for _ in range(BATCHES)]
        rows = {}
        for g in glyphs:
            columns = [[d[g] for d in batch] for batch in batches]
            excess, excess_se = estimate(lambda xs: arm.raw[g] - mean(xs), columns)
            z, z_se = estimate(lambda xs: (arm.raw[g] - mean(xs)) / sd(xs) if sd(xs) > 1e-12 else 0.0, columns)
            rows[g] = {"excess": excess, "excess_se": excess_se, "z": z, "z_se": z_se}
        out[name] = {"tokens": arm.n, "all_tokens": len(target), "glyphs": rows}
        arms[name] = (arm, batches)
    line = [out["line"]["glyphs"][g]["excess"] for g in glyphs]
    arm, batches = arms["stem"]
    everything = [d for batch in batches for d in batch]
    center = {g: mean([d[g] for d in everything]) for g in glyphs}
    r = pearson(line, [arm.raw[g] - center[g] for g in glyphs])
    null = [[pearson(line, [d[g] - center[g] for g in glyphs]) for d in batch] for batch in batches]
    z, z_se = estimate(lambda xs: (r - mean(xs)) / sd(xs), null)
    batch_r = [pearson([arms["line"][0].raw[g] - mean([d[g] for d in lb]) for g in glyphs],
                       [arm.raw[g] - mean([d[g] for d in sb]) for g in glyphs])
               for lb, sb in zip(arms["line"][1], batches)]
    out["replication"] = {"r": r, "r_se": sd(batch_r), "z": z, "z_se": z_se}
    return out


def main():
    data, out = Path(sys.argv[1]), Path(sys.argv[2])
    result = {}
    for name in ("ZL3b-n", "IT2a-n"):
        path = data / f"{name}.txt"
        lines = read_lines(path)
        result[name] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "lines": len(lines)}
        for side in ("end", "start"):
            result[name][side] = side_result(lines, side, f"t1321-{name}")
    out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    for name, res in result.items():
        for side in ("end", "start"):
            s = res[side]
            print(name, side, "n", s["line"]["tokens"], "stem n", s["stem"]["tokens"],
                  "r %.2f z %.1f" % (s["replication"]["r"], s["replication"]["z"]))
            rows = s["line"]["glyphs"]
            for g in sorted(rows, key=lambda g: -abs(rows[g]["excess"]))[:12]:
                t = s["stem"]["glyphs"][g]
                print(f"  {g:4s} {rows[g]['excess']:+.3f} {rows[g]['z']:6.1f} | {t['excess']:+.3f} {t['z']:5.1f}")


if __name__ == "__main__":
    main()
