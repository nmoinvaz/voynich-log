"""Compare the T1451 census with T1017's, row by row. usage: t1451_compare.py"""
import ast
import csv
import hashlib
import re
import subprocess
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/t1451"
THEIRS = ROOT / "results/t1017"
MARKS = ("<->", "<~>", ",", "<$>")
COLS = ("arrow", "tilde", "comma", "para_end")
SHORT = dict(zip(("<->", "<~>", "comma", "<$>"), MARKS))
CELLS = ("ZL3b_A", "ZL3b_B", "IT2a_A", "IT2a_B")

# rulings on my own rows that do not hold
DROP_SCRIPT = {"t815_gate": "decoding work, outside by both plans; t815_gate.py:38-56 serves the T815 decipherment"}
DROP_CONFIG = {
    ("t957_examples", "option comma"): "parameter no caller changes; t957_examples.py:9,29",
    ("t960_recount", "option gap join"): "no convention sets gap; t960_recount.py:10-13,43",
    ("t960_recount", "option no comma split"): "both conventions set tok_split '.,'; t960_recount.py:10-13",
}
DROP_MARK = {("t855_recount", "option comma_keep", ","): "the fused field fails the a-z test; t855_recount.py:28-30"}

# frame or convention not fixed by the filed text; T1017's choice is adopted
# t451: T866 calls it on Lz (t866_gate.py:156-157); its own main reads Lp, Lf, Ls (t451_label_names.py:22,166-169)
ZERO = {"t451_label_names"}
# t760: the line is split into all words before the first is picked (t760_heads.py:33-35)
MOVES = {"t760_heads": "<~>"}

# where a range script runs a shared parser
CALL = {
    "chant_match": "t883_early.py:18,82-99 runs t043_tallies.py:31",
    "fold": "t926_probe.py:148-149",
    "repeat_screen": "t883_early.py:14,99",
    "t072_uncertain": "t883_early.py:14,99",
    "t086_087_line_shape": "t883_early.py:15,99",
    "t088_labels": "t883_early.py:15,99",
    "t127_129_092": "t883_early.py:15,99",
    "t201_205": "t883_early.py:16,99",
    "t338_339": "t821_small.sh:18; t883_early.py:16,99",
    "t414_load": "t972_run.sh:13 runs t414_p12.py:8",
    "t418c_short_line_end": "t802_audit.py:197",
    "t434_load": "t802_audit.py:185; t883_later.py:57",
    "t621_forms": "t883_early.py:17,99",
    "t729_marks": "t821_small.sh:21",
    "t732_transfer": "t821_small.sh:27",
    "t742_pairs": "t811_mapcheck.py:16,68-83",
    "t762_rerun": "t883_later.py:74",
    "t793_gaps": "t866_gate.py:106-108",
}

RULING = {
    "t093_094_145_146_148": "T1017 right: a shared reader I left out; t904_core.py:29-38 runs label_words",
    "t726_labels": "T1017 right: a shared reader I left out; t726_labels.py:35-42",
    "t788_forms": "T1017 right: a shared reader I left out; t930_forms.py:88 runs load",
    "t802_audit": "T1017 right: a range reader I missed; t802_audit.py:136-139",
    "t895_lags": "T1017 right: an option reader I missed; t895_lags.py:18-25",
    "t968_compare": "T1017 right: a range reader I missed; t968_compare.py:225-229",
    "t815_gate": "T1017 right: decoding work",
    "t914_recount": "open: T1017 drops it as first glyph only but counts t760_heads (first word only); t914_recount.py:32-50",
    "t763_units": "T1017 right on the second path; t763_units.py:122-125",
    "t807_findings": "T1017 right on the second path; t807_findings.py:57-61",
    "t808_order": "T1017 right on the second path; t808_order.py:141-143",
    "t857_recount": "T1017 right on the V3 path; t857_recount.py:37",
    "t855_recount": "T1017 right: comma_keep fuses then discards the field; t855_recount.py:28-30",
    "t957_examples": "T1017 right: comma=False is never passed; t957_examples.py:9,29",
    "t960_recount": "T1017 right: the other values are never set; t960_recount.py:10-13",
}


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def write(name, header, body):
    with (OUT / name).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(body)


def mine():
    """script -> list of rows, after the rulings above"""
    net = defaultdict(int)
    for r in rows(OUT / "cells_marks.csv"):
        net[r["script"], r["config"], SHORT[r["mark"]], r["cell"]] += int(r["net"])
    out = defaultdict(list)
    for r in rows(OUT / "census.csv") + rows(OUT / "census_post.csv"):
        name, config = r["script"].split("#")[0], r["config"]
        if r["script"] == "t857_recount#V3":
            config = "option V3"
        if name in DROP_SCRIPT or (name, config) in DROP_CONFIG:
            continue
        cls = {m: r[c] for m, c in zip(MARKS, COLS)}
        for m in MARKS:
            if (name, config, m) in DROP_MARK:
                cls[m] = "drop"
        nz = {m: any(net[r["script"], r["config"], m, c] for c in CELLS) for m in MARKS if cls[m] == "join"}
        # joint split; a mark-level zero everywhere can still move tokens together
        joint = bool(int(r["nonzero"])) and "join" in cls.values()
        if (name, config) == ("t855_recount", "option comma_keep"):
            joint = any(nz.values())
        if name in ZERO:
            nz, joint = {}, False
        if name in MOVES:
            nz[MOVES[name]] = joint = True
        out[name].append(dict(config=config, cls=cls, nz=nz, nonzero=joint, later=r["snapshot"] == "later",
                              shared=r["origin"] == "shared", cite=r["cite"],
                              option=config.startswith(("option", "path"))))
    return out


def theirs():
    by = defaultdict(dict)
    for r in rows(THEIRS / "census.csv"):
        name = r["script"].removesuffix(".py")
        key = (r["file:line"], r["path"])
        row = by[name].setdefault(key, dict(config=r["path"], cls={}, nz={}, nonzero=False,
                                            later=r["snapshot"] == "later", shared=r["snapshot"] == "shared",
                                            cite=r["file:line"], option=r["role"] == "option"))
        row["cls"][r["mark"]] = r["treatment"]
        if r["treatment"] == "join":
            row["nz"][r["mark"]] = any(int(r[c.replace("_", "-")]) for c in CELLS)
    for r in rows(THEIRS / "combined.csv"):
        name = r["script"].removesuffix(".py")
        by[name][r["file:line"], r["path"]]["nonzero"] = any(int(r[c.replace("_", "-")]) for c in CELLS)
    return {n: list(v.values()) for n, v in by.items()}


def join(data, name, marks):
    return any(r["cls"][m] == "join" for r in data[name] for m in marks)


def counts(data, chosen, keep=lambda r: True):
    sub = {n: [r for r in v if chosen(r) and keep(r)] for n, v in data.items()}
    sub = {n: v for n, v in sub.items() if v}
    return [len(sub),
            sum(join(sub, n, MARKS) for n in sub),
            sum(join(sub, n, MARKS[:3]) for n in sub),
            sum(join(sub, n, MARKS[:2]) for n in sub),
            sum(join(sub, n, MARKS[2:3]) for n in sub),
            sum(any(r["nonzero"] for r in sub[n]) for n in sub)]


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True).stdout


def t974_table():
    tree = ast.parse(git("show", "27b5db70:scripts/t974_zipfshape.py"))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "parse")
    ns = {"re": re}
    exec(compile(ast.Module([node], []), "t974", "exec"), ns)
    out = {}
    for name in ("ZL3b", "IT2a"):
        head = {}
        tot = {L: dict(accepted=0, arrow=0, tilde=0, combined=0, positions=0) for L in "AB"}
        for line in (ROOT / f"dl/ivtff/{name}-n.txt").read_text(encoding="latin-1").split("\n"):
            h = re.match(r"<(f\w+)>\s", line)
            if h:
                head[h[1]] = line
                continue
            m = re.match(r"<(f\w+)\.[^>]*>", line)
            if not m or m[1] not in head:
                continue

            def words(text):
                got = ns["parse"](head[m[1]] + "\n" + text)
                return next(((L, got[L][0]) for L in "AB" if got[L]), (None, []))

            lang = re.search(r"\$L=([AB])", head[m[1]])
            if not lang:
                continue
            L = lang[1]
            base = words(line)[1]
            split = {k: words(line.replace("<->", "<->" if k == "tilde" else ".")
                              .replace("<~>", "<~>" if k == "arrow" else "."))[1]
                     for k in ("arrow", "tilde", "combined")}
            t = tot[L]
            t["accepted"] += len(base)
            for k, v in split.items():
                t[k] += len(v) - len(base)
            new = split["combined"]
            if new != base:
                t["positions"] += sum(i >= len(base) or i >= len(new) or base[i] != new[i]
                                      for i in range(max(len(base), len(new))))
        for L in "AB":
            out[f"{name} {L}"] = tot[L]
    return out


def mark_counts():
    out = {m: [0] * 4 for m in MARKS}
    ends = terminal = 0
    for j, name in enumerate(("ZL3b", "IT2a")):
        lang = {}
        for line in (ROOT / f"dl/ivtff/{name}-n.txt").read_text(encoding="latin-1").splitlines():
            h = re.match(r"<(f\w+)>\s*<!(.*)>", line)
            if h:
                found = re.search(r"\$L=(\S)", h[2])
                lang[h[1]] = found and found[1]
            m = re.match(r"<(f\w+)\.[^>]+>\s*(.*)", line)
            if not m:
                continue
            body = re.sub(r"<!.*?>", "", m[2])
            ends += body.count("<$>")
            terminal += body.rstrip().endswith("<$>")
            if lang.get(m[1]) in ("A", "B"):
                for k in MARKS:
                    out[k][2 * j + "AB".index(lang[m[1]])] += body.count(k)
    return out, ends, terminal


def main():
    a, b = mine(), theirs()
    body = []
    for name in sorted(set(a) | set(b) | set(DROP_SCRIPT)):
        for i, mark in enumerate(MARKS):
            cols, state = [], []
            for data in (b, a):
                got = data.get(name, [])
                cols.append("+".join(sorted({r["cls"][mark] for r in got})) or "absent")
                state.append((bool(got), any(r["cls"][mark] == "join" for r in got)))
            blind = sorted({r[COLS[i]] for r in rows(OUT / "census.csv") if r["script"].split("#")[0] == name})
            same = state[0] == state[1]
            was = bool(blind)
            changed = was != state[1][0] or ("join" in blind) != state[1][1]
            ruling = ""
            if not same or changed:
                ruling = RULING.get(name, "")
                if not ruling and name in CALL:
                    ruling = f"mine right: a shared parser a range script runs ({CALL[name]}); T1017 omits it"
                if not ruling:
                    ruling = "UNRULED"
            cite = sorted({r["cite"] for r in a.get(name, []) + b.get(name, [])})
            body.append([name, mark, cols[0], "+".join(blind) or "absent", cols[1], int(same), "; ".join(cite), ruling])
    write("compare.csv", "script mark t1017 blind ruled agree cite ruling".split(), body)

    checks = []

    def check(table, row, column, claimed, got, basis="", cases=""):
        status = "not run" if got is None else "pass" if str(claimed) == str(got) else "fail"
        checks.append([table, row, column, claimed, "" if got is None else got, status, basis, cases])

    readers = "readers any_join drawing_or_comma drawing comma nonzero".split()
    claims = {"snapshot": [101, 100, 69, 60, 21, 62], "later": [4, 4, 1, 0, 1, 1], "full": [105, 104, 70, 60, 22, 63],
              "full options set aside": [104, 103, 50, 50, 1, 43], "range scripts only": [86, 85, 52, 42, 21, 50]}
    picks = {"snapshot": (lambda r: not r["later"],), "later": (lambda r: r["later"],), "full": (lambda r: True,),
             "full options set aside": (lambda r: True, lambda r: not r["option"]),
             "range scripts only": (lambda r: not r["shared"],)}
    measures = [(MARKS, False), (MARKS, False), (MARKS[:3], False), (MARKS[:2], False), (MARKS[2:3], False), (MARKS, True)]
    for row, claim in claims.items():
        got = counts(a, *picks[row])
        check_theirs = counts(b, *picks[row])
        assert check_theirs == claim, (row, check_theirs)

        def members(data, k):
            sub = {n: [r for r in v if all(p(r) for p in picks[row])] for n, v in data.items()}
            sub = {n: v for n, v in sub.items() if v}
            if k == 0:
                return set(sub)
            if k == 5:
                return {n for n, v in sub.items() if any(r["nonzero"] for r in v)}
            return {n for n in sub if join(sub, n, measures[k][0])}

        for k, column in enumerate(readers):
            x, y = members(a, k), members(b, k)
            cases = [f"+{n} ({a[n][0]['cite']})" for n in sorted(x - y)] + [f"-{n} ({b[n][0]['cite']})" for n in sorted(y - x)]
            check("readers", row, column, claim[k], got[k], "deciding" if row == "snapshot" else "",
                  "; ".join(cases) if claim[k] != got[k] else "")

    # floor for the verdict: T1017's own set plus only the omitted parsers a range script visibly runs
    floor = dict(b)
    floor.update({n: a[n] for n in CALL if n in a and n not in b})
    for k, (column, value) in enumerate(zip(readers, counts(floor, lambda r: not r["later"]))):
        check("readers", "snapshot, T1017 plus proven omissions", column, claims["snapshot"][k], value, "deciding floor")

    marks, ends, terminal = mark_counts()
    real = {"<->": [525, 219, 559, 218, 30, 28], "<~>": [0, 6, 0, 0, 60, 53], ",": [816, 1695, 0, 0, 22, 21],
            "<$>": [234, 479, 253, 491, 104, 0]}
    for m, claim in real.items():
        for k, c in enumerate(CELLS):
            check("real marks", m, c, claim[k], marks[m][k], "dl/ivtff")
        for column, value, pick in (
                ("joining scripts", claim[4], lambda d: {n for n in d if join(d, n, (m,))}),
                ("nonzero", claim[5], lambda d: {n for n in d if any(r["nz"].get(m) for r in d[n])})):
            x, y = pick(a), pick(b)
            cases = [f"+{n} ({a[n][0]['cite']})" for n in sorted(x - y)] + [f"-{n} ({b[n][0]['cite']})" for n in sorted(y - x)]
            check("real marks", m, column, value, len(x), "full range, ruled census",
                  "; ".join(cases) if value != len(x) else "")

    table = {"ZL3b A": [10672, 522, 0, 522, "4.89%", 1636], "ZL3b B": [22782, 214, 6, 220, "0.97%", 1005],
             "IT2a A": [10534, 547, 0, 547, "5.19%", 1834], "IT2a B": [22584, 213, 0, 213, "0.94%", 975]}
    got = t974_table()
    for cell, claim in table.items():
        g = got[cell]
        values = [g["accepted"], g["arrow"], g["tilde"], g["combined"], f"{100 * g['combined'] / g['accepted']:.2f}%",
                  g["positions"]]
        for column, c, v in zip("accepted net_arrow net_tilde combined share positions".split(), claim, values):
            check("T974", cell, column, c, v, "t974_zipfshape.py:33-42 parse per locus")

    paths = {(r["script"], r["file:line"], r["path"], r["method"]) for r in rows(THEIRS / "census.csv")}
    check("path checks", "fixture", "count", 121, sum(p[3] == "fixture" for p in paths), "T1017's own census")
    check("path checks", "cited source", "count", 24, sum(p[3] == "read" for p in paths), "T1017's own census")
    check("path checks", "total", "count", 145, len(paths), "T1017's own census")

    exposure = rows(THEIRS / "exposure.csv")
    seen, split = set(), []
    for column in ("nonzero", "option", "zero in A/B", "dollar only"):
        new = [r["finding"] for r in exposure if r[column] and r["finding"] not in seen]
        seen.update(new)
        split.append(len(new))
    for label, c, v in zip(("moves tokens", "options only", "zero net", "paragraph end only"), (48, 22, 2, 80), split):
        check("findings", label, "count", c, v, "T1017's own exposure.csv; consumer links not rebuilt")

    files = {rev: [p for p in git("ls-tree", "-r", "--name-only", rev, "scripts").split()
                   if (m := re.match(r"scripts/t(\d+)", p)) and 800 <= int(m[1]) <= 1007] for rev in ("27b5db70", "0c2b0cd8")}
    check("inventory", "snapshot", "files", 462, len(files["27b5db70"]), "git ls-tree 27b5db70")
    check("inventory", "added by 0c2b0cd8", "files", 12, len(set(files["0c2b0cd8"]) - set(files["27b5db70"])), "git ls-tree")
    check("marks", "all files", "paragraph ends", 1512, ends, "dl/ivtff")
    check("marks", "all files", "terminal ends", 1512, terminal, "dl/ivtff")
    for name, claim in (("ZL3b", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
                        ("IT2a", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5")):
        check("inputs", name, "sha256", claim, hashlib.sha256((ROOT / f"dl/ivtff/{name}-n.txt").read_bytes()).hexdigest())
    write("checks.csv", "table row column claimed recount status basis cases".split(), checks)

    print("unruled", sum(r[-1] == "UNRULED" for r in body))
    for r in checks:
        if r[5] != "pass":
            print(*r[:6])
    for n in sorted(set(a) & set(b)):
        x, y = any(r["nonzero"] for r in a[n]), any(r["nonzero"] for r in b[n])
        if x != y:
            print("nonzero differs", n, "mine", x, "theirs", y)
    for k, c in got.items():
        print(k, c)


main()
