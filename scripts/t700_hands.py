"""T700: are STRUCTURE items 9 and 11 shared by every hand? Plan: results/t700/plan.md.

Usage: t700_hands.py REPO BIBLES SCRIPTS DL OUTDIR PHASE [READING [STATS]]
PHASE repro | calibrate | gate | score | greedy; READING ZL3b or IT2a; STATS a comma list of next,prime_plume,prime_loop,G,F.
"""
import collections
import json
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ARGS = sys.argv[:]
sys.argv = ARGS[:5]
import t668_hands as H  # noqa: E402
import t383_context as tc  # noqa: E402
import t619_plume as P619  # noqa: E402
import t434_load as T  # noqa: E402
import t434a_lookahead as A  # noqa: E402
import t434b_last_word_fill as B  # noqa: E402
sys.argv = ARGS

REPO, BIBLES, DL, OUT = (Path(ARGS[i]).resolve() for i in (1, 2, 4, 5))
READINGS = {"ZL3b": "ZL", "IT2a": "IT2a"}
GROUPS = ("1", "2", "3", "4", "5", "A-1")
STATS = ("next", "prime_plume", "prime_loop", "G", "F")
DRAWS, HITS, NPERM, SEED = 20, 16, 300, 700
PRIME_CLASS = {"prime_plume": "plume", "prime_loop": "loop"}
TC_LINES = tc.lines


def data_path(reading):
    return REPO / f"voynich_20261028/data/{reading}-n.txt"


def hand_map(reading):
    hdr = H.pos.study.roles.headers(data_path(reading))
    return {page: (v.get("H"), v.get("L")) for page, v in hdr.items()}


def in_group(hands, page, group):
    hand, lang = hands.get(page, (None, None))
    if hand is None or not hand.isdigit():
        return False
    if group == "pooled":
        return True
    if group == "A-1":
        return lang == "A" and hand != "1"
    return hand == group


# ---------- item 9a: T619's plume -> next word ----------

def t619_sample(reading, group):
    """T619's sample() on the group's lines, or on every line for the pooled reading."""
    hands = hand_map(reading)
    tc.lines = lambda path: [l for l in TC_LINES(path) if group == "pooled" or in_group(hands, l[1], group)]
    try:
        return P619.sample(data_path(reading))["single"]
    finally:
        tc.lines = TC_LINES


def next_score(strata, marks, following):
    try:
        return P619.score(strata["Frame + section + q"], marks, following)
    except ValueError:
        return None


def next_plant(sample, rate, rng):
    """T619's controls: shuffle within frame and section, then turn ch into sh before q at the given rate."""
    strata, original, following, _ = sample
    marks = original.copy()
    for idx in strata["Frame + section"]:
        pool = [marks[i] for i in idx]
        rng.shuffle(pool)
        for i, value in zip(idx, pool):
            marks[i] = value
    for i, q in enumerate(following):
        if q and not marks[i] and rng.random() < rate:
            marks[i] = 1
    return marks


def next_gap(sample, rate, draws=DRAWS):
    vals = [next_score(sample[0], next_plant(sample, rate, random.Random(SEED + d)), sample[2]).gap for d in range(draws)]
    return statistics.mean(vals)


# ---------- item 9b, 9c: T383a's priming ----------

def slot_tokens(reading, cls, group):
    hands = hand_map(reading)
    lines = [l for l in TC_LINES(data_path(reading)) if in_group(hands, l[1], group) or group == "pooled"]
    return tc.tokens(lines, tc.CLASSES[cls])


def measure_one(tokens, var, nperm, seed):
    keep, tc.VARS = tc.VARS, (var,)
    try:
        return tc.measure(tokens, random.Random(seed), nperm)["vars"][var]
    finally:
        tc.VARS = keep


def prime_plant(tokens, rate, rng):
    """Shuffle marks within (frame, page), then T383a's priming rule: copy the prior slot's mark at the given rate."""
    marks = [t["mark"] for t in tokens]
    for idx in tc.strata(tokens):
        pool = [marks[i] for i in idx]
        rng.shuffle(pool)
        for i, value in zip(idx, pool):
            marks[i] = value
    for i, t in enumerate(tokens):
        if t["prior"] is not None and rng.random() < rate:
            marks[i] = marks[t["prior"]]
    return [dict(t, mark=m) for t, m in zip(tokens, marks)]


def prime_oe(tokens, rate, draws=8):
    vals = []
    for d in range(draws):
        planted = prime_plant(tokens, rate, random.Random(SEED + d))
        vals.append(measure_one(planted, "prime", 60, SEED + d)["vals"]["after-marked"]["oe"])
    return statistics.mean(vals)


# ---------- item 11: T434a's G and T434b's F ----------

def streams():
    return {"Latin": T.bible_words(BIBLES, "Latin"), "Italian": T.bible_words(BIBLES, "Italian"),
            "German": T.bible_words(BIBLES, "German"), "Naibbe": T.naibbe_words(REPO), "Timm": T.timm_words(REPO)}


class Layout:
    """One reading's lines with the pour bars, which are computed on the whole reading and scored per group."""

    def __init__(self, reading):
        self.L = T.vlines(REPO, READINGS[reading])
        self.hands = hand_map(reading)
        self.pages = [l["page"] for l in self.L]
        self.words = [l["words"] for l in self.L]
        self.pairs = A.eligible(self.L)
        self.targets = B.targets(self.L)
        src = streams()
        self.greedy = {n: A.pour(self.L, s, random.Random(A.SEED + len(n)), "greedy") for n, s in src.items()}
        self.thr = {n: A.pour(self.L, src[n], random.Random(B.SEED + len(n)), "threshold") for n in ("Naibbe", "Timm")}
        self.fit = {n: B.fit_pour(self.L, src[n], random.Random(B.SEED + len(n))) for n in ("Naibbe", "Timm")}

    def pair_idx(self, group):
        return [i for i in self.pairs if group == "pooled" or in_group(self.hands, self.pages[i], group)]

    def target_idx(self, group):
        return [t for t in self.targets if group == "pooled" or in_group(self.hands, self.pages[t[0]], group)]

    def g_point(self, words, idx):
        beta = A.fit(A.page_mats(A.rows_from(words, self.pages, idx)))
        return beta[1] - beta[0]

    def f_point(self, words, tg):
        return -A.fit(A.page_mats(B.rows(words, self.pages, tg), cols=(1, 2)))[0]

    def g_bar(self, group):
        idx = self.pair_idx(group)
        return .5 * statistics.median(self.g_point(w, idx) for w in self.greedy.values())

    def f_bar(self, group):
        tg = self.target_idx(group)
        return statistics.mean(statistics.mean(self.f_point(w, tg) for w in pours.values()) for pours in (self.thr, self.fit))

    def own(self, group):
        """The group's lines and its own paragraph words, shuffled."""
        L = [l for l in self.L if group == "pooled" or in_group(self.hands, l["page"], group)]
        stream = [w for l in L if l["clean"] and l["ltype"] == "P0" for w in l["words"]]
        random.Random(SEED).shuffle(stream)
        return L, stream


def mix_pour(L, stream, seed, other, share, k=5):
    """T434a's threshold pour, with a share of the lines broken by another rule instead: T434a's greedy, or T434b's fit."""
    rng, coin = random.Random(seed), random.Random(seed + 1_000_003)
    mv = statistics.mean(len(w) for l in L for w in l["words"])
    ms = statistics.mean(len(w) for w in stream[:20000])
    f = (ms + 1) / (mv + 1)
    by = collections.defaultdict(list)
    for w, c in collections.Counter(stream).items():
        by[w[0]].append((w, c))
    out, j = [], 0
    for l in L:
        W = (T.width(l["words"]) + rng.uniform(0, mv + 1)) * f
        cur, ln = [], -1
        thr = rng.uniform(0, 2 * (ms + 1))
        mode = other if coin.random() < share else "threshold"
        while True:
            w = stream[j % len(stream)]
            if mode == "threshold":
                if cur and W - ln < thr:
                    break
            elif cur and ln + 1 + len(w) > W:
                if mode == "greedy":
                    break
                room = W - ln - 1
                pool = by[w[0]]
                fits = [x for x in rng.choices([x for x, _ in pool], [c for _, c in pool], k=k) if len(x) <= room]
                if not fits:
                    break
                w = max(fits, key=len)
                cur.append(w)
                ln += 1 + len(w)
                j += 1
                continue
            cur.append(w)
            ln += 1 + len(w)
            j += 1
        out.append(cur)
    return out


def g_on(L, words):
    pages = [l["page"] for l in L]
    return A.rows_from(words, pages, A.eligible(L))


def f_on(L, words):
    return B.rows(words, [l["page"] for l in L], B.targets(L))


def mean_stat(lay, stat, other, share, draws=DRAWS, k=5):
    L, stream = lay.own("pooled")
    vals = []
    for d in range(draws):
        w = mix_pour(L, stream, SEED + d, other, share, k)
        if stat == "G":
            beta = A.fit(A.page_mats(g_on(L, w)))
            vals.append(beta[1] - beta[0])
        else:
            vals.append(-A.fit(A.page_mats(f_on(L, w), cols=(1, 2)))[0])
    return statistics.mean(vals)


# ---------- phases ----------

def observed(stat, reading, group, lay=None):
    """The statistic on the real text, with its own null, threshold and positive call."""
    if stat == "next":
        sample = t619_sample(reading, group)
        e = next_score(sample[0], sample[1], sample[2])
        if e is None:
            return dict(n=0, value=None, z=None, positive=False)
        return dict(n=e.slots, value=100 * e.gap, z=e.z, bar=300 * e.sd, positive=e.z >= 3)
    if stat == "next_t383":
        v = measure_one(slot_tokens(reading, "plume", group), "next", NPERM, 383)
        return dict(n=v["n"], value=None, z=v["z"], positive=v["z"] >= tc.ZBAR)
    if stat in PRIME_CLASS:
        v = measure_one(slot_tokens(reading, PRIME_CLASS[stat], group), "prime", NPERM, 383)
        am = v["vals"].get("after-marked", {})
        return dict(n=v["n"], value=am.get("oe"), z=v["z"], positive=v["z"] >= tc.ZBAR)
    if stat == "G":
        idx = lay.pair_idx(group)
        s = A.gstat(A.rows_from(lay.words, lay.pages, idx), random.Random(A.SEED))
        bar = lay.g_bar(group)
        return dict(n=s["n"], value=s["G"], lo=s["lo"], hi=s["hi"], bar=bar, positive=s["hi"] < bar)
    tg = lay.target_idx(group)
    s = B.fstat(B.rows(lay.words, lay.pages, tg), random.Random(B.SEED))
    bar = lay.f_bar(group)
    return dict(n=s["n"], value=s["F"], lo=s["lo"], hi=s["hi"], bar=bar, positive=s["lo"] > bar)


def repro():
    out = {}
    for reading in READINGS:
        sample = t619_sample(reading, "pooled")
        frame = next_score(dict(sample[0], **{"Frame + section + q": sample[0]["Frame + section"]}), sample[1], sample[2])
        adj = next_score(sample[0], sample[1], sample[2])
        lines = TC_LINES(data_path(reading))
        plume = tc.tokens(lines, tc.CLASSES["plume"])
        row = dict(t619_adjusted_gap=100 * adj.gap, t619_adjusted_z=adj.z, t619_frame_section_gap=100 * frame.gap,
                   t383_next_z=measure_one(plume, "next", NPERM, 383)["z"])
        for stat, cls in PRIME_CLASS.items():
            v = measure_one(tc.tokens(lines, tc.CLASSES[cls]), "prime", NPERM, 383)
            row[stat] = dict(z=v["z"], oe=v["vals"]["after-marked"]["oe"])
        lay = Layout(reading)
        row["G"] = lay.g_point(lay.words, lay.pairs)
        row["G_bar"] = lay.g_bar("pooled")
        row["F"] = lay.f_point(lay.words, lay.targets)
        row["F_bar"] = lay.f_bar("pooled")
        out[reading] = row
        print(reading, json.dumps(row), flush=True)
    (OUT / "repro.json").write_text(json.dumps(out, indent=1))


def bisect(fn, target, lo=0., hi=1., steps=9):
    """Smallest-error rate for an increasing fn."""
    for _ in range(steps):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fn(mid) < target else (lo, mid)
    return (lo + hi) / 2


def calibrate():
    """Plant rates from pooled ZL only: half (decides) and full (beside)."""
    rep = json.loads((OUT / "repro.json").read_text())["ZL3b"]
    out = {}
    sample = t619_sample("ZL3b", "pooled")
    for size, frac in (("half", .5), ("full", 1.)):
        target = frac * rep["t619_adjusted_gap"] / 100
        r = bisect(lambda x: next_gap(sample, x, 8), target)
        out.setdefault("next", {})[size] = dict(rate=r, target=100 * target, attained=100 * next_gap(sample, r))
    print(json.dumps(out["next"]), flush=True)
    for stat, cls in PRIME_CLASS.items():
        tokens = slot_tokens("ZL3b", cls, "pooled")
        for size, frac in (("half", .5), ("full", 1.)):
            target = 1 + frac * (rep[stat]["oe"] - 1)
            r = bisect(lambda x: prime_oe(tokens, x, 5), target, 0., .5, 7)
            out.setdefault(stat, {})[size] = dict(rate=r, target=target, attained=prime_oe(tokens, r))
        print(stat, json.dumps(out[stat]), flush=True)
    lay = Layout("ZL3b")
    base = mean_stat(lay, "G", "greedy", 0.)
    greedy = mean_stat(lay, "G", "greedy", 1.)
    target = (rep["G_bar"] * 2 + rep["G"]) / 2
    r = bisect(lambda x: mean_stat(lay, "G", "greedy", x, 8), target)
    out["G"] = dict(half=dict(other="greedy", share=r, target=target, attained=mean_stat(lay, "G", "greedy", r)),
                    full=dict(other="greedy", share=0., target=rep["G"], attained=base), greedy_level=greedy)
    print("G", json.dumps(out["G"]), flush=True)
    base = mean_stat(lay, "F", "fit", 0.)
    target = base + (rep["F"] - base) / 2
    k = 5 if mean_stat(lay, "F", "fit", 1.) >= target else 20
    r = bisect(lambda x: mean_stat(lay, "F", "fit", x, 8, k), target)
    out["F"] = dict(half=dict(other="fit", share=r, k=k, target=target, attained=mean_stat(lay, "F", "fit", r, k=k)),
                    full=dict(other="fit", share=1., k=5, target=rep["F"], attained=mean_stat(lay, "F", "fit", 1.)),
                    threshold_level=base)
    print("F", json.dumps(out["F"]), flush=True)
    (OUT / "calibration.json").write_text(json.dumps(out, indent=1))


def gate_one(stat, reading, group, cal, lay):
    res = {}
    if stat == "next":
        sample = t619_sample(reading, group)
        res["n"] = len(sample[1])
        for name, rate in (("half", cal["half"]["rate"]), ("full", cal["full"]["rate"]), ("removed", 0.)):
            hits = 0
            for d in range(DRAWS):
                e = next_score(sample[0], next_plant(sample, rate, random.Random(SEED + d)), sample[2]) if sample[1] else None
                hits += e is not None and e.z >= 3
            res[name] = hits
    elif stat in PRIME_CLASS:
        tokens = slot_tokens(reading, PRIME_CLASS[stat], group)
        res["n"] = len(tokens)
        for name, rate in (("half", cal["half"]["rate"]), ("full", cal["full"]["rate"]), ("removed", 0.)):
            hits = 0
            for d in range(DRAWS):
                if not tc.strata(tokens):
                    continue
                planted = prime_plant(tokens, rate, random.Random(SEED + d))
                hits += measure_one(planted, "prime", NPERM, SEED + d)["z"] >= tc.ZBAR
            res[name] = hits
    else:
        L, stream = lay.own(group)
        on, stat_fn = (g_on, A.gstat) if stat == "G" else (f_on, B.fstat)
        res["n"] = len(on(L, [l["words"] for l in L]))
        res["bar"] = lay.g_bar(group) if stat == "G" else lay.f_bar(group)
        specs = [("half", cal["half"]), ("full", cal["full"]),
                 ("removed", dict(other="greedy", share=1.) if stat == "G" else dict(other="fit", share=0.))]
        for name, spec in specs:
            hits = 0
            for d in range(DRAWS):
                w = mix_pour(L, stream, SEED + d, spec["other"], spec["share"], spec.get("k", 5))
                s = stat_fn(on(L, w), random.Random(SEED + d))
                hits += s["hi"] < res["bar"] if stat == "G" else s["lo"] > res["bar"]
            res[name] = hits
        if stat == "G":
            lookahead = 0
            for d in range(DRAWS):
                w = mix_pour(L, stream, SEED + d, "greedy", 1.)
                lookahead += A.gstat(g_on(L, w), random.Random(SEED + d))["lo"] > 0
            res["greedy_lo_above_0"] = lookahead
    res["testable"] = res["half"] >= HITS
    return res


def groups_present(reading):
    hands = hand_map(reading)
    L = T.vlines(REPO, READINGS[reading])
    count = {g: sum(l["ltype"] == "P0" and in_group(hands, l["page"], g) for l in L) for g in GROUPS}
    return count


def run(phase, reading, stats):
    lay = Layout(reading) if {"G", "F"} & set(stats) else None
    lines = groups_present(reading)
    cal = json.loads((OUT / "calibration.json").read_text())
    if phase == "score" and stats == STATS:
        stats = (*STATS, "next_t383")
    for stat in stats:
        rows = {}
        for group in GROUPS:
            if lines[group] < 50:
                rows[group] = dict(lines=lines[group], testable=False, skipped=True)
                continue
            if phase == "gate":
                rows[group] = dict(lines=lines[group], **gate_one(stat, reading, group, cal.get(stat), lay))
            else:
                testable = (None if stat == "next_t383" else
                            json.loads((OUT / f"gate_{reading}_{stat}.json").read_text())[group]["testable"])
                rows[group] = dict(lines=lines[group], testable=testable, **observed(stat, reading, group, lay))
            print(reading, stat, group, json.dumps(rows[group]), flush=True)
        (OUT / f"{phase}_{reading}_{stat}.json").write_text(json.dumps(rows, indent=1))


def greedy_f():
    """Exploratory: F of the five greedy pours per hand, beside the observed F."""
    out = {}
    for reading in READINGS:
        lay = Layout(reading)
        for group in ("pooled", "1", "2", "3"):
            tg = lay.target_idx(group)
            out.setdefault(reading, {})[group] = dict(observed=lay.f_point(lay.words, tg),
                                                      **{n: lay.f_point(w, tg) for n, w in lay.greedy.items()})
    (OUT / "explore_greedy_f.json").write_text(json.dumps(out, indent=1))


def fixture():
    hands = {"a": ("1", "A"), "b": ("5", "A"), "c": (None, "B"), "d": ("2", "B")}
    got = {g: [p for p in hands if in_group(hands, p, g)] for g in ("1", "2", "A-1", "pooled")}
    if got != {"1": ["a"], "2": ["d"], "A-1": ["b"], "pooled": ["a", "b", "d"]}:
        raise ValueError(f"hand grouping differs: {got}")
    if "f115r" in hand_map("ZL3b") and in_group(hand_map("ZL3b"), "f115r", "pooled"):
        raise ValueError("f115r must be left out")
    L = T.vlines(REPO, "ZL")[:200]
    stream = [w for l in L for w in l["words"]]
    for share, mode in ((0., "threshold"), (1., "greedy")):
        if mix_pour(L, stream, 5, "greedy", share) != A.pour(L, stream, random.Random(5), mode):
            raise ValueError(f"mix pour differs from T434a's {mode} pour")
    if mix_pour(L, stream, 5, "fit", 1.) == mix_pour(L, stream, 5, "fit", 0.):
        raise ValueError("fit share has no effect")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fixture()
    phase = ARGS[6]
    if phase == "repro":
        repro()
    elif phase == "greedy":
        greedy_f()
    elif phase == "calibrate":
        calibrate()
    else:
        run(phase, ARGS[7], ARGS[8].split(",") if len(ARGS) > 8 else STATS)
