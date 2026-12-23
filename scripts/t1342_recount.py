"""Independent recount of T678. Usage: t1342_recount.py IVTFF_DIR OUT_DIR"""

import csv
import json
import math
import random
import re
import sys
from pathlib import Path
from statistics import NormalDist, mean, stdev

ROOT = Path(__file__).resolve().parents[1]
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
HANDS = ["1", "2", "3", "5", "A-1"]
SHUFFLES, RESAMPLES, CENTER, REPLICATES, SEED = 500, 200, 20, 20, 1342
LOCUS = re.compile(r"<(f\d+[rv]\d*|fRos)\.[^,>]+,([^>]+)>\s*(.*)")
PAGE = re.compile(r"<(f\d+[rv]\d*|fRos)>\s*<!(.*)>")


def page_headers(path):
    heads = {}
    for line in path.read_text(encoding="latin-1").splitlines():
        if found := PAGE.match(line):
            heads[found[1]] = dict(re.findall(r"\$(\w)=(\w+)", found[2]))
    return heads


def tokens(text):
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = re.sub(r"@\d+;", "\x01", text.replace("{", "").replace("}", ""))
    return [t for t in re.split(r"[.,\s]+", text) if t]


def paragraph_lines(path):
    lines = []
    for line in path.read_text(encoding="latin-1").splitlines():
        found = LOCUS.match(line)
        if found and found[2].split(";")[0][1] == "P":
            if words := tokens(found[3]):
                lines.append((found[1], words))
    return lines


def hand_lines(lines, heads, hand):
    for page, words in lines:
        header = heads.get(page, {})
        scribe = header.get("H")
        if scribe is None:
            continue
        if (header.get("L") == "A" and scribe != "1") if hand == "A-1" else scribe == hand:
            yield page, words


def labelled(words):
    """(token, is line-end) for the line's last token and its interior ones."""
    return [(w, False) for w in words[1:-1]] + [(words[-1], True)]


def tally(pairs):
    """head -> [tokens, line-end tokens, m tokens, line-end m tokens]"""
    table = {}
    for word, end in pairs:
        row = table.setdefault(word[:-1], [0, 0, 0, 0])
        is_m = word[-1] == "m"
        row[0] += 1
        row[1] += end
        row[2] += is_m
        row[3] += end and is_m
    return table


def shuffled_counts(rows, rng, draws):
    """Line-end m totals after shuffling the end and mid labels within each head."""
    fixed, mixed = 0, []
    for n, e, m, _ in rows:
        if not e or not m:
            continue
        if m == n:
            fixed += e
        elif e == n:
            fixed += m
        else:
            mixed.append((range(n), min(e, m), max(e, m)))
    sample = rng.sample
    totals = []
    for _ in range(draws):
        total = fixed
        for population, small, large in mixed:
            for i in sample(population, small):
                total += i < large
        totals.append(total)
    return totals


def exact(rows, k):
    expected = variance = 0.0
    for n, e, m, _ in rows:
        expected += e * m / n
        if n > 1:
            variance += e * (m / n) * (1 - m / n) * (n - e) / (n - 1)
    excess = sum(r[3] for r in rows) - expected
    return excess / k, excess / math.sqrt(variance)


def bootstrap(pages, m_heads, rng):
    """One 200-resample page bootstrap of the excess; returns (low, high)."""
    names = sorted(pages)
    compact = {}
    for name in names:
        table = pages[name]
        compact[name] = (sum(r[1] for r in table.values()),
                         [(h, r) for h, r in table.items() if h in m_heads])
    values = []
    for _ in range(RESAMPLES):
        k, total = 0, {}
        for name in rng.choices(names, k=len(names)):
            ends, rows = compact[name]
            k += ends
            for head, row in rows:
                if (have := total.get(head)) is None:
                    total[head] = row[:]
                else:
                    for i in range(4):
                        have[i] += row[i]
        rows = list(total.values())
        obs = sum(r[3] for r in rows)
        values.append((obs - mean(shuffled_counts(rows, rng, CENTER))) / k)
    values.sort()
    return values[int(0.025 * RESAMPLES)], values[int(0.975 * RESAMPLES) - 1]


def measure(lines, label, with_bootstrap=True):
    pairs, pages = [], {}
    for page, words in lines:
        got = labelled(words)
        pairs += got
        pages.setdefault(page, []).extend(got)
    table = tally(pairs)
    rows = [table[h] for h in sorted(table)]
    k = sum(r[1] for r in rows)
    obs = sum(r[3] for r in rows)
    draws = shuffled_counts(rows, random.Random(f"{SEED}:{label}:shuffle"), SHUFFLES)
    centre, spread = mean(draws), stdev(draws)
    z = (obs - centre) / spread
    out = {
        "lines": len(lines),
        "tokens": sum(len(words) for _, words in lines),
        "end_tokens": k,
        "end_m": obs,
        "planted": round(0.071 * k),
        "excess": (obs - centre) / k,
        "z": z,
        "se_excess": spread / k / math.sqrt(SHUFFLES),
        "se_z": math.sqrt((1 + z * z / 2) / SHUFFLES),
    }
    out["exact_excess"], out["exact_z"] = exact(rows, k)
    if with_bootstrap:
        split = {page: tally(got) for page, got in pages.items()}
        m_heads = {h for h, r in table.items() if r[2]}
        runs = [bootstrap(split, m_heads, random.Random(f"{SEED}:{label}:boot{i}"))
                for i in range(REPLICATES)]
        out["low"], out["high"] = runs[0]
        out["se_low"] = stdev(r[0] for r in runs)
        out["se_high"] = stdev(r[1] for r in runs)
    return out


def targets():
    """Rows of the report's four tables, with their line numbers."""
    found, reading, kind = [], None, None
    for number, line in enumerate((ROOT / "results/t678/t678.md").read_text().splitlines(), 1):
        if line.startswith("## ") or line.startswith("### "):
            reading = next((r for r in FILES if r in line), None)
            kind = "excess" if "m excess" in line else "gate"
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not reading or not line.startswith("|") or cells[0] not in HANDS:
            continue
        where = f"results/t678/t678.md:{number}"
        hand = cells[0]
        if kind == "gate":
            for key, cell in zip(["lines", "end_tokens", "planted"], cells[1:4]):
                found.append((reading, hand, key, cell, where))
        else:
            low, high = cells[4].split(" to ")
            for key, cell in [("end_tokens", cells[2]), ("excess", cells[3]), ("low", low),
                              ("high", high), ("z", cells[5]), ("p", cells[6])]:
                found.append((reading, hand, key, cell, where))
    plan = (ROOT / "results/t678/plan.md").read_text().splitlines()
    for number, line in enumerate(plan, 1):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if line.startswith("| ") and cells[0] in FILES:
            found.append((cells[0], cells[1], "tokens", cells[3].replace(",", ""),
                          f"results/t678/plan.md:{number}"))
    return found


def deciding(reading, hand, key):
    if hand not in ("1", "2", "3"):
        return False
    keys = ["end_tokens", "excess", "z", "low", "high"] if reading == "ZL3b" else ["excess"]
    return key in keys


def check(reading, hand, key, cell, own):
    """(recount, tolerance, passed)"""
    if key in ("lines", "tokens", "end_tokens", "planted"):
        return own[key], 0, own[key] == int(cell)
    if key == "p":
        value, target = own["z"], -NormalDist().inv_cdf(float(cell))
        tolerance = 4 * math.sqrt(2) * own["se_z"] + 0.05
    else:
        value, target = own[key], float(cell)
        se, half = {"excess": ("se_excess", 0.0005), "z": ("se_z", 0.05),
                    "low": ("se_low", 0.0005), "high": ("se_high", 0.0005)}[key]
        tolerance = 4 * math.sqrt(2) * own[se] + half
    return value, tolerance, abs(value - target) <= tolerance


def main(source, out):
    source, out = Path(source), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    heads = page_headers(source / FILES["ZL3b"])
    results = {}
    for reading, name in FILES.items():
        lines = paragraph_lines(source / name)
        for hand in HANDS:
            results[f"{reading} {hand}"] = measure(
                list(hand_lines(lines, heads, hand)), f"{reading}:{hand}")
        if reading == "ZL3b":
            results["ZL3b pooled"] = measure(lines, "ZL3b:pooled", with_bootstrap=False)
    (out / "recount.json").write_text(json.dumps(results, indent=1) + "\n")

    rows = []
    for reading, hand, key, cell, where in targets():
        value, tolerance, passed = check(reading, hand, key, cell, results[f"{reading} {hand}"])
        shown = value if isinstance(value, int) else f"{value:.4f}"
        rows.append([f"{reading} hand {hand} {key}", cell, shown, f"{tolerance:.4f}",
                     "yes" if passed else "no",
                     "yes" if deciding(reading, hand, key) else "no", where])
    pooled = results["ZL3b pooled"]
    for key, cell, se, half in [("excess", "0.142", "se_excess", 0.0005), ("z", "36.2", "se_z", 0.05)]:
        tolerance = 4 * math.sqrt(2) * pooled[se] + half
        rows.append([f"ZL3b pooled {key}", cell, f"{pooled[key]:.4f}", f"{tolerance:.4f}",
                     "yes" if abs(pooled[key] - float(cell)) <= tolerance else "no", "no",
                     "results/t678/t678.md:48"])
    call = all(results[f"ZL3b {h}"]["z"] >= 2.326 for h in "123")
    rows.append(["call: ZL3b hands 1-3 all z >= 2.326", "shared", "shared" if call else "not shared",
                 "", "yes" if call else "no", "yes", "results/t678/t678.md:3"])
    with (out / "checks.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["name", "T678", "recount", "tolerance", "pass", "deciding", "source"])
        writer.writerows(rows)
    failed = [r for r in rows if r[4] == "no"]
    print(f"{len(rows)} rows, {len(failed)} fail, "
          f"{sum(r[5] == 'yes' for r in failed)} deciding fail")


if __name__ == "__main__":
    main(*sys.argv[1:])
