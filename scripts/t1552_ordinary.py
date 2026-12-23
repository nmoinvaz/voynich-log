"""Check whether a fixed prose panel can detect the specified opening habit."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass
from fractions import Fraction
from io import StringIO
from math import ceil, floor, sqrt
from pathlib import Path
from random import Random
import sys
import unicodedata
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t632_shares as shares
import t641_sources as sources

IDS = dict(zip(("H318", "CLM13027", "Latin16195", "BIS-193", "Mazarine915",
                "UBL758", "PalLat373", "bnf_fr_412-wauchier", "bnf_fr_1728",
                "BnF_Naf_27401", "BnF_fr_263", "Lisboa_bibl_nac_134", "Lisboa_bibl_nac_135"),
               "L1 L2 L3 L4 L5 L6 L7 F1 F2 B1 B2 B3 B3".split()))
SIZES = dict(zip(dict.fromkeys(IDS.values()), (414, 609, 430, 598, 418, 460, 432, 5960, 593, 1000, 1043, 1735)))
LATIN = {"L1", "L2", "L3", "L4", "L5", "L6", "L7", "B3"}


def words(line):
    base = unicodedata.normalize("NFD", line.casefold())
    return "".join(c if c.isalpha() or unicodedata.category(c) == "Co" else " " for c in base
                   if not unicodedata.category(c).startswith("M")).split()


def blocks(path):
    root = ET.parse(path)
    tags = {t.get("ID"): t.get("LABEL") for t in root.findall(".//{*}OtherTag")}
    for b in root.findall(".//{*}TextBlock"):
        role = tags.get(b.get("TAGREFS"), "")
        if role and not role.startswith("MainZone"):
            continue
        lines = []
        for line in b.findall("{*}TextLine"):
            if tags.get(line.get("TAGREFS"), "") not in ("DefaultLine", "Main", ""):
                continue
            text = " ".join(x.get("CONTENT", "") for x in line.findall("{*}String")).strip()
            if any(c.isalpha() for c in text):
                lines.append((text, words(text)))
        if lines:
            yield lines


def clean(block, vocab, counts, mutate=False):
    for i, (text, tokens) in enumerate(block):
        first = i == 0 or text.startswith(("¶", "⁋"))
        counts["lines"] += 1
        if not first:
            prev, before = block[i-1]
            if prev.endswith(tuple("-‐‑⸗=¬")):
                reason = "marked"
            elif vocab[before[-1] + tokens[0]] > vocab[tokens[0]]:
                reason = "joined"
            elif not vocab[tokens[0]] and not unicodedata.category(prev[-1]).startswith("P"):
                reason = "rare"
            else:
                reason = None
            if reason and not mutate:
                counts[reason] += 1
                tokens = tokens[1:]
        if tokens:
            counts["first" if first else "later"] += 1
            yield first, [w[0] for w in tokens]
        else:
            counts["empty"] += 1


def parse(dl, mutation):
    hashes = sources.manifest(dl)
    if mutation == "hash":
        hashes = hashes[1:]
    if hashes != (sources.ROOT / "SHA256SUMS").read_text():
        raise ValueError("input hashes differ")
    raw = defaultdict(list)
    vocab = {True: Counter(), False: Counter()}
    for _, folder, path in sources.files(dl):
        key = IDS[folder]
        for block in blocks(path):
            raw[key].append(block)
            for _, tokens in block:
                vocab[key in LATIN].update(tokens[1:-1])
    panel = {}
    print("## Physical lines and excluded initial tokens\n")
    print("| ID | Lines | First | Marked | Joined | Rare | Removed | Empty | Later kept |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for key, size in SIZES.items():
        c = Counter()
        panel[key] = [list(clean(block, vocab[key in LATIN], c)) for block in raw[key]]
        if mutation == "inventory":
            c["lines"] -= 1
        if c["lines"] != size or size != c["first"] + c["later"] + c["empty"]:
            raise ValueError(f"line inventory mismatch for {key}")
        lost = c["marked"] + c["joined"] + c["rare"]
        print(f"| {key} | {size} | {c['first']} | {c['marked']} | {c['joined']} | {c['rare']} | "
              f"{lost/(size-c['first']):.1%} | {c['empty']} | {c['later']} |")
    return panel


@dataclass
class Letter:
    total: int = 0
    mu: Fraction = Fraction(0)
    var: Fraction = Fraction(0)
    forced: int = 0
    possible: int = 0

    def target(self, high):
        return ceil(self.mu * Fraction(12, 5)) if high else floor(self.mu * Fraction(2, 5))

    def z(self, n):
        return float(n - self.mu) / sqrt(self.var) if self.var else 0.

    def hit(self, n, high):
        cutoff = n >= self.target(True) if high else n <= self.target(False)
        return cutoff and self.var > 0 and (n-self.mu)**2 >= 25*self.var

    def feasible(self, high):
        n = self.target(high)
        return self.forced <= n <= self.possible and self.hit(n, high)


def moments(lines):
    cells = defaultdict(Letter)
    for line in lines:
        for g, n in Counter(line).items():
            c = cells[g]
            mu, var = shares.moments(line, g)
            c.total += n
            c.mu += mu
            c.var += var
            c.forced += int(n == len(line))
            c.possible += 1
    return {g: cells[g] for g in sorted(cells, key=lambda x: (-cells[x].mu, x))
            if cells[g].total >= 100}


def flags(lines, cells):
    observed = Counter(line[0] for line in lines)
    return [{g for g, c in cells.items() if c.hit(observed[g], high)} for high in (False, True)]


def plant(lines, cells, low, high):
    # Exchange first and internal positions. No line gains or loses a word.
    excess = sum(line[0] == low for line in lines) - cells[low].target(False)
    for line in lines:
        if excess <= 0:
            break
        if line[0] == low:
            for j, g in enumerate(line):
                if g != low:
                    line[0], line[j] = g, low
                    excess -= 1
                    break
    need = cells[high].target(True) - sum(line[0] == high for line in lines)
    for line in lines:
        if need <= 0:
            break
        if line[0] != high and high in line:
            j = line.index(high)
            line[0], line[j] = high, line[0]
            need -= 1


def controls(lines, mutate=False):
    cells = moments(lines)
    pair = next(((a, b) for a in cells if cells[a].feasible(False)
                 for b in cells if a != b and cells[b].feasible(True)), None)
    rng = Random(641)
    false = recovered = 0
    for _ in range(20):
        shuffled = [rng.sample(line, len(line)) for line in lines]
        false += all(flags(shuffled, cells))
        if pair:
            if not mutate:
                plant(shuffled, cells, *pair)
            low, high = flags(shuffled, cells)
            recovered += pair[0] in low and pair[1] in high
    return cells, pair, false, recovered


def checks(repo, dl, mutation):
    sample = ["Áb pre-", "fix tail mid", "dle test and", "unknown safe word.", "rare end", "¶ Also"]
    block = [(s, words(s)) for s in sample]
    vocab = Counter(["middle"])
    counts = Counter()
    split = list(clean(block, vocab, counts, mutation == "keep-split"))
    if [("".join(line), first) for first, line in split] != [
            ("ap", True), ("tm", False), ("ta", False), ("sw", False), ("re", False), ("a", True)]:
        raise ValueError("split fixture failed")
    cells, pair, false, hits = controls([list("abcd") for _ in range(500)], mutation == "no-plant")
    if pair != ("a", "b") or cells["a"].mu != 125 or false > 1 or hits < 18:
        raise ValueError("plant fixture failed")
    shares.old.vx.setup(repo, dl)
    data = {name: list(shares.load(repo / "voynich_20261028/data" / f"{name}-n.txt"))
            for name in ("ZL3b", "IT2a")}
    estimates = {name: shares.expected(rows) for name, rows in data.items()}
    if mutation == "zl":
        estimates["ZL3b"]["A", "All", "y"]["start"] += 1
    out = StringIO()
    with redirect_stdout(out):
        shares.measure(data, estimates)
    saved = (sources.ROOT.parent / "t632/t632.md").read_text()
    if out.getvalue().split("## Opening shares")[1].strip() != saved.split("## Opening shares")[1].strip():
        raise ValueError("T632 printed rows differ")
    print("# T641 · Ordinary prose line starts\n")
    print(f"Split fixture passed. Synthetic shuffles flagged {false}/20. Synthetic plants recovered {hits}/20.")
    print("T632's ZL and IT tables matched at printed precision.\n")


def subset(groups, first):
    return [line for block in groups for start, line in block if start == first]


def gate(panel):
    failures = []
    print("\n## Within-line shuffles and plants\n")
    print("| ID | Eligible | Low options | High options | Best low abs(z) | Low | High | Shuffles flagged | Plants found |")
    print("|---|---:|---:|---:|---:|---|---|---:|---:|")
    for key, groups in panel.items():
        cells, pair, false, hits = controls(subset(groups, False))
        low, high = pair or ("—", "—")
        nlo, nhi = [sum(c.feasible(h) for c in cells.values()) for h in (False, True)]
        best = max((abs(c.z(c.target(False))) for c in cells.values()
                    if c.forced <= c.target(False)), default=0.)
        print(f"| {key} | {len(cells)} | {nlo} | {nhi} | {best:.3f} | {low} | {high} | {false}/20 | {hits}/20 |")
        if false > 1 or hits < 18:
            failures.append(key)
    if failures:
        print("\nStopped before measuring observed openings. Controls failed for " + ", ".join(failures) + ".")
        raise SystemExit("control gate failed")


def measure(panel):
    count = 0
    print("\n## Openings\n\n| ID | Lines | Letter | Total | Open | Expected | O/E | z |")
    print("|---|---|---|---:|---:|---:|---:|---:|")
    for key, groups in panel.items():
        for first in (False, True):
            lines = subset(groups, first)
            cells = moments(lines)
            observed = Counter(line[0] for line in lines)
            if not first:
                count += all(flags(lines, cells))
            for g, c in cells.items():
                k = observed[g]
                print(f"| {key} | {'First' if first else 'Later'} | {g} | {c.total} | {k} | "
                      f"{float(c.mu):.3f} | {float(k/c.mu):.3f} | {c.z(k):+.3f} |")
    decision = "Ordinary" if 4*count >= len(panel) else "Mixed" if count else "Unusual"
    print(f"\n{decision}. {count}/{len(panel)} witnesses passed.\n")
    print("## Adjacent line openings\n\n| ID | Same | Expected | O/E |\n|---|---:|---:|---:|")
    for key, groups in panel.items():
        obs, exp = 0, Fraction(0)
        for block in groups:
            if block:
                initials = [line[0] for _, line in block]
                obs += sum(a == b for a, b in zip(initials, initials[1:]))
                exp += sum(Fraction(n*(n-1), len(block)) for n in Counter(initials).values())
        ratio = f"{float(obs/exp):.3f}" if exp else "—"
        print(f"| {key} | {obs} | {float(exp):.3f} | {ratio} |")


if __name__ == "__main__":
    repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
    mutation = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--mutate=")), None)
    checks(repo, dl, mutation)
    manuscripts = parse(dl, mutation)
    gate(manuscripts)
    measure(manuscripts)
