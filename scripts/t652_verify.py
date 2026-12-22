"""Recalculate T652 tables from the shared cleaned lines and frozen list."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from math import fsum, sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t652_sources as src


def records(text):
    for line in text.splitlines():
        if line.startswith("| "):
            yield [c.strip() for c in line.split("|")[1:-1]]


def audit(dl, mutate):
    candidates = (src.ROOT / "candidates.md").read_text()
    sample = [r[0] for r in records(candidates) if r[-1] == "yes"]
    with redirect_stdout(StringIO()):
        earlier = src.old.parse(dl, None)
    groups = earlier | src.panel(dl)[0]
    report = (src.ROOT / "t652.md").read_text()
    openings, pairs = report.split("## Adjacent line openings")
    values = [r for r in records(openings) if r[1] in ("First", "Later")]
    near = [r for r in records(pairs) if r[0] in sample]
    if mutate:
        values[0][4] = str(int(values[0][4]) + 1)
    bylang = defaultdict(Counter)
    matches = later = 0
    for key in sample:
        blocks = groups[key]
        language = ("Latin" if key in src.LATIN else "German" if key.startswith("D")
                    else "Middle Dutch" if key.startswith("H") else "French")
        bylang[language]["n"] += 1
        for first in (False, True):
            rows = [line for block in blocks for initial, line in block if initial == first]
            label = "First" if first else "Later"
            starts = Counter(r[0] for r in rows)
            totals = Counter(g for r in rows for g in r)
            lo = hi = False
            for g, n in totals.items():
                if n < 100:
                    continue
                probs = [sum(x == g for x in r)/len(r) for r in rows]
                mean = fsum(probs)
                sd = sqrt(mean - fsum(p*p for p in probs))
                k = starts[g]
                z = (k-mean)/sd if sd else 0.
                want = [key, label, g, str(n), str(k), f"{mean:.3f}", f"{k/mean:.3f}", f"{z:+.3f}"]
                if want not in values:
                    raise ValueError(f"opening row mismatch at {key} {label} {g}")
                values.remove(want)
                hi |= k >= 2.4*mean and z >= 5
                lo |= k <= .4*mean and z <= -5
                later += not first
            if not first:
                bylang[language]["lines"] += len(rows)
                bylang[language]["matches"] += lo and hi
                matches += lo and hi
        same = 0
        terms = []
        for block in blocks:
            line_heads = [w[0] for _, w in block]
            for i in range(1, len(block)):
                same += line_heads[i] == line_heads[i-1]
            for k in Counter(line_heads).values():
                terms.append(k*(k-1)/len(block))
        mu = fsum(terms)
        near.remove([key, str(same), f"{mu:.3f}", f"{same/mu:.3f}"])
    verdict = "Unusual" if not matches else "Ordinary" if matches/len(sample) >= .25 else "Mixed"
    if near or values or f"{verdict}. {matches}/{len(sample)} witnesses passed." not in report:
        raise ValueError("coverage or decision mismatch")
    print("| Language | Witnesses | Later lines | Both thresholds |")
    print("|---|---:|---:|---:|")
    for language, v in sorted(bylang.items()):
        print(f"| {language} | {v['n']} | {v['lines']} | {v['matches']} |")
    print(f"\nChecked {later} later-line rows, all qualifying first-line rows and all adjacent ratios.")


if __name__ == "__main__":
    audit(Path(sys.argv[4]), "--mutate=count" in sys.argv)
