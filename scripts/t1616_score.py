"""Control and score for T1616: control <dl> <out>, or score <dl> <out>."""
from itertools import compress
from math import lcm
from pathlib import Path
from random import Random
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1616_load as load
import t1616_marks as marks

PINNED = Path(__file__).resolve().parents[1] / "results/t1616/SHA256SUMS"
SHUFFLES, DRAWS, PLANT, QUALIFY = 1000, 20, 0.03, 300


class Mid:
    """Mid-line abbreviation flags of one manuscript, with exact integer position sums."""

    def __init__(self, lines, tail=1):
        flags = [(len(x), x[1:len(x) - tail]) for x in lines]
        self.unit = lcm(*{n - 1 for n, _ in flags})
        self.lines = [(n, bits, range(1, len(bits) + 1), self.unit // (n - 1)) for n, bits in flags]
        self.n_a = sum(sum(bits) for _, bits, _, _ in self.lines)
        self.n_u = sum(len(bits) for _, bits, _, _ in self.lines) - self.n_a
        self.total = sum(sum(pos) * scale for _, _, pos, scale in self.lines)

    def right(self, copy):
        return sum(sum(compress(pos, bits)) * scale for (_, _, pos, scale), bits in zip(self.lines, copy))

    def observed(self):
        return self.right(bits for _, bits, _, _ in self.lines)

    def d(self, right):
        both = self.n_a + self.n_u
        return (right * both - self.total * self.n_a) / (self.n_a * self.n_u * self.unit)

    def canonical(self):
        """Each line's flags in an order that depends only on their count."""
        return [sorted(bits, reverse=True) for _, bits, _, _ in self.lines]

    def null(self):
        rng = Random(1616)
        copy = self.canonical()
        mixed = [(bits, pos, scale) for bits, (_, _, pos, scale) in zip(copy, self.lines) if 0 < sum(bits) < len(bits)]
        fixed = self.right(copy) - sum(sum(compress(pos, bits)) * scale for bits, pos, scale in mixed)
        out = []
        for _ in range(SHUFFLES):
            right = fixed
            for bits, pos, scale in mixed:
                rng.shuffle(bits)
                right += sum(compress(pos, bits)) * scale
            out.append(right)
        out.sort()
        return out


def test(mid):
    if not mid.n_a or not mid.n_u:
        return None
    null, right = mid.null(), mid.observed()
    return {"d": mid.d(right), "q99": mid.d(null[989]), "q01": mid.d(null[9]), "pass": right > null[989],
            "p": (1 + sum(x >= right for x in null)) / (SHUFFLES + 1)}


def flags(raw, ignore=frozenset()):
    lines = [w for w in map(marks.words, raw) if len(w) >= 4]
    return [[int(marks.abbreviated(word, ignore)) for word in line] for line in lines]


def control(corpus):
    mids = {key: Mid(flags(raw)) for key, raw in corpus.items()}
    key = max(mids, key=lambda k: mids[k].n_a + mids[k].n_u)
    mid = mids[key]
    expected = (1 / mid.n_a + 1 / mid.n_u) * sum(
        sum(bits) * (len(bits) - sum(bits)) / len(bits) / (n - 1) for n, bits, _, _ in mid.lines)
    q = PLANT / expected
    out = {"manuscript": key, "abbreviated_mid": mid.n_a, "other_mid": mid.n_u, "e": expected, "q": q}
    if q > 1:
        return out | {"gate": "control-failed"}
    null = mid.null()
    draws = []
    for draw in range(DRAWS):
        rng = Random(16160 + draw)
        shuffled, planted = mid.canonical(), []
        for bits in shuffled:
            rng.shuffle(bits)
            moved = list(bits)
            for i in range(len(bits) - 1):
                if bits[i] and not bits[i + 1] and rng.random() < q:
                    moved[i], moved[i + 1] = 0, 1
            planted.append(moved)
        row = {"draw": draw}
        for name, copy in (("unplanted", shuffled), ("planted", planted)):
            right = mid.right(copy)
            row[name] = mid.d(right)
            row[name + "_pass"] = right > null[989]
        draws.append(row)
    planted = sum(r["planted_pass"] for r in draws)
    unplanted = sum(r["unplanted_pass"] for r in draws)
    gate = "passed" if planted >= 18 and unplanted <= 1 else "control-failed"
    return out | {"q99": mid.d(null[989]), "planted_passes": planted, "unplanted_passes": unplanted,
                  "gate": gate, "draws": draws}


def control_table(c):
    out = ["# Positive control\n",
           f"Manuscript {c['manuscript']}: {c['abbreviated_mid']} abbreviated and {c['other_mid']} other "
           f"mid-line words. E = {c['e']:.5f}, q = {c['q']:.5f}.\n"]
    if "draws" not in c:
        return "\n".join(out + [f"Gate: **{c['gate']}**."]) + "\n"
    out += ["| Copies | Above null q99 | Bar |", "|---|---:|---:|",
            f"| planted | {c['planted_passes']} of 20 | at least 18 |",
            f"| unplanted | {c['unplanted_passes']} of 20 | at most 1 |",
            f"\nNull q99 = {c['q99']:+.5f}. Gate: **{c['gate']}**.\n",
            "| Draw | Unplanted D | Above | Planted D | Above |", "|---:|---:|---|---:|---|"]
    for r in c["draws"]:
        out.append(f"| {r['draw']} | {r['unplanted']:+.5f} | {'yes' if r['unplanted_pass'] else 'no'} | "
                   f"{r['planted']:+.5f} | {'yes' if r['planted_pass'] else 'no'} |")
    return "\n".join(out) + "\n"


def score(corpus, info):
    rows = []
    for key, raw in corpus.items():
        lines = flags(raw)
        mid = Mid(lines)
        last = sum(x[-1] for x in lines) / len(lines)
        fifths = [[0, 0] for _ in range(5)]
        for x in lines:
            for i in range(1, len(x) - 1):
                cell = fifths[min(4, 5 * i // (len(x) - 1))]
                cell[0] += x[i]
                cell[1] += 1
        row = dict(zip(("language", "date", "form"), info[key]))
        row |= {"id": key, "abbreviated_mid": mid.n_a, "other_mid": mid.n_u, "qualifies": mid.n_a >= QUALIFY,
                "mid_share": mid.n_a / (mid.n_a + mid.n_u), "last_share": last, "fifths": fifths,
                "main": test(mid), "no_penultimate": test(Mid(lines, tail=2))}
        row["jump"] = last - row["mid_share"]
        if row["language"] == "German":
            strict = Mid(flags(raw, marks.GERMAN_VOWEL_MARKS))
            row["no_vowel_marks"] = test(strict) | {"abbreviated_mid": strict.n_a}
        rows.append(row)
        print(key, file=sys.stderr, flush=True)
    return rows


def count(rows, keep=lambda r: True):
    q = [r for r in rows if r["qualifies"] and keep(r)]
    passing = sum(r["main"]["pass"] for r in q)
    if len(q) < 3:
        word = "undecided"
    else:
        word = "supported" if 2 * passing >= len(q) else "refuted" if not passing else "mixed"
    return {"qualifying": len(q), "passing": passing, "verdict": word}


def cell(t, key="d"):
    return "-" if t is None else f"{t[key]:+.4f}"


def score_table(s):
    out = ["# Score\n", "| Reading | Qualifying | Pass | Rule gives |", "|---|---:|---:|---|"]
    for name, c in s["readings"].items():
        out.append(f"| {name} | {c['qualifying']} | {c['passing']} | {c['verdict']} |")
    out += ["\n## Per manuscript\n",
            "Q is at least 300 abbreviated mid-line words. The last three columns decide nothing.\n",
            "| ID | Language | Date | Form | Abbr. mid | Q | D | Null q99 | p | Pass | Last-word jump | "
            "Null q01 | D without 2nd-to-last | q99 |",
            "|---|---|---|---|---:|---|---:|---:|---:|---|---:|---:|---:|---:|"]
    for r in s["rows"]:
        t, u = r["main"], r["no_penultimate"]
        p = "-" if t is None else f"{t['p']:.3f}"
        passed = "-" if t is None else "yes" if t["pass"] else "no"
        out.append(f"| {r['id']} | {r['language']} | {r['date']} | {r['form']} | {r['abbreviated_mid']} | "
                   f"{'yes' if r['qualifies'] else 'no'} | {cell(t)} | {cell(t, 'q99')} | {p} | {passed} | "
                   f"{r['jump']:+.4f} | {cell(t, 'q01')} | {cell(u)} | {cell(u, 'q99')} |")
    out += ["\n## German without vowel marks\n", "| ID | Abbr. mid | D | Null q99 | p |", "|---|---:|---:|---:|---:|"]
    for r in s["rows"]:
        if "no_vowel_marks" in r:
            t = r["no_vowel_marks"]
            out.append(f"| {r['id']} | {t['abbreviated_mid']} | {t['d']:+.4f} | {t['q99']:+.4f} | {t['p']:.3f} |")
    out += ["\n## Abbreviated share of mid-line words by fifth of rightwardness\n",
            "| ID | 0-.2 | .2-.4 | .4-.6 | .6-.8 | .8-1 | Last word |", "|---|---:|---:|---:|---:|---:|---:|"]
    for r in s["rows"]:
        shares = ["-" if not n else f"{a / n:.3f}" for a, n in r["fifths"]]
        out.append(f"| {r['id']} | {' | '.join(shares)} | {r['last_share']:.3f} |")
    return "\n".join(out) + "\n"


def main(mode, dl, out):
    if load.inputs(dl) != PINNED.read_text():
        sys.exit("input hashes differ from SHA256SUMS")
    corpus = load.corpus(dl)
    if mode == "control":
        result, table = control(corpus), control_table
    else:
        gate = json.loads((out / "control.json").read_text())["gate"]
        if gate != "passed":
            sys.exit("control " + gate)
        rows = score(corpus, load.info(dl))
        readings = {"all (decides)": count(rows),
                    "prose only": count(rows, lambda r: r["form"] == "prose"),
                    "Latin only": count(rows, lambda r: r["language"] == "Latin")}
        result, table = {"readings": readings, "rows": rows}, score_table
    (out / f"{mode}.json").write_text(json.dumps(result, indent=1) + "\n")
    (out / f"{mode}.md").write_text(table(result))


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
