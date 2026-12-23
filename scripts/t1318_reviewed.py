"""Recount under the reviewed conventions, change one convention at a time, and write checks."""
import csv
import math
import os
import random
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1318_recount as blind

DATA = "~/Source/voynich-log/dl/ivtff/ZL3b-n.txt"
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")
REVIEWED = dict(compound=True, skip=True, apostrophe=False, split="hard")


def parse(compound, skip, apostrophe):
    """Return {section: [(page, [glyph tuple or None])]}."""
    out = {"A": [], "B": []}
    section = {}
    for raw in open(os.path.expanduser(DATA), encoding="utf-8"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            section[head[1]] = head[2]
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not locus or locus[1] not in section:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[2]).replace("<->", ".")
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
        if apostrophe:
            text = text.replace("'", "")
        words = [tuple(GLYPH.findall(w) if compound else w) if re.fullmatch("[a-z]+", w) else None
                 for w in text.strip().split(".") if w]
        if skip:
            words = [w for w in words if w]
        if any(words):
            out[section[locus[1]]].append((locus[1], words))
    return out


def hard_split(forms):
    """One cut per word, refit until stable; parts scored by log(count + .1)."""
    count = Counter(forms)
    cand = {w: [(w[:i], w[i:]) for i in range(1, len(w))] or [(w, ())] for w in count}
    pre, suf = Counter(), Counter()
    for w, n in count.items():
        for p, s in cand[w]:
            pre[p] += n / len(cand[w])
            suf[s] += n / len(cand[w])
    pick = {}
    for _ in range(30):
        new = {w: max(cand[w], key=lambda c: (math.log(pre[c[0]] + .1) + math.log(suf[c[1]] + .1),
                                              -len(c[0]))) for w in count}
        if new == pick:
            break
        pick = new
        pre, suf = Counter(), Counter()
        for w, n in count.items():
            pre[pick[w][0]] += n
            suf[pick[w][1]] += n
    pre, suf = Counter(), Counter()
    for w, n in count.items():
        pre[pick[w][0]] += n
        suf[pick[w][1]] += n
    rows = {p for p, _ in pre.most_common(40)}
    cols = set([s for s, _ in suf.most_common(41) if s][:40])
    return {w: (".".join(p) if p in rows else "OTHER",
                ".".join(s) if s in cols else ("EMPTY" if not s else "OTHER")) for w, (p, s) in pick.items()}


def soft_split(forms):
    """The blind pass's split, on glyph tuples."""
    codes = {}
    for w in forms:
        for g in w:
            codes.setdefault(g, chr(0xE000 + len(codes)))
    text = {w: "".join(codes[g] for g in w) for w in set(forms)}
    parts = blind.em_split([text[w] for w in forms])
    return {w: parts[t] for w, t in text.items()}


def run(draws, **conv):
    data = parse(conv["compound"], conv["skip"], conv["apostrophe"])
    blind.DRAWS = draws
    out = {}
    for s, section in enumerate("AB"):
        lines = data[section]
        words = [(p, w) for p, ws in lines for w in ws if w]
        pairs = [(p, a, b) for p, ws in lines for a, b in zip(ws, ws[1:]) if a and b]
        kept = [t for t in pairs if not blind.near_copy(t[1], t[2])]
        split = hard_split if conv["split"] == "hard" else soft_split
        res = blind.measure(words, kept, split([w for _, w in words]), 100 * s)
        res["dropped"] = 100 * (1 - len(kept) / len(pairs))
        res["counts"] = (len(words), len(pairs), len(kept))
        out[section] = res
    return out


def main():
    out_dir = sys.argv[1]
    main_run = run(200, **REVIEWED)
    report = open("results/t369.md", encoding="utf-8").read()
    filed = {}
    for layout, dropped, ratio in re.findall(r"\| Voynich \| ([AB]) \| ([\d.]+)% \| ([\d.]+) \|", report):
        filed[layout] = (float(dropped), float(ratio))
    before = {"A": .069, "B": .057}  # F377
    at = {m: n for n, text in enumerate(report.splitlines(), 1) for m in re.findall(r"^\| Voynich \| ([AB]) ", text)}
    rows = []

    def add(name, value, got, tol, deciding, ok):
        rows.append((name, value, got, tol, deciding, "yes" if ok else "no"))

    for s in "AB":
        r = main_run[s]
        add(f"pairs dropped {s} (%) [results/t369.md:{at[s]}]", f"{filed[s][0]}", f"{r['dropped']:.4f}", "rounds to .1", "yes",
            round(r["dropped"], 1) == filed[s][0])
        for null, value, label in (("page", filed[s][1], "within page"), ("global", before[s], "global (F377)")):
            tol = 3 * r[null]["se"] + .0005
            where = f"results/t369.md:{at[s]}" if null == "page" else "findings.csv:378"
            add(f"R {s} {label} [{where}]", f"{value:.3f}", f"{r[null]['R']:.5f}", f"{tol:.5f}", "yes",
                abs(r[null]["R"] - value) <= tol)
    for s, low, high, label in (("A", .078, .031, "undecided"), ("B", .070, .036, "copy-driven")):
        v = main_run[s]["page"]["R"]
        got = "agreement-like" if v >= low / 1.5 and v >= 2 * high else "copy-driven" if v < 1.5 * high else "undecided"
        add(f"label {s} (filed minima and maxima)", label, got, "exact", "no", got == label)
    with open(os.path.join(out_dir, "checks.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("name", "T369", "recount", "tolerance", "deciding", "pass"))
        w.writerows(rows)

    def line(name, res):
        return (f"{name}: " + "; ".join(
            f"{s} words {res[s]['counts'][0]} pairs {res[s]['counts'][1]} kept {res[s]['counts'][2]} "
            f"dropped {res[s]['dropped']:.3f}% within_excess g {res[s]['global']['within'][2]:.5f} "
            f"p {res[s]['page']['within'][2]:.5f} end_excess g {res[s]['global']['end'][2]:.5f} "
            f"p {res[s]['page']['end'][2]:.5f} R g {res[s]['global']['R']:.5f} "
            f"se {res[s]['global']['se']:.5f} p {res[s]['page']['R']:.5f} se {res[s]['page']['se']:.5f}"
            for s in "AB"))

    lines = [line("reviewed", main_run)]
    for name, change in (("letters not compound glyphs", dict(compound=False)),
                         ("unreadable word breaks the pair", dict(skip=False)),
                         ("apostrophe removed", dict(apostrophe=True)),
                         ("blind soft split", dict(split="soft"))):
        lines.append(line(name, run(200, **{**REVIEWED, **change})))
    lines.append(line("20 draws", run(20, **REVIEWED)))
    with open(os.path.join(out_dir, "variants.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    for row in rows:
        print(*row, sep=" | ")


if __name__ == "__main__":
    main()
