"""Recount of T1294: gate (leaves, pairs, planted control) and score (D and null)."""
import csv
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

READINGS = (("ZL3b", "ZL3b-n.txt", 1286000), ("IT2a", "IT2a-n.txt", 1287000))
DRAWS = 20000
TRIALS = 20
PAGE = re.compile(r"^<(f[^.>,]+)>\s*<!(.*)>")
LOCUS = re.compile(r"^<(f[^.>,]+)\.[^,>]+,[^A-Za-z>]([A-Za-z])[^>]*>\s*(.*)$")


def words(text):
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*)(?::[^\]]*)?\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch(r"[a-z]+", w)]


def read_pages(path):
    pages = {}
    for number, line in enumerate(path.read_text("latin-1").splitlines(), 1):
        m = PAGE.match(line)
        if m and m[1] != "fRos":
            pages[m[1]] = (dict(re.findall(r"\$(\w)=(\S+)", m[2])), number)
    return pages


def read_loci(path):
    loci = defaultdict(list)
    for line in path.read_text("latin-1").splitlines():
        m = LOCUS.match(line)
        if m and m[2] == "P":
            loci[m[1]].extend(words(m[3]))
    return loci


def build_leaves(pages):
    herbal = {v["Q"] for v, _ in pages.values() if v.get("I") == "H"}
    groups = defaultdict(list)
    for name, (v, line) in pages.items():
        groups[v["Q"], v["F"]].append((name, v, line))
    leaves = []
    for (q, f), panels in groups.items():
        folios = {int(re.match(r"f(\d+)", n)[1]) for n, _, _ in panels}
        sheets = {v["B"] for _, v, _ in panels}
        assert len(folios) == 1 and len(sheets) == 1, (q, f, folios, sheets)
        leaves.append(dict(Q=q, F=f, B=sheets.pop(), folio=folios.pop(), panels=panels))
    leaves.sort(key=lambda x: (x["Q"], x["F"]))
    rank = Counter()
    last = {}
    for leaf in leaves:
        q = leaf["Q"]
        rank[q] += 1
        leaf["rank"] = rank[q]
        assert leaf["folio"] > last.get(q, 0), (q, leaf["F"])
        last[q] = leaf["folio"]
    return leaves, herbal


def leaf_words(leaf, loci):
    sides = {"r": [], "v": []}
    for name, _, _ in leaf["panels"]:
        sides[re.match(r"f\d+([rv])", name)[1]].extend(loci.get(name, []))
    return sides["r"], sides["v"]


def exclusion(leaf, loci, herbal):
    values = [v for _, v, _ in leaf["panels"]]
    if leaf["Q"] in herbal:
        return "herbal quire"
    if any(v.get("I") in (None, "H", "?", "@") for v in values):
        return "herbal or unknown illustration"
    hands = {v.get("H") for v in values}
    langs = {v.get("L") for v in values}
    if len(hands) != 1 or not str(next(iter(hands))).isdigit() or len(langs) != 1 \
            or next(iter(langs)) not in ("A", "B"):
        return "unknown or mixed hand/language"
    if {re.match(r"f\d+([rv])", n)[1] for n, _, _ in leaf["panels"]} != {"r", "v"}:
        return "missing side"
    if not all(leaf_words(leaf, loci)):
        return "missing side text"
    return ""


def pair_up(eligible):
    strata = defaultdict(lambda: ([], []))
    ordered = sorted(eligible, key=lambda x: x["folio"])
    for i, a in enumerate(ordered):
        for b in ordered[i + 1:]:
            if (a["Q"], a["H"], a["L"]) != (b["Q"], b["H"], b["L"]):
                continue
            key = (a["Q"], abs(a["rank"] - b["rank"]), a["H"], a["L"])
            strata[key][0 if a["B"] == b["B"] else 1].append((a["folio"], b["folio"]))
    return {k: strata[k] for k in sorted(strata)}


def targets_of(strata):
    return sorted((p, pool) for conj, pool in strata.values() for p in conj if pool)


def cosine(a, b):
    dot = sum(n * b[w] for w, n in a.items() if w in b)
    return dot / math.sqrt(sum(n * n for n in a.values()) * sum(n * n for n in b.values()))


def contrasts(targets, tokens):
    counts = {f: Counter(t) for f, t in tokens.items()}
    out = []
    for pair, pool in targets:
        target = cosine(counts[pair[0]], counts[pair[1]])
        others = [cosine(counts[a], counts[b]) for a, b in pool]
        mean = math.fsum(others) / len(others)
        out.append((pair, target, mean, [x - mean for x in others]))
    return out


def test(rows, seed):
    rng = random.Random(seed)
    n = len(rows)
    observed = math.fsum(target - mean for _, target, mean, _ in rows) / n
    upper = lower = 0
    pools = [diffs for *_, diffs in rows]
    for _ in range(DRAWS):
        pseudo = math.fsum(rng.choice(diffs) for diffs in pools) / n
        upper += pseudo >= observed
        lower += pseudo <= observed
    return observed, upper, lower


def plant(tokens, conjugates, rng):
    out = {f: list(t) for f, t in tokens.items()}
    drawn = changed = 0
    for pair in conjugates:
        side = rng.randrange(2)
        recipient, donor = pair[side], pair[1 - side]
        k = (len(tokens[recipient]) * 5 + 50) // 100
        for at in rng.sample(range(len(tokens[recipient])), k):
            word = rng.choice(tokens[donor])
            changed += word != out[recipient][at]
            out[recipient][at] = word
        drawn += k
    return out, drawn, changed


def setup(dl):
    pages = read_pages(dl / READINGS[0][1])
    leaves, herbal = build_leaves(pages)
    for name, filename, base in READINGS:
        loci = read_loci(dl / filename)
        rows, eligible, tokens = [], [], {}
        for leaf in leaves:
            why = exclusion(leaf, loci, herbal)
            recto, verso = leaf_words(leaf, loci)
            values = leaf["panels"][0][1]
            if leaf["Q"] not in herbal:
                rows.append([name, leaf["folio"], leaf["Q"], leaf["rank"], values.get("H", ""),
                             values.get("L", ""), leaf["B"], leaf["F"],
                             " ".join(n for n, _, _ in leaf["panels"]),
                             " ".join(str(line) for _, _, line in leaf["panels"]),
                             len(recto) + len(verso), len(recto), len(verso), why])
            if not why:
                eligible.append(dict(leaf, H=values["H"], L=values["L"]))
                tokens[leaf["folio"]] = recto + verso
        yield name, base, rows, pair_up(eligible), tokens


def write(path, header, rows):
    with path.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def label(pairs):
    return " ".join(f"{a}-{b}" for a, b in pairs)


def gate(dl, out):
    leaf_rows, pair_rows, plant_rows, gate_rows = [], [], [], []
    for name, base, rows, strata, tokens in setup(dl):
        leaf_rows += rows
        for (q, distance, hand, lang), (conj, pool) in strata.items():
            pair_rows.append([name, q, distance, hand, lang, len(conj), len(pool),
                              len(conj) if pool else 0, label(conj), label(pool)])
        targets = targets_of(strata)
        conjugates = sorted(p for conj, _ in strata.values() for p in conj)
        hits = 0
        for trial in range(1, TRIALS + 1):
            planted, drawn, changed = plant(tokens, conjugates, random.Random(base + trial))
            d, upper, lower = test(contrasts(targets, planted), base + 100 + trial)
            p = (1 + upper) / (DRAWS + 1)
            hits += p < .01
            plant_rows.append([name, trial, drawn, changed, d, upper, lower, p,
                               (1 + lower) / (DRAWS + 1), int(p < .01)])
        gate_rows.append([name, len(targets), len(conjugates), hits, TRIALS,
                          int(len(targets) >= 5 and hits >= 16)])
    write(out / "leaves.csv", "edition folio Q rank H L B F panels zl_lines tokens recto verso "
          "exclusion".split(), leaf_rows)
    write(out / "pairs.csv", "edition Q distance H L conjugate other matched targets "
          "controls".split(), pair_rows)
    write(out / "plants.csv", "edition trial draws changes D upper_draws lower_draws upper_p "
          "lower_p detected".split(), plant_rows)
    write(out / "gate.csv", "edition matched conjugates hits trials passed".split(), gate_rows)


def score(dl, out):
    with (out / "gate.csv").open(newline="") as f:
        assert all(row["passed"] == "1" for row in csv.DictReader(f)), "gate failed"
    score_rows, contrast_rows, summary = [], [], []
    for name, base, _, strata, tokens in setup(dl):
        rows = contrasts(targets_of(strata), tokens)
        d, upper, lower = test(rows, base + 100)
        score_rows.append([name, d, upper, lower, (1 + upper) / (DRAWS + 1),
                           (1 + lower) / (DRAWS + 1)])
        for pair, target, mean, diffs in rows:
            key = next(k for k, (conj, _) in strata.items() if pair in conj)
            contrast_rows.append([name, key[0], key[1], label([pair]), target, mean,
                                  mean + max(diffs), target - mean])
        summary.append([name, len(rows), sum(t - m > 0 for _, t, m, _ in rows), d,
                        math.fsum(max(x[3]) for x in rows) / len(rows)])
    write(out / "score.csv", "edition D upper_draws lower_draws upper_p lower_p".split(),
          score_rows)
    write(out / "contrasts.csv",
          "edition Q distance pair cosine pool_mean pool_max difference".split(), contrast_rows)
    write(out / "bounds.csv", "edition matched positive D max_pseudo_D".split(), summary)


if __name__ == "__main__":
    mode, dl, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    {"gate": gate, "score": score}[mode](dl, out)
