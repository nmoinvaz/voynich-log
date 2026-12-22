"""T754. Does the junction (item 2) survive joining the doubtful spaces? Plan: results/t754/plan.md.

Usage: t754_join.py REPO BIBLES SCRIPTS DL OUTDIR repro|fixture|gate|gate_report|score|report [READING] [CHUNK] [--mutate=NAME]
  READING is ZL or GC2a; gate CHUNK 0 or 1 is copies 10*CHUNK .. 10*CHUNK+9 of 20
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t690_hands as H  # noqa: E402
import t734_joined as J  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
POS = [a for a in ARGS[6:] if not a.startswith("--")]
READINGS = ("ZL", "GC2a")
HALVES = ("mi_z", "same_z")
COPIES, NEED, LANGS = 20, 16, "AB"
DRAW = "\x01"


def check(ok, what):
    if not ok:
        raise ValueError(what)


def split(text):
    """Pieces and separators of a rendered line, drawing breaks kept apart from periods."""
    return re.split(r"[.,\x01]", text), re.findall(r"[.,\x01]", text)


def choose(marks, variant, rng):
    """Indices i (separator before piece i) joined under a variant."""
    possible = {i for i, s in enumerate(marks, 1) if s == ","}
    if variant == "all":
        return possible
    if variant == "random":
        eligible = [i for i, s in enumerate(marks, 1) if s != DRAW or MUTATE == "drawing"]
        return set(rng.sample(eligible, min(len(possible) + (MUTATE == "count"), len(eligible))))
    return set()


def parse(path, variant, rng=None):
    language, lines, counts = {}, [], Counter()
    for raw in path.read_text().splitlines():
        header = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if header:
            language[header[1]] = header[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in language:
            continue
        sec = language[m[1]]
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", DRAW)
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        pieces, marks = split(t)
        cuts = choose(marks, variant, rng)
        words = J.groups(pieces, cuts)
        counts[sec, "commas"] += marks.count(",")
        counts[sec, "cuts"] += len(cuts)
        counts[sec, "lines"] += bool(words)
        counts[sec, "words"] += len(words)
        if words:
            lines.append((sec, m[1], words, start, end))
    headers = J.prev.gc.iv.read(path)[0]
    return {s: J.base.Q.T.build(lines, s, headers) for s in LANGS}, counts


def sources(repo, dl, tmp):
    zl, _, gc = J.prev.paths(dl, tmp)
    return {"ZL": zl, "GC2a": gc}


def measure(sections, blocks):
    cell = lambda paras, L: {k: v for k, v in H.item2_cell(paras, L).items() if k != "pos"}  # noqa: E731
    full = {L: cell(sections[L], L) for L in LANGS}
    jack = [{L: cell([u for u in sections[L] if blocks[u["page"]] != b], L) for L in LANGS} for b in range(J.base.B)]
    return dict(full=full, jack=jack)


def pooled(entry, half):
    return sum(entry[L][half] for L in LANGS)/len(LANGS)


def contrast(a, b, half):
    """Joined b minus as-read a: change, paired jackknife SE, and the as-read and joined values."""
    d = pooled(b["full"], half)-pooled(a["full"], half)
    se = J.base.se(d, [pooled(y, half)-pooled(x, half) for x, y in zip(a["jack"], b["jack"], strict=True)])
    return dict(read=pooled(a["full"], half), joined=pooled(b["full"], half), change=d, se=se)


def shrink(c):
    return (c["change"] if MUTATE == "shrink" else abs(c["read"])-abs(c["joined"]))


def call(rows):
    """rows[reading][half] = contrast. Writing, readers' choice or mixed."""
    cells = [c for r in rows.values() for c in r.values()]
    within = (lambda c: abs(c["change"]) < c["se"]) if MUTATE == "edge" else (lambda c: abs(c["change"]) <= c["se"])
    if all(within(c) for c in cells):
        return "writing"
    if any(all(shrink(rows[r][h]) > 2*rows[r][h]["se"] for r in rows) for h in HALVES):
        return "readers' choice"
    return "mixed"


def fixture(fault):
    pieces, marks = split("a.b,c"+DRAW+"d,e")
    check(pieces == list("abcde") and marks == [".", ",", DRAW, ","], "line split")
    check(choose(marks, "all", None) == {2, 4} and choose(marks, "original", None) == set(), "variants")
    drawn, sizes = Counter(), set()
    for seed in range(200):
        pick = choose(marks, "random", Random(seed))
        sizes.add(len(pick))
        drawn.update(pick)
    check(sizes == {2} and 3 not in drawn and set(drawn) == {1, 2, 4}, "random placement")
    check(choose(marks, "random", Random(5)) == choose(marks, "random", Random(5)), "determinism")
    check(J.groups(["s", "h", "y", "?", "r", "ch"], {1, 2, 4}) == [("s", "h", "y"), ("ch",)], "chain join")
    entry = lambda v: dict(A={"mi_z": v, "same_z": -v}, B={"mi_z": 3*v, "same_z": -3*v})  # noqa: E731
    a = dict(full=entry(10), jack=[entry(10+i % 2) for i in range(J.base.B)])
    b = dict(full=entry(8), jack=[entry(8+i % 2) for i in range(J.base.B)])
    c = contrast(a, b, "mi_z")
    check(c["read"] == 20 and c["joined"] == 16 and c["change"] == -4 and abs(c["se"]) < 1e-12, "paired contrast")
    z = dict(change=1., se=1., read=10., joined=10.)
    one = {r: {h: dict(z) for h in HALVES} for r in READINGS}
    check(call(one) == "writing", "writing at one SE")
    two = {r: {"mi_z": dict(change=-2.5, se=1., read=10., joined=7.5), "same_z": dict(z)} for r in READINGS}
    check(call(two) == "readers' choice", "readers' choice")
    edge = {r: {"mi_z": dict(change=-2., se=1., read=10., joined=8.), "same_z": dict(z)} for r in READINGS}
    check(call(edge) == "mixed", "two SE is not more than two")
    grow = {r: {"mi_z": dict(change=3., se=1., read=10., joined=13.), "same_z": dict(z)} for r in READINGS}
    check(call(grow) == "mixed", "a rise is not a shrink")
    one["GC2a"]["mi_z"]["change"] = 1.01
    check(call(one) == "mixed", "over one SE is not writing")


def blocks_of(readings):
    return J.base.blocks(u["page"] for r in READINGS for L in LANGS for u in readings[r][L])


def run_repro(repo, dl, out):
    J.base.mx.setup(sys.argv[1], str(dl))
    rows, hdr = H.load(repo, "ZL3b")
    pp = H.pooled(rows, hdr)
    with TemporaryDirectory(dir=out) as folder:
        path = sources(repo, dl, Path(folder))
        checks = {}
        for r in READINGS:
            for variant in ("original", "all"):
                mine, counts = parse(path[r], variant)
                theirs, _ = J.parse_gc(path[r], None, variant)
                checks[f"{r} {variant} equals T734 parse"] = mine == theirs
        mine, counts = parse(path["ZL"], "original")
        checks["ZL as read equals T690 pooled"] = mine == pp
        logged = all(abs(H.item2_cell(pp[L], L)[k]-H.LOGGED_ZL[L][k]) < 1e-9 for L in LANGS for k in HALVES)
        checks["ZL item 2 equals T389 log"] = logged
        for r in READINGS:
            _, c = parse(path[r], "all")
            checks[f"{r} joins every comma"] = all(c[L, "cuts"] == c[L, "commas"] for L in LANGS)
            if r == "GC2a":
                checks["GC2a joins equal T734 (606 and 1610)"] = (c["A", "cuts"], c["B", "cuts"]) == (606, 1610)
            _, c = parse(path[r], "random", Random("754-count"))
            checks[f"{r} random cuts equal comma count"] = (
                sum(c[L, "cuts"] for L in LANGS) == sum(c[L, "commas"] for L in LANGS))
    (out / "repro.json").write_text(json.dumps(checks, indent=1))
    for k, v in checks.items():
        print(("ok   " if v else "FAIL ")+k, flush=True)
    check(all(checks.values()), "reproduction failed")


def run_gate(repo, dl, out, reading, chunk):
    J.base.mx.setup(sys.argv[1], str(dl))
    with TemporaryDirectory(dir=out) as folder:
        path = sources(repo, dl, Path(folder))
        sec = {r: parse(path[r], "original")[0] for r in READINGS}
        blocks = blocks_of(sec)
        base = sec[reading]
        read = measure(base, blocks)
        rows = []
        for c in range(10*chunk, 10*chunk+10):
            copy, n = parse(path[reading], "random", Random(f"754|{reading}|{c}"))
            got = measure(copy, blocks)
            rec = dict(copy=c+1, cuts=sum(n[L, "cuts"] for L in LANGS))
            for h in HALVES:
                x = contrast(read, got, h)
                rec[h] = dict(change=x["change"], se=x["se"], within=abs(x["change"]) <= x["se"])
            rows.append(rec)
            print(json.dumps(rec), flush=True)
    (out / f"gate_{reading}_{chunk}.json").write_text(json.dumps(dict(reading=reading, rows=rows), indent=1))


def run_gate_report(out):
    text = ["# T754 · Joining random gaps", "",
            "Each copy joins as many random gaps per line as the reading has doubtful spaces, never at a drawing break.", ""]
    ok = True
    for r in READINGS:
        rows = [x for c in (0, 1) for x in json.loads((out / f"gate_{r}_{c}.json").read_text())["rows"]]
        text += [f"## {r}", "", "| Copy | Joined | mi_z change | SE | Within | same_z change | SE | Within |", "|---|---|---|---|---|---|---|---|"]
        for x in rows:
            m, s = x["mi_z"], x["same_z"]
            text.append(f"| {x['copy']} | {x['cuts']} | {m['change']:+.3f} | {m['se']:.3f} | {'yes' if m['within'] else 'no'} | "
                        f"{s['change']:+.3f} | {s['se']:.3f} | {'yes' if s['within'] else 'no'} |")
        text.append("")
        for h in HALVES:
            n = sum(x[h]["within"] for x in rows)
            ok &= n >= NEED
            text.append(f"{r} {h}: {n}/{len(rows)} within 1 SE.")
        text.append("")
    text.append(f"Gate — {'pass' if ok else 'untestable'}.")
    (out / "gate.md").write_text("\n".join(text)+"\n")
    print("\n".join(text))


def run_score(repo, dl, out, reading):
    J.base.mx.setup(sys.argv[1], str(dl))
    with TemporaryDirectory(dir=out) as folder:
        path = sources(repo, dl, Path(folder))
        sec = {r: parse(path[r], "original")[0] for r in READINGS}
        blocks = blocks_of(sec)
        data = {}
        for variant in ("original", "all"):
            sections, counts = parse(path[reading], variant)
            data[variant] = dict(measure(sections, blocks), counts={f"{L} {k}": counts[L, k] for L in LANGS
                                                                    for k in ("commas", "cuts", "lines", "words")})
    (out / f"score_{reading}.json").write_text(json.dumps(data, indent=1))
    print(reading, "scored", flush=True)


def run_report(out):
    score = {r: json.loads((out / f"score_{r}.json").read_text()) for r in READINGS}
    gate = (out / "gate.md").read_text().strip().splitlines()[-1]
    rows = {r: {h: contrast(score[r]["original"], score[r]["all"], h) for h in HALVES} for r in READINGS}
    verdict = call(rows) if gate.startswith("Gate — pass") else "untestable"
    per = {r: {L: {h: dict(read=score[r]["original"]["full"][L][h], joined=score[r]["all"]["full"][L][h]) for h in HALVES} for L in LANGS}
           for r in READINGS}
    for r in READINGS:
        for L in LANGS:
            for h in HALVES:
                a, b = score[r]["original"], score[r]["all"]
                d = b["full"][L][h]-a["full"][L][h]
                se = J.base.se(d, [y[L][h]-x[L][h] for x, y in zip(a["jack"], b["jack"], strict=True)])
                per[r][L][h].update(change=d, se=se)
    t = ["# T754 · Tables", "", f"{gate} Call: **{verdict}**" + (" (descriptive only)." if verdict == "untestable" else "."), "",
         "## Pooled A and B (mean of the two z values)", "",
         "| Reading | Half | As read | Joined | Change | Paired SE | Change/SE | Shrink/SE |", "|---|---|---|---|---|---|---|---|"]
    for r in READINGS:
        for h in HALVES:
            c = rows[r][h]
            t.append(f"| {r} | {h} | {c['read']:+.3f} | {c['joined']:+.3f} | {c['change']:+.3f} | {c['se']:.3f} | "
                     f"{c['change']/c['se']:+.2f} | {shrink(c)/c['se']:+.2f} |")
    t += ["", "## By section", "", "| Reading | Section | Half | As read | Joined | Change | Paired SE | Change/SE |", "|---|---|---|---|---|---|---|---|"]
    for r in READINGS:
        for L in LANGS:
            for h in HALVES:
                c = per[r][L][h]
                t.append(f"| {r} | {L} | {h} | {c['read']:+.3f} | {c['joined']:+.3f} | {c['change']:+.3f} | {c['se']:.3f} | {c['change']/c['se']:+.2f} |")
    t += ["", "## Same-glyph observed over expected", "", "| Reading | Section | As read | Joined |", "|---|---|---|---|"]
    for r in READINGS:
        for L in LANGS:
            t.append(f"| {r} | {L} | {score[r]['original']['full'][L]['same_oe']:.4f} | {score[r]['all']['full'][L]['same_oe']:.4f} |")
    t += ["", "## Inventory", "", "| Reading | Variant | Section | Doubtful spaces | Joined | Lines | Words | Word pairs |", "|---|---|---|---|---|---|---|---|"]
    for r in READINGS:
        for v in ("original", "all"):
            for L in LANGS:
                n = score[r][v]["counts"]
                t.append(f"| {r} | {v} | {L} | {n[L+' commas']} | {n[L+' cuts']} | {n[L+' lines']} | {n[L+' words']} | {score[r][v]['full'][L]['n']} |")
    (out / "tables.md").write_text("\n".join(t)+"\n")
    (out / "verdict.json").write_text(json.dumps(dict(verdict=verdict, rows=rows), indent=1))
    print("\n".join(t))


if __name__ == "__main__":
    repo, dl, out = Path(ARGS[1]), Path(ARGS[4]), Path(ARGS[5])
    out.mkdir(parents=True, exist_ok=True)
    phase = ARGS[6]
    if phase == "fixture":
        fixture(MUTATE)
        print("fixture ok")
    elif phase == "repro":
        run_repro(repo, dl, out)
    elif phase == "gate":
        run_gate(repo, dl, out, POS[1], int(POS[2]))
    elif phase == "gate_report":
        run_gate_report(out)
    elif phase == "score":
        run_score(repo, dl, out, POS[1])
    elif phase == "report":
        run_report(out)
