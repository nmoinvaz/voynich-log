"""T1644: the recount again under T1633's unstated conventions. usage: t1644_conv.py DL OUT

Written after the counts in results/t1644/counts.json were committed and the T1633 code was read.
"""
import json
import os
import random
import statistics
import subprocess
import sys

import t1644_recount as base

SHUFFLES = 10000
EPS = 1e-12


def d_row(text, total):
    """D per class from summed rightwardness per type."""
    out = []
    for pairs in text.pairs:
        num = den = 0
        for wx, wy, nx, ny in pairs:
            num += (total[text.vocab[wx]] / nx - total[text.vocab[wy]] / ny) * (nx + ny)
            den += nx + ny
        out.append(num / den)
    return out


def places_null(text):
    """Shuffle the places over fixed word slots."""
    rng = random.Random(1633)
    rows = []
    for _ in range(SHUFFLES):
        total = [0.0] * len(text.vocab)
        for words, pos in zip(text.mids, text.pos):
            places = pos[:]
            rng.shuffle(places)
            for w, r in zip(words, places):
                if w >= 0:
                    total[w] += r
        rows.append(d_row(text, total))
    return rows


class Pool:
    def __init__(self, rows, keep=None):
        self.sd = [statistics.pstdev(column) for column in zip(*rows)]
        self.keep = range(len(self.sd)) if keep is None else keep
        self.null = sorted(map(self.q, rows))

    def q(self, row):
        return sum((row[i] / self.sd[i]) ** 2 for i in self.keep)

    def p(self, row):
        q = self.q(row)
        return (1 + sum(v >= q - EPS for v in self.null)) / (1 + len(self.null))

    def line(self):
        cut = lambda level: self.null[-int(level * (1 + len(self.null)))]
        return "mean %.2f, 95th percentile %.2f, 99th %.2f, max %.2f" % (
            statistics.fmean(self.null), cut(0.05), cut(0.01), self.null[-1])


def score_table(text, rows, title):
    pool = Pool(rows)
    obs = d_row(text, text.sums(text.mids))
    q = pool.q(obs)
    every = range(len(text.names))
    md = ["## " + title, "", "Q = %.2f, p = %.4f. Null Q: %s." % (q, pool.p(obs), pool.line()), "",
          "| Class | Twins | D | Null sd | z | Share of Q | p without it | Further right | Fewer strokes | "
          "Length-stratified |", "|---|---:|---:|---:|---:|---:|---:|---|---|---:|"]
    right_count = differ = 0
    for i, name in enumerate(text.names):
        x, y = name.split("/")
        right = x if obs[i] > 0 else y
        strokes = base.BAR_STROKES
        fewer = None if strokes[x] == strokes[y] else min((x, y), key=strokes.get)
        if fewer:
            differ += 1
            right_count += right == fewer
        z = obs[i] / pool.sd[i]
        md.append("| `%s` | %d | %+.4f | %.4f | %+.2f | %.1f%% | %.4f | `%s` | %s | %+.4f |" % (
            name, len(text.pairs[i]), obs[i], pool.sd[i], z, 100 * z * z / q,
            Pool(rows, [j for j in every if j != i]).p(obs), right, "`%s`" % fewer if fewer else "tie",
            text.stratified(text.pairs[i])))
    md += ["", "| Classes, not deciding | Count | Q | p |", "|---|---:|---:|---:|"]
    for label, inside in (("holding ch, sh, k, ckh or cth", True), ("holding none of them", False)):
        keep = [i for i, name in enumerate(text.names) if bool(set(name.split("/")) & base.BENCHED) == inside]
        part = Pool(rows, keep)
        md.append("| %s: %s | %d | %.2f | %.4f |" % (
            label, ", ".join("`%s`" % text.names[i] for i in keep), len(keep), part.q(obs), part.p(obs)))
    md += ["", "Form with fewer strokes further right: %d of %d classes that differ in stroke count."
           % (right_count, differ), ""]
    return md


class Control:
    def __init__(self, text):
        self.text = text
        self.families = []
        for pairs in text.pairs:
            family = {p[0] for p in pairs} - {p[1] for p in pairs}
            self.families.append({text.vocab[w] for w in family})

    def copy(self, seed, moves):
        """Shuffle each line, then plant every class in turn; a negative sign plants the reversed line."""
        rng = random.Random(seed)
        out = []
        for words in self.text.mids:
            mid = words[:]
            rng.shuffle(mid)
            for c, p, sign in moves:
                family = self.families[c]
                if sign < 0:
                    mid.reverse()
                movers = [i for i, w in enumerate(mid) if w in family]
                for i in reversed(movers):
                    move, pick = rng.random(), rng.random()
                    if move >= p:
                        continue
                    free = [j for j in range(i + 1, len(mid)) if mid[j] not in family]
                    if free:
                        j = free[int(pick * len(free))]
                        mid[i], mid[j] = mid[j], mid[i]
                if sign < 0:
                    mid.reverse()
            out.append(mid)
        return out

    def signs(self, arm, k):
        rng = random.Random("1633:sign:%s:%d" % (arm, k))
        return [rng.choice((-1, 1)) for _ in self.text.names]

    def achieved(self, ps):
        total = [0.0] * len(ps)
        for k in range(200):
            signs = self.signs("calibrate", k)
            moves = [(c, p, s) for c, (p, s) in enumerate(zip(ps, signs))]
            row = d_row(self.text, self.text.sums(self.copy("1633:calibrate:%d" % k, moves)))
            total = [t + s * d for t, s, d in zip(total, signs, row)]
        return [t / 200 for t in total]

    def calibrate(self, ps):
        means = self.achieved(ps)
        for _ in range(6):
            ps = [min(1.0, p * 0.03 / m) if m > 0 else 1.0 for p, m in zip(ps, means)]
            means = self.achieved(ps)
        return ps, means


def control_md(text, rows, solo):
    control = Control(text)
    pool = Pool(rows)
    ps, means = control.calibrate(solo)
    md = ["# T1633 control", "",
          "GC2a, %d classes, 10,000 within-line shuffles (seed 1633). Smallest reachable p 0.00010, bar .01. "
          "No observed D is computed." % len(text.names), "", "Null Q: %s." % pool.line(), ""]
    arms, signed, passes = [], {}, {}
    for label, seed_arm, moves_p, bar in (("planted", "planted", ps, "18 or more"),
                                          ("unplanted", "unplanted", None, "1 or fewer"),
                                          ("planted at T1619 p", "planted", solo, "not deciding")):
        qs = []
        passes[label] = 0
        total = [0.0] * len(ps)
        for k in range(20):
            signs = control.signs("planted", k)
            moves = [] if moves_p is None else [(c, p, s) for c, (p, s) in enumerate(zip(moves_p, signs))]
            row = d_row(text, text.sums(control.copy("1633:%s:%d" % (seed_arm, k), moves)))
            qs.append(pool.q(row))
            passes[label] += pool.p(row) < 0.01
            total = [t + s * d for t, s, d in zip(total, signs, row)]
        signed[label] = [t / 20 for t in total]
        arms.append("| %s | %d of 20 | %s | %.2f | %.2f | %.2f |" % (
            label, passes[label], bar, min(qs), statistics.median(qs), max(qs)))
    gate = passes["planted"] >= 18 and passes["unplanted"] <= 1
    md += ["**Gate: %s.**" % ("passes" if gate else "control-failed"), "",
           "| Arm | Copies with p below .01 | Bar | Lowest Q | Median Q | Highest Q |",
           "|---|---:|---|---:|---:|---:|", *arms, "",
           "Planted size per class. `Signed D` is the mean of the planted sign times D, target +.030.", "",
           "| Class | Null sd | Move p, T1619 | Move p, joint | Signed D, 200 calibration copies | "
           "Signed D, 20 planted copies |", "|---|---:|---:|---:|---:|---:|"]
    md += ["| `%s` | %.4f | %.4f | %.4f | %+.4f | %+.4f |" % (
        name, pool.sd[i], solo[i], ps[i], means[i], signed["planted"][i]) for i, name in enumerate(text.names)]
    return md


def write(path, md):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(md).rstrip() + "\n")


def main():
    base.below_normal()
    dl, out = sys.argv[1], sys.argv[2]
    with open("results/t442/t442b_tables.json", encoding="utf-8") as handle:
        table = json.load(handle)["GC"]
    logged = json.loads(subprocess.check_output(
        ["git", "show", "origin/runs/i1222-t1619:results/t1619/control.json"]))["classes"]
    md = ["# T1633 score", "", None, "",
          "For a class X/Y, D is mean rightwardness of X words minus Y words within twin pairs. z is D over its "
          "shuffle SD. Q is the sum of z squared.", ""]
    for name in base.FILES:
        text = base.Text(base.load(os.path.join(dl, "ivtff", name + "-n.txt"),
                                   table if name == "GC2a" else None))
        rows = places_null(text)
        md += score_table(text, rows, "GC2a (deciding)" if name == "GC2a" else "IT2a (exploratory, no control)")
        if name == "GC2a":
            pool = Pool(rows)
            p = pool.p(d_row(text, text.sums(text.mids)))
            md[2] = "Verdict: **%s**." % ("supported" if p < 0.01 else "refuted" if p > 0.05 else "mixed")
        print(name, "scored", flush=True)
        if name == "GC2a":
            write(os.path.join(out, "conv_control.md"), control_md(text, rows, [logged[c]["p"] for c in text.names]))
            print("control done", flush=True)
    write(os.path.join(out, "conv_score.md"), md)


if __name__ == "__main__":
    main()
