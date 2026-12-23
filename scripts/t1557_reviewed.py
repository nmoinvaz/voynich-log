"""T1557: the recount under the conventions read in T343's code, each unstated step also switched back to the plan's guess.
Usage: t1557_reviewed.py OUTDIR"""
import csv
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1557_recount import BOOT, DATA, GLYPH, REPS, SAMPLES, SEED, Test, position_sampler, sd, summarize  # noqa: E402

STEPS = {
    "ab_pages": "only pages whose header has $L=A or $L=B",
    "tag_join": "<~> and other tags are removed, which joins the words around them",
    "apostrophe": "apostrophes stay, so a word holding one is dropped",
    "bridge": "a line with no kept word leaves the sequence, so its neighbors pair",
    "locus_bounds": "paragraph bound: lower line has <%> or an @ locus, or upper line has <$>",
    "any_gap": "the post-gap word follows the first gap that has a kept word before it",
    "lower_index": "same-position takes the lower line's post-gap index in both lines",
    "fill_draw": "margin draws without replacement up to the pool size, then with replacement",
    "brace_delete": "letters inside {...} are deleted (off in T343's code)",
}
REVIEWED = dict.fromkeys(STEPS, True) | {"brace_delete": False}


def load(name, c):
    language, out, page, paragraph = {}, [], None, 0
    open_paragraph = False
    for raw in (DATA / name).read_text(encoding="utf-8").split("\n"):
        h = re.match(r"<(f[^.>]+)>\s.*\$L=([AB])", raw)
        if h:
            language[h[1]] = h[2]
            continue
        m = re.match(r"<([^.>]+)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        text = m[3]
        start, end = "<%>" in text or m[2] == "@", "<$>" in text
        if m[1] != page or "<%>" in text or not open_paragraph:
            paragraph += 1
        page, open_paragraph = m[1], not end
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".GAP.")
        if not c["tag_join"]:
            text = text.replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", "" if c["brace_delete"] else r"\1", text).replace(",", ".")
        if not c["apostrophe"]:
            text = text.replace("'", "")
        glyphs, gaps, gap = [], [], False
        for token in text.split("."):
            token = token.strip()
            if token == "GAP":
                gap = True
            elif re.fullmatch(r"[a-z]+", token):
                gaps.append(gap and bool(glyphs))
                glyphs.append(GLYPH.findall(token)[0])
                gap = False
        if c["any_gap"]:
            split = next((k for k, g in enumerate(gaps) if g), None)
        else:
            before_first = text.split("GAP")[0].split(".")
            before = sum(bool(re.fullmatch(r"[a-z]+", t.strip())) for t in before_first)
            split = before if "GAP" in text and 1 <= before < len(glyphs) else None
        if c["ab_pages"] and m[1] not in language:
            continue
        if c["bridge"] and not glyphs:
            continue
        out.append((m[1], paragraph, glyphs, split, start, end))
    return out


def adjacent(lines, c):
    for a, b in zip(lines, lines[1:]):
        if a[0] != b[0] or not a[2] or not b[2]:
            continue
        if (not b[4] and not a[5]) if c["locus_bounds"] else a[1] == b[1]:
            yield a, b


def margin_sampler(joined, post, fill):
    pool = {}
    for a, b in joined:
        pool.setdefault(a[0], []).append((a[0], a[2][0], b[2][0]))
    need = Counter(p[0] for p in post)

    def draw(rng):
        out = []
        for page, n in sorted(need.items()):
            have = pool[page]
            if fill:
                k = min(n, len(have))
                out += rng.sample(have, k) + [rng.choice(have) for _ in range(n - k)]
            else:
                out += rng.sample(have, n) if len(have) >= n else rng.choices(have, k=n)
        return out
    return draw


def position(joined, both, c):
    plain = [(a, b) for a, b in joined if a[3] is None and b[3] is None]
    index = [(a[0], b[3] if c["lower_index"] else a[3], b[3]) for a, b in both]
    unsplit = {}
    for a, b in plain:
        unsplit.setdefault(a[0], []).append((a, b))
    choices = []
    for page, i, j in index:
        have = [(page, a[2][i], b[2][j]) for a, b in unsplit.get(page, []) if len(a[2]) > i and len(b[2]) > j]
        if have:
            choices.append(have)
    return (lambda rng: [rng.choice(h) for h in choices]), len(choices)


def recount(name, c, reps):
    joined = list(adjacent(load(name, c), c))
    both = [(a, b) for a, b in joined if a[3] is not None and b[3] is not None]
    post = [(a[0], a[2][a[3]], b[2][b[3]]) for a, b in both]
    test = Test(post)
    out = {"pairs": len(post), "pages": len({p[0] for p in post}), "post": test.run(random.Random(SEED))}
    if reps:
        runs = [test.run(random.Random(SEED + 1 + r)) for r in range(reps)]
        out["post_se"] = {k: sd([r[k] for r in runs]) for k in ("z", "OE", "same_z")}
    draw_position, out["position_pairs"] = position(joined, both, c)
    for label, draw, wanted in (
            ("margin", margin_sampler(joined, post, c["fill_draw"]),
             (("z5", "z", 0.05), ("z50", "z", 0.5), ("OE50", "OE", 0.5), ("same_z50", "same_z", 0.5))),
            ("position", draw_position,
             (("z50", "z", 0.5), ("z95", "z", 0.95), ("OE50", "OE", 0.5), ("same_z50", "same_z", 0.5)))):
        rng = random.Random(f"{SEED} {label}")
        samples = [Test(draw(rng)).run(rng) for _ in range(SAMPLES)]
        out[label] = summarize(samples, wanted, random.Random(f"{SEED} boot {label}"))
    m5, m50, s95 = out["margin"]["z5"]["value"], out["margin"]["z50"]["value"], out["position"]["z95"]["value"]
    out["control_pass"] = m50 >= 3 and m5 > s95
    z, oe, same_z = out["post"]["z"], out["post"]["OE"], out["post"]["same_z"]
    if not out["control_pass"]:
        out["call"] = "control-failed"
    elif z >= m5 and oe < 1 and same_z <= -2:
        out["call"] = "supported"
    elif z <= s95 and oe >= 0.9:
        out["call"] = "refuted"
    else:
        out["call"] = "undecided"
    return out


# (name, T343's printed value, group, key, deciding)
TARGETS = {
    "ZL3b-n.txt": [
        ("pairs", "452", "count", "pairs", "yes"), ("pages", "87", "count", "pages", "yes"),
        ("post MI z", "-1.33", "post", "z", "yes"), ("post O/E", "0.60", "post", "OE", "yes"),
        ("post same-glyph z", "-5.9", "post", "same_z", "yes"),
        ("margin 5th pct z", "2.49", "margin", "z5", "yes"), ("margin median z", "3.80", "margin", "z50", "yes"),
        ("margin median O/E", "0.24", "margin", "OE50", "yes"),
        ("margin median same-glyph z", "-8.0", "margin", "same_z50", "yes"),
        ("same-position median z", "0.67", "position", "z50", "yes"),
        ("same-position 95th pct z", "2.99", "position", "z95", "yes"),
        ("same-position median O/E", "1.07", "position", "OE50", "yes"),
        ("same-position median same-glyph z", "0.6", "position", "same_z50", "yes"),
    ],
    "IT2a-n.txt": [
        ("pairs", "465", "count", "pairs", "no"), ("pages", "90", "count", "pages", "no"),
        ("post MI z", "-2.74", "post", "z", "yes"), ("post O/E", "0.61", "post", "OE", "yes"),
        ("post same-glyph z", "-5.3", "post", "same_z", "yes"),
        ("margin 5th pct z", "3.46", "margin", "z5", "yes"), ("margin median z", "4.82", "margin", "z50", "yes"),
        ("margin median O/E", "0.24", "margin", "OE50", "no"),
        ("margin median same-glyph z", "-8.2", "margin", "same_z50", "no"),
        ("same-position median z", "0.57", "position", "z50", "yes"),
        ("same-position 95th pct z", "2.21", "position", "z95", "yes"),
        ("same-position median O/E", "0.98", "position", "OE50", "yes"),
        ("same-position median same-glyph z", "-0.1", "position", "same_z50", "no"),
    ],
}
GATES = {"ZL3b-n.txt": (False, "control-failed"), "IT2a-n.txt": (True, "undecided")}


def check(name, r):
    rows = []
    for label, target, group, key, deciding in TARGETS[name]:
        if group == "count":
            mine, tolerance = r[key], 0
        else:
            half = 0.5 * 10 ** -len(target.partition(".")[2])
            if group == "post":
                mine, se = r["post"][key], r["post_se"][key]
            else:
                mine, se = r[group][key]["value"], r[group][key]["se"]
            tolerance = 4 * math.hypot(se, se) + half
        ok = abs(float(target) - mine) <= tolerance
        rows.append([f"{name[:4]} {label}", target, f"{mine:.4f}" if group != "count" else mine,
                     f"{tolerance:.4f}" if tolerance else "exact", "yes" if ok else "no", deciding])
    for label, target, mine in (("control passes", GATES[name][0], r["control_pass"]),
                                ("call", GATES[name][1], r["call"])):
        rows.append([f"{name[:4]} {label}", target, mine, "exact", "yes" if target == mine else "no", "yes"])
    return rows


def brief(r):
    return [r["pairs"], r["pages"], f"{r['post']['z']:.2f}", f"{r['post']['OE']:.3f}", f"{r['post']['same_z']:.1f}",
            f"{r['margin']['z5']['value']:.2f}", f"{r['margin']['z50']['value']:.2f}",
            f"{r['position']['z50']['value']:.2f}", f"{r['position']['z95']['value']:.2f}",
            r["position_pairs"], r["call"]]


if __name__ == "__main__":
    out = Path(sys.argv[1])
    full, checks, effects = {}, [], []
    for name in TARGETS:
        base = full[f"{name[:4]} reviewed"] = recount(name, REVIEWED, REPS)
        checks += check(name, base)
        effects.append([name[:4], "none", "T343's conventions"] + brief(base))
        for step, text in STEPS.items():
            r = full[f"{name[:4]} {step} flipped"] = recount(name, REVIEWED | {step: not REVIEWED[step]}, 0)
            effects.append([name[:4], step, text] + brief(r))
        print(name, "done", flush=True)
    (out / "recount.json").write_text(json.dumps(full, indent=1, sort_keys=True) + "\n")
    for filename, header, rows in (
            ("checks.csv", ["name", "T343", "recount", "tolerance", "pass", "deciding"], checks),
            ("effects.csv", ["transcription", "step_flipped", "T343_convention", "pairs", "pages", "post_z",
                             "post_OE", "post_same_z", "margin_z5", "margin_z50", "position_z50",
                             "position_z95", "position_pairs", "call"], effects)):
        with open(out / filename, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            w.writerows(rows)
