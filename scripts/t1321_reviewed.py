"""Recount under the reviewed code's parse and null, with checks against the corrected reports and F391.

Usage: t1321_reviewed.py REPO IVTFF_DIR OUT_DIR
"""
import csv
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from_here = Path(__file__).parent
sys.path.append(str(from_here))
from t1321_recount import BATCHES, DRAWS, GLYPH, mean, pearson, sd  # noqa: E402

NAMES = ("ZL3b-n", "IT2a-n")
BASE = dict(currier_only=True, drop_unreadable=True, two_glyphs=True, wide_mid=True,
            smooth=0.5, joint_null=True, centre=True, comma=True, pick=1, herbal_only=False)


def read_lines(path, opt):
    lang, herbal, lines = {}, set(), []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if (page := re.match(r"<(f[^.>]+)>\s.*\$I=H", raw)):
            herbal.add(page[1])
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f[^.>]+)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or (opt["currier_only"] and m[1] not in lang):
            continue
        text = re.sub(r"\[([^\]]*)\]", lambda a: a[1].split(":")[min(opt["pick"], len(a[1].split(":"))) - 1], m[3])
        text = text.replace("<->", "." if opt["herbal_only"] and m[1] not in herbal else ".<GAP>.")
        starts, ends = "<%>" in text or m[2] == "@", "<$>" in text
        text = re.sub(r"<(?!GAP>)[^>]*>", "", text).replace("{", "").replace("}", "")
        text = text.replace(",", "." if opt["comma"] else "")
        words, before, gap = [], [], False
        for word in text.split("."):
            if word == "<GAP>":
                gap = True
                continue
            readable = re.fullmatch(r"[a-z]+", word)
            if readable or (word and not opt["drop_unreadable"]):
                before.append(gap and bool(words))
                words.append(tuple(GLYPH.findall(word)) if readable else None)
                gap = False
        if words:
            lines.append((words, before, starts, ends))
    return lines


def tokens(lines, side, opt):
    out = []
    for words, before, starts, ends in lines:
        last = len(words) - 1
        for j, w in enumerate(words):
            if w is None or len(w) < (2 if opt["two_glyphs"] else 1):
                continue
            if side == "end":
                ctx, glyph = w[:-1], w[-1]
                after = j < last and before[j + 1]
                pos = "gap" if after else "in" if j < last else None if ends else "line"
                narrow = j > 0 and not before[j]
            else:
                ctx, glyph = w[1:], w[0]
                pos = ("gap" if before[j] else "in") if j > 0 else None if starts else "line"
                narrow = j < last and not before[j + 1]
            if pos == "in" and not opt["wide_mid"] and not narrow:
                continue
            if pos:
                out.append((ctx, glyph, pos))
    return out


class Model:
    def __init__(self, toks, opt):
        self.opt = opt
        self.glyphs = sorted({g for _, g, _ in toks})
        by = defaultdict(lambda: {"in": [], "line": [], "gap": []})
        for ctx, g, pos in toks:
            by[ctx][pos].append(g)
        self.heads = {h: by[h] for h in sorted(by) if by[h]["in"]}
        self.n = {p: sum(len(v[p]) for v in self.heads.values()) for p in ("line", "gap")}
        a, size = opt["smooth"], len(self.glyphs)
        self.raw = {p: dict.fromkeys(self.glyphs, 0.0) for p in ("line", "gap")}
        self.base = {p: dict.fromkeys(self.glyphs, 0.0) for p in ("line", "gap")}
        self.cells = []
        for v in self.heads.values():
            inner, m = Counter(v["in"]), len(v["in"])
            pool = v["in"] + v["line"] + v["gap"]
            total = Counter(pool)
            k = {p: len(v[p]) for p in ("line", "gap")}
            share = {p: k[p] / (m + a * size) / self.n[p] for p in k}
            for p in k:
                if not k[p]:
                    continue
                here = Counter(v[p])
                for g in self.glyphs:
                    self.raw[p][g] += here[g] / self.n[p] - share[p] * (inner[g] + a)
                    self.base[p][g] -= share[p] * (total[g] + a)
            if k["line"] or k["gap"]:
                self.cells.append((v, pool, k, share))

    def batches(self, seed, count):
        """Null draws of the line and stem excess, shuffling positions within each rest of word."""
        rng = random.Random(seed)
        joint = self.opt["joint_null"]
        base = self.base
        if not joint:
            base = {p: dict.fromkeys(self.glyphs, 0.0) for p in ("line", "gap")}
            for v, _, k, share in self.cells:
                for p in ("line", "gap"):
                    if k[p]:
                        total = Counter(v["in"] + v[p])
                        for g in self.glyphs:
                            base[p][g] -= share[p] * (total[g] + self.opt["smooth"])
        out = []
        for _ in range(count):
            batch = []
            for _ in range(DRAWS):
                e = {p: dict(base[p]) for p in ("line", "gap")}
                for v, pool, k, share in self.cells:
                    if joint:
                        picked = rng.sample(pool, k["line"] + k["gap"])
                        for g in picked[:k["line"]]:
                            e["line"][g] += 1 / self.n["line"]
                        for g in picked[k["line"]:]:
                            e["gap"][g] += 1 / self.n["gap"]
                        for g in picked:
                            e["line"][g] += share["line"]
                            e["gap"][g] += share["gap"]
                    else:
                        for p in ("line", "gap"):
                            if k[p]:
                                for g in rng.sample(v["in"] + v[p], k[p]):
                                    e[p][g] += 1 / self.n[p] + share[p]
                batch.append(e)
            out.append(batch)
        return out


def run_side(lines, side, opt, seed, count=BATCHES):
    model = Model(tokens(lines, side, opt), opt)
    batches = model.batches(seed, count)
    every = [d for b in batches for d in b]
    res = {"n": model.n, "glyphs": model.glyphs, "raw": model.raw, "val": {}, "se": {}}
    centre = {}
    for p in ("line", "gap"):
        for g in model.glyphs:
            def stats(draws):
                xs = [d[p][g] for d in draws]
                m, s = mean(xs), sd(xs)
                diff = model.raw[p][g] - m
                return (diff if opt["centre"] else model.raw[p][g]), (diff / s if s > 1e-9 else 0.0)
            excess, z = stats(every)
            each = [stats(b) for b in batches]
            res["val"][p, g] = (excess, z)
            res["se"][p, g] = (sd([x for x, _ in each]), sd([x for _, x in each]))
            centre[p, g] = excess
    line = [model.raw["line"][g] for g in model.glyphs]
    r = pearson(line, [model.raw["gap"][g] for g in model.glyphs])

    def rep_z(draws):
        xs = [pearson(line, [d["gap"][g] for g in model.glyphs]) for d in draws]
        return (r - mean(xs)) / sd(xs)

    res["rep"] = (r, rep_z(every), sd([rep_z(b) for b in batches]))
    res["forms"] = [g for g in model.glyphs if res["val"]["line", g][1] >= 5 and res["val"]["line", g][0] >= 0.02]
    res["model"] = model
    return res


def pairing(model, lines, side, opt, a):
    mid = defaultdict(Counter)
    toks = tokens(lines, side, opt)
    for ctx, g, pos in toks:
        if pos == "in":
            mid[ctx][g] += 1

    def share(pos):
        acc, n = Counter(), 0
        for ctx, g, p in toks:
            if p != pos or g != a:
                continue
            total = sum(v for x, v in mid[ctx].items() if x != a)
            if total:
                n += 1
                for x, v in mid[ctx].items():
                    if x != a:
                        acc[x] += v / total
        return {x: acc[x] / max(n, 1) for x in model.glyphs if x != a}, n

    (line, kl), (inner, ki) = share("line"), share("in")
    return {x: line[x] - inner[x] for x in line}, kl, ki


def call(res):
    if not res["forms"]:
        return "refuted"
    return "supported" if min(res["val"]["gap", g][1] for g in res["forms"]) >= 3 else "undecided"


STEPS = (
    ("reviewed convention", {}, "all steps below as the reviewed code has them"),
    ("pages", {"currier_only": False}, "only pages with a Currier $L=A or B header; switched: all pages"),
    ("unreadable words", {"drop_unreadable": False},
     "a word with ?, @nnn; or an apostrophe is removed, so its neighbour becomes last; switched: it keeps its place"),
    ("short words", {"two_glyphs": False}, "words of one glyph (empty rest) are left out; switched: kept"),
    ("mid-line", {"wide_mid": False},
     "end side: mid-line is any non-last word not before a gap, first words and words after a gap included; switched: those out"),
    ("smoothing", {"smooth": 0.0}, "expected share uses add-0.5 counts over all final glyphs; switched: plain counts"),
    ("null shuffle", {"joint_null": False},
     "line-end, stem and mid-line words of one rest are shuffled together; switched: each position against mid-line only"),
    ("centering", {"centre": False}, "excess is observed minus the null mean; switched: observed only"),
    ("comma", {"comma": False}, "the uncertain space ',' splits words; switched: joins them"),
    ("alternate readings", {"pick": 2}, "[a:b] takes the first reading; switched: the second"),
    ("stem pages", {"herbal_only": True},
     "every <-> counts as a stem, on any page type; switched: only on $I=H herbal pages"),
)

OTHER_STEPS = (
    ("locus types", "all P loci are running text; labels, circle and radius text are out", "same in the blind pass"),
    ("paragraph edges", "end side drops the last word of a line with <$>; start side the first word of a line with <%> or locator @",
     "end side as in the blind pass"),
    ("glyph units", "cth ckh cph cfh ch sh, otherwise one EVA letter", "same in the blind pass"),
    ("stem word", "the word before <-> (a skipped unreadable word passes the gap on); a line's last word is never a stem word",
     "same in the blind pass apart from the carried gap"),
    ("null centre and sd", "500 draws, one seed; population sd", "sample sd would change z by 0.1%"),
    ("replication", "r of the two observed excess vectors, not centred, over all final glyphs; null from the stem draws",
     "see the gap vs line rows of checks.csv; not part of the verdict"),
    ("table rows", "the 12 glyphs with the largest absolute line-edge excess", "no effect on values"),
    ("pairing", "mean mid-line ending distribution of each word's rest without glyph a, line-edge minus mid-line a-words",
     "exploratory; counts and top three match only under this definition"),
    ("joint call", "no rule joins ZL and IT2a; F391 calls the pair undecided", "ZL undecided, IT2a supported"),
)


def sensitivity(data, out):
    with (out / "unstated.csv").open("w", newline="") as handle:
        w = csv.writer(handle, lineterminator="\n")
        w.writerow(["step", "reading", "transcription", "line tokens", "stem tokens", "m line excess", "m line z",
                    "m stem z", "y line excess", "forms", "call", "effect"])
        reference = {}
        for step, change, text in STEPS:
            opt = {**BASE, **change}
            for name in NAMES:
                res = run_side(read_lines(data / f"{name}.txt", opt), "end", opt, f"t1321u-{name}", 4)
                v = res["val"]
                got = (v["line", "m"][0], v["gap", "m"][1], call(res))
                ref = reference.setdefault(name, got)
                effect = (f"m line excess {got[0] - ref[0]:+.3f}, m stem z {got[1] - ref[1]:+.2f}"
                          + (f", call becomes {got[2]}" if got[2] != ref[2] else "")) if change else "reference"
                w.writerow([step, text, name, res["n"]["line"], res["n"]["gap"], f"{v['line', 'm'][0]:+.3f}",
                            f"{v['line', 'm'][1]:.1f}", f"{v['gap', 'm'][1]:.2f}", f"{v['line', 'y'][0]:+.3f}",
                            " ".join(res["forms"]), call(res), effect])
        for step, text, effect in OTHER_STEPS:
            w.writerow([step, text, "both", "", "", "", "", "", "", "", "", effect])


def main():
    repo, data, out = map(Path, sys.argv[1:4])
    sensitivity(data, out)
    results, calls, rows = {}, {}, []
    lines = {n: read_lines(data / f"{n}.txt", BASE) for n in NAMES}
    for name in NAMES:
        for side in ("end", "start"):
            results[name, side] = run_side(lines[name], side, BASE, f"t1321r-{name}-{side}")
        calls[name] = call(results[name, "end"])

    def add(name, t375, got, tol, deciding, where, digits=None):
        ok = str(t375) == str(got) if tol is None else abs(float(t375) - got) <= tol + 1e-9
        shown = got if digits is None else f"{got:.{digits}f}"
        rows.append([name, t375, shown, "exact" if tol is None else f"{tol:.5f}",
                     "yes" if deciding else "no", "pass" if ok else "FAIL", where])

    def half(text):
        return 0.5 * 10 ** -(len(text.split(".")[1]) if "." in text else 0)

    def number(name, text, got, se, deciding, where):
        add(name, text, got, 3 * se + half(text), deciding, where, 4)

    for name in NAMES:
        rel = f"results/t375/t375_{name}.corrected.md"
        side, form = None, None
        for i, line in enumerate((repo / rel).read_text().splitlines(), 1):
            where = f"{rel}:{i}"
            if m := re.match(r"### (End|Start) glyph \((\d+) line-edge tokens, (\d+) at stems; .* r ([+-][\d.]+), z ([\d.-]+)\)", line):
                side = m[1].lower()
                res = results[name, side]
                tag = f"{name} {side}"
                add(f"{tag} line-edge tokens", m[2], str(res["n"]["line"]), None, side == "end", where)
                add(f"{tag} stem tokens", m[3], str(res["n"]["gap"]), None, side == "end", where)
                number(f"{tag} gap vs line r", m[4], res["rep"][0], 0, False, where)
                number(f"{tag} gap vs line z", m[5], res["rep"][1], res["rep"][2], False, where)
            elif m := re.match(r"\| `(\w+)` \| (\S+) \| (\S+) \| (\S+) \| (\S+) \|", line):
                res, g = results[name, side], m[1]
                for p, label, x, z in (("line", "line", m[2], m[3]), ("gap", "stem", m[4], m[5])):
                    deciding = side == "end" and (
                        g == "m" or (p == "line" and g in "rloyg" and (name == "ZL3b-n" or g in "rloy"))
                        or (p == "gap" and name == "ZL3b-n" and g in "rdyn"))
                    if name == "IT2a-n" and side == "end" and g == "g":
                        deciding = p == "line"
                    number(f"{name} {side} {g} {label} excess", x, res["val"][p, g][0], res["se"][p, g][0], deciding, where)
                    z_decides = deciding or (name == "IT2a-n" and side == "end" and g == "y" and p == "gap")
                    number(f"{name} {side} {g} {label} z", z, res["val"][p, g][1], res["se"][p, g][1], z_decides, where)
            elif m := re.match(r"`(\w+)` at the line \w+ replaces .*line-edge (\d+) vs in-line (\d+) tokens\): (.*)", line):
                gaps, kl, ki = pairing(results[name, side]["model"], lines[name], side, BASE, m[1])
                tag = f"{name} {side} pairing {m[1]}"
                add(f"{tag} line-edge tokens", m[2], str(kl), None, False, where)
                add(f"{tag} in-line tokens", m[3], str(ki), None, False, where)
                top = sorted(gaps, key=lambda x: (-gaps[x], x))[:3]
                listed = re.findall(r"`(\w+)` ([+-][\d.]+)", m[4])
                add(f"{tag} top three", " ".join(g for g, _ in listed), " ".join(top), None, False, where)
                for g, value in listed:
                    number(f"{tag} {g}", value, gaps[g], 0, False, where)
            elif m := re.match(r"- Verdict: (\w+):", line):
                add(f"{name} call", m[1], calls[name], None, True, where)
        rows_forms = results[name, "end"]["forms"]
        add(f"{name} line-end forms", "m", " ".join(rows_forms), None, True, rel)

    f391 = "findings.csv:392"
    zl, it = results["ZL3b-n", "end"], results["IT2a-n", "end"]
    for g, x, z in (("m", "+0.142", "36.2"), ("r", "-0.118", "-16.8"), ("l", "-0.049", "-7.6"), ("o", "-0.021", "-6.7"),
                    ("y", "+0.018", "3.9"), ("g", "+0.016", "11.2"), ("d", "+0.011", "5.2"), ("n", "+0.011", "4.0")):
        deciding = g in "mrloyg"
        number(f"F391 ZL {g} line excess", x, zl["val"]["line", g][0], zl["se"]["line", g][0], deciding, f391)
        number(f"F391 ZL {g} line z", z, zl["val"]["line", g][1], zl["se"]["line", g][1], deciding, f391)
    for g, x, z in (("m", "+0.015", "2.6"), ("r", "-0.068", "-5.8"), ("d", "+0.036", "7.2"), ("y", "+0.031", "2.7")):
        number(f"F391 ZL {g} stem excess", x, zl["val"]["gap", g][0], zl["se"]["gap", g][0], True, f391)
        number(f"F391 ZL {g} stem z", z, zl["val"]["gap", g][1], zl["se"]["gap", g][1], True, f391)
    number("F391 ZL n stem excess", "+0.016", zl["val"]["gap", "n"][0], zl["se"]["gap", "n"][0], True, f391)
    number("F391 IT2a m line excess", "+0.152", it["val"]["line", "m"][0], it["se"]["line", "m"][0], True, f391)
    number("F391 IT2a m line z", "34", it["val"]["line", "m"][1], it["se"]["line", "m"][1], True, f391)
    number("F391 IT2a m stem z", "3.1", it["val"]["gap", "m"][1], it["se"]["gap", "m"][1], True, f391)
    number("F391 ZL y uncentred line excess", "+0.148", zl["raw"]["line"]["y"], 0, False, f391)
    joint = "undecided" if "undecided" in calls.values() else calls["ZL3b-n"]
    add("F391 joint call", "undecided", joint, None, True, f391)

    with (out / "checks.csv").open("w", newline="") as handle:
        w = csv.writer(handle, lineterminator="\n")
        w.writerow(["name", "T375", "recount", "tolerance", "deciding", "pass", "where"])
        w.writerows(rows)
    failed = [r for r in rows if r[5] == "FAIL"]
    print("checks", len(rows), "deciding", sum(r[4] == "yes" for r in rows), "failed", len(failed),
          "deciding failed", sum(r[4] == "yes" for r in failed))
    for r in failed:
        print(" FAIL", r)
    print("calls", calls)
    for name in NAMES:
        res = results[name, "end"]
        print(name, "forms", res["forms"], "m stem z %.3f se %.3f" % (res["val"]["gap", "m"][1], res["se"]["gap", "m"][1]),
              "y line %.4f z %.3f se %.3f" % (*res["val"]["line", "y"], res["se"]["line", "y"][1]))


if __name__ == "__main__":
    main()
