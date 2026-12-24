"""T1751. Independent recount of T867 (short e and i runs at the end of a Currier B line).

Usage: t1751_recount.py fixture|gate|score DL_IVTFF OUTDIR [--set key=value ...]
Standard library only. Plan: results/t1751/plan.md.
"""
import hashlib
import json
import math
import re
import sys
from fractions import Fraction
from itertools import groupby
from pathlib import Path
from random import Random

FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
HEADER = re.compile(r"<(f\w+)>\s+<!(.*?)>")
LOCUS = re.compile(r"<(f\w+)\.\w+,[@+*=&~/!]P\w?>\s*(.*)")
OPT = {"glyphkey": 1, "midstart": 1, "langs": "all", "pageplacebo": "tested", "plantpool": "kept",
       "apostrophe": "drop", "comma": "split", "jackpages": "kept", "units": "glyph"}
MARKER = "E*"


def set_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def phi(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def parse(text):
    """Words of one locus as tuples of glyph units; an empty word is ('?',)."""
    text = re.sub(r"<!.*?>", "", text).replace("<~>", "<->")
    text = re.sub(r"<(?!->)[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", lambda m: m[1] or "'", text)
    cut = r"[.,\s]+" if OPT["comma"] == "split" else r"[.\s]+"
    segments = [s for s in (s.strip(" .,") for s in text.split("<->")) if s]
    drop = r"[{}']" if OPT["apostrophe"] == "drop" else r"[{}]"
    pattern = r"@\d+;|c[tkpf]h|ch|sh|." if OPT["units"] == "glyph" else r"@\d+;|."
    return [tuple(re.findall(pattern, re.sub(drop, "", w))) or ("?",)
            for s in segments for w in re.split(cut, s)]


def read_lines(lines):
    """Pages in file order: name -> [language, [(words, final)]]."""
    pages, keep = {}, None
    for line in lines:
        if m := HEADER.match(line):
            keep = m[1]
            lang = dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L", "-")
            pages.setdefault(keep, [lang, []])[0] = lang
        elif (m := LOCUS.match(line)) and m[1] == keep:
            if words := parse(m[2]):
                pages[keep][1].append((words, "<$>" in re.sub(r"<!.*?>", "", m[2])))
    return pages


class Reading:
    """All e and i runs of one reading's paragraph lines, with their roles."""

    def __init__(self, pages):
        self.page, self.lang, self.line, self.glyph, self.key, self.mark = [], [], [], [], [], []
        self.mid, self.end, self.plac, self.placany, self.final, self.size = [], [], [], [], [], []
        self.lines = []
        ids, line_id = {}, 0
        self.pages = list(pages)
        for p, name in enumerate(self.pages):
            lang, rows = pages[name]
            for words, final in rows:
                n = len(words)
                self.lines.append((p, lang, n, final))
                tested = lang == "B" and n >= 3 and not final
                for k, w in enumerate(words):
                    if any("?" in u for u in w):
                        continue
                    for g in "ei":
                        frame, sizes = [], []
                        for unit, run in groupby(w):
                            c = len(list(run))
                            if unit == g:
                                frame.append(MARKER)
                                sizes.append(c)
                            else:
                                frame += [unit] * c
                        for s, c in enumerate(sizes):
                            f = (g if OPT["glyphkey"] else "", tuple(frame), s)
                            self.key.append(ids.setdefault(f, len(ids)))
                            self.page.append(p)
                            self.lang.append(lang)
                            self.line.append(line_id)
                            self.glyph.append(g)
                            self.mark.append(int(c > 1))
                            self.mid.append(int(OPT["midstart"] <= k <= n - 2))
                            self.end.append(int(k == n - 1))
                            self.plac.append(int(tested and k == n // 2))
                            self.placany.append(int(n >= 3 and k == n // 2))
                            self.final.append(int(final))
                            self.size.append(n)
                line_id += 1
        self.nkeys, self.nruns = len(ids), len(self.mark)
        self.groups = {}
        for i, k in enumerate(self.key):
            self.groups.setdefault(k, []).append(i)
        self.groups = [v for _, v in sorted(self.groups.items()) if len(v) > 1]

    def ends(self, lang, final, glyphs):
        return [i for i in range(self.nruns) if self.end[i] and self.lang[i] == lang and self.size[i] >= 3
                and bool(self.final[i]) == final and self.glyph[i] in glyphs]

    def score(self, marks, lang="B", final=False, glyphs="ei", frames=None, placebo=True):
        frames = frames or OPT["langs"]
        ok = {"all": lambda l: True, "AB": lambda l: l in "AB", "B": lambda l: l == "B"}[frames]
        mids = [i for i in range(self.nruns) if self.mid[i] and self.glyph[i] in glyphs and ok(self.lang[i])]
        fs, fc = [0] * self.nkeys, [0] * self.nkeys
        for i in mids:
            fs[self.key[i]] += marks[i]
            fc[self.key[i]] += 1
        ps, pc = {}, {}
        for i in mids:
            r = marks[i] - fs[self.key[i]] / fc[self.key[i]]
            ps[self.page[i]] = ps.get(self.page[i], 0.0) + r
            pc[self.page[i]] = pc.get(self.page[i], 0) + 1
        out = {"seen": None}
        out.update(self.measure(marks, self.ends(lang, final, glyphs), fs, fc, ps, pc, None, True))
        if placebo:
            skip = self.plac if OPT["pageplacebo"] == "tested" else self.placany
            qs, qc = {}, {}
            for i in mids:
                if not skip[i]:
                    r = marks[i] - fs[self.key[i]] / fc[self.key[i]]
                    qs[self.page[i]] = qs.get(self.page[i], 0.0) + r
                    qc[self.page[i]] = qc.get(self.page[i], 0) + 1
            runs = [i for i in range(self.nruns) if self.plac[i] and self.glyph[i] in glyphs]
            out["placebo"] = self.measure(marks, runs, fs, fc, qs, qc, True, False)
        return out

    def measure(self, marks, runs, fs, fc, ps, pc, own_out, share):
        total, count, vals, obs, exp = {}, {}, 0, 0, 0.0
        allpages = {}
        seen = 0
        for i in runs:
            k, p = self.key[i], self.page[i]
            allpages[p] = 1
            c = fc[k] - (1 if own_out else 0)
            if c < 1:
                continue
            seen += 1
            if not pc.get(p):
                continue
            mean = (fs[k] - (marks[i] if own_out else 0)) / c
            v = marks[i] - mean - ps[p] / pc[p]
            total[p] = total.get(p, 0.0) + v
            count[p] = count.get(p, 0) + 1
            obs += marks[i]
            exp += mean
        n = sum(count.values())
        res = {"all": len(runs), "unseen": len(runs) - seen, "runs": n, "pages": len(count)}
        if n == 0:
            return res
        s = sum(total.values())
        d = s / n
        res["D"] = d
        pages = sorted(count) if OPT["jackpages"] == "kept" else sorted(allpages)
        loo = [(s - total.get(p, 0.0)) / (n - count.get(p, 0)) for p in pages if n - count.get(p, 0) > 0]
        m = len(loo)
        if m >= 2:
            mu = sum(loo) / m
            se = math.sqrt((m - 1) / m * sum((x - mu) ** 2 for x in loo))
            res["SE"] = se
            res["p"] = phi(d / se) if se > 0 else None
        if share:
            res["share"], res["expected"] = obs / n, exp / n
        return res

    def exchange(self, rng):
        marks = list(self.mark)
        for g in self.groups:
            vals = [marks[i] for i in g]
            rng.shuffle(vals)
            for i, v in zip(g, vals):
                marks[i] = v
        return marks

    def leveled(self, rng):
        marks = list(self.mark)
        line = {}
        for g in self.groups:
            lv = [line.setdefault(self.line[i], .7 * rng.gauss(0, 1)) + rng.gauss(0, 1) for i in g]
            order = sorted(range(len(g)), key=lambda j: lv[j])
            vals = sorted(marks[i] for i in g)
            for j, v in zip(order, vals):
                marks[g[j]] = v
        return marks

    def planted(self, rng):
        marks = self.exchange(rng)
        pool = self.ends("B", False, "ei")
        if OPT["plantpool"] == "kept":
            _, fc, pc = self.counts()
            pool = [i for i in pool if fc[self.key[i]] >= 1 and pc.get(self.page[i])]
        k = round(.10 * len(pool))
        long = [i for i in pool if marks[i]]
        for i in rng.sample(long, min(k, len(long))):
            marks[i] = 0
        return marks

    def counts(self):
        fc, pc = [0] * self.nkeys, {}
        for i in range(self.nruns):
            if self.mid[i]:
                fc[self.key[i]] += 1
                pc[self.page[i]] = pc.get(self.page[i], 0) + 1
        return None, fc, pc


def call(r):
    if "p" not in r or r["p"] is None:
        return "none"
    pl = r["placebo"]["D"]
    if r["p"] <= .005 and pl > r["D"] / 2:
        return "supported"
    if r["D"] - 1.645 * r["SE"] > -.08:
        return "refuted"
    return "undecided"


def brute(pages):
    """D, SE, run counts for the main test, word by word with Fractions (second code)."""
    mids, ends, midruns = {}, [], []
    for name, (lang, rows) in pages.items():
        for words, final in rows:
            n = len(words)
            for k, w in enumerate(words):
                if "?" in "".join(w):
                    continue
                for g in "ei":
                    runs, cur, start, idx = [], 0, None, 0
                    for pos, u in enumerate(list(w) + [None]):
                        if u == g:
                            if cur == 0:
                                start = pos
                            cur += 1
                        else:
                            if cur:
                                fr = tuple(w[:start]) + ("*",) + tuple(w[pos:]) if False else None
                                runs.append((start, pos, cur))
                            cur = 0
                    for idx, (a, b, c) in enumerate(runs):
                        word = []
                        pos = 0
                        while pos < len(w):
                            hit = [r for r in runs if r[0] == pos]
                            if hit:
                                word.append("*")
                                pos = hit[0][1]
                            else:
                                word.append(w[pos])
                                pos += 1
                        f = (g, tuple(word), idx)
                        mark = 1 if c >= 2 else 0
                        if OPT["midstart"] <= k <= n - 2:
                            mids.setdefault(f, []).append(mark)
                            midruns.append((name, f, mark))
                        if lang == "B" and n >= 3 and not final and k == n - 1:
                            ends.append((name, f, mark))
    fm = {f: Fraction(sum(v), len(v)) for f, v in mids.items()}
    level = {}
    for name, f, mark in midruns:
        level.setdefault(name, []).append(mark - fm[f])
    level = {p: sum(v) / len(v) for p, v in level.items()}
    vals = [(name, mark - fm[f] - level[name]) for name, f, mark in ends if f in fm and name in level]
    n = len(vals)
    d = sum(v for _, v in vals) / n
    pg = sorted({p for p, _ in vals})
    loo = [sum(v for q, v in vals if q != p) / sum(1 for q, _ in vals if q != p) for p in pg]
    mu = sum(loo) / len(loo)
    var = Fraction(len(loo) - 1, len(loo)) * sum((x - mu) ** 2 for x in loo)
    return {"runs": n, "all": len(ends), "D": d, "SE2": var}


FIXTURE = ["<f1r>  <! $L=B>", "<f1r.1,@P0>  <%>ol.ke.kee.ke.kee", "<f1r.2,+P0>  ol.kee.ke.ke.ke",
           "<f1r.3,+P0>  ol.ke.kee.ke<$>", "<f2r>  <! $L=B>", "<f2r.1,@P0>  ol.ke.ke.kee.kee",
           "<f2r.2,+P0>  ol.kee.kee.kee.ke", "<f2r.3,+P0>  ol.ol.ol.dee", "<f2r.4,+P0>  ol.ol.ol.bee",
           "<f3r>  <! $L=A>", "<f3r.1,@P0>  <%>ol.dee.ol"]


def fixture(out):
    checks = []

    def eq(name, got, want):
        checks.append({"check": name, "got": str(got), "want": str(want), "pass": got == want})

    eq("parse", [["".join(w) for w in parse("<%>ol.ke<->k{e'e}.ke,kee<~>?e.[ee:x]")]][0],
       ["ol", "ke", "kee", "ke", "kee", "?e", "ee"])
    pg = read_lines(FIXTURE)
    r = Reading(pg)
    marks = list(r.mark)
    got = r.score(marks)
    eq("kept runs", got["runs"], 5)
    eq("all end runs", got["all"], 6)
    eq("unseen", got["unseen"], 1)
    eq("D", Fraction(got["D"]).limit_denominator(10000), Fraction(-1, 20))
    eq("SE", Fraction(got["SE"] ** 2).limit_denominator(100000), Fraction(49, 2304))
    eq("placebo runs", got["placebo"]["runs"], 4)
    eq("placebo D", Fraction(got["placebo"]["D"]).limit_denominator(10000), Fraction(-1, 24))
    eq("placebo SE", Fraction(got["placebo"]["SE"] ** 2).limit_denominator(100000), Fraction(25, 576))
    pf = r.score(marks, final=True, placebo=False)
    eq("final-line D", Fraction(pf["D"]).limit_denominator(10000), Fraction(-3, 8))
    eq("final-line runs", pf["runs"], 1)
    b = brute(pg)
    eq("brute D", b["D"], Fraction(-1, 20))
    eq("brute SE2", b["SE2"], Fraction(49, 2304))
    ru = Reading(read_lines(["<f1r>  <! $L=B>", "<f1r.1,@P0>  ol.chiiedy.eiei.ol"]))
    eq("runs of chiiedy and eiei", sorted((ru.glyph[i], ru.mark[i], ru.key[i] is not None) for i in range(ru.nruns)),
       sorted([("e", 0, True), ("i", 1, True), ("e", 0, True), ("e", 0, True), ("i", 0, True), ("i", 0, True)]))
    ok = all(c["pass"] for c in checks)
    for c in checks:
        print("fixture", c["check"], "pass" if c["pass"] else "FAIL", c["got"], c["want"])
    (out / "fixture.json").write_text(json.dumps({"pass": ok, "checks": checks}, indent=1, sort_keys=True) + "\n", newline="\n")
    if not ok:
        sys.exit("fixture failed")


def load(dl):
    data = {}
    for name, f in FILES.items():
        raw = (Path(dl) / f).read_bytes()
        data[name] = (hashlib.sha256(raw).hexdigest(), read_lines(raw.decode("latin-1").splitlines()))
    return data


def short(r):
    return {k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items() if k != "placebo"}


def gate(dl, out):
    if not (out / "fixture.json").exists() or not json.loads((out / "fixture.json").read_text())["pass"]:
        sys.exit("fixture has not passed")
    result = {"pass": True}
    for name, (sha, pages) in load(dl).items():
        rd = Reading(pages)
        arms = {"unplanted": (200, rd.exchange), "level": (200, rd.leveled), "plant": (20, rd.planted)}
        result[name] = {"sha256": sha}
        for arm, (n, make) in arms.items():
            rng = Random(f"1751:{name}:{arm}")
            calls, ds, plan = {"supported": 0, "refuted": 0, "undecided": 0, "none": 0}, [], None
            for _ in range(n):
                got = rd.score(make(rng))
                calls[call(got)] += 1
                ds.append(got["D"])
            mean = sum(ds) / n
            sd = math.sqrt(sum((x - mean) ** 2 for x in ds) / (n - 1))
            ok = {"unplanted": calls["supported"] <= 5 and calls["refuted"] >= 180, "level": calls["supported"] <= 5,
                  "plant": calls["supported"] >= 16}[arm]
            result["pass"] &= ok
            result[name][arm] = {"copies": n, "calls": calls, "meanD": mean, "sdD": sd, "pass": ok}
            print(name, arm, calls, f"meanD {mean:+.4f} sd {sd:.4f}", "pass" if ok else "FAIL", flush=True)
    print("gate", "pass" if result["pass"] else "FAIL")
    (out / "gate.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", newline="\n")


def score(dl, out):
    gp = out / "gate.json"
    if not gp.exists() or not json.loads(gp.read_text())["pass"]:
        sys.exit("gate has not passed")
    result = {}
    for name, (sha, pages) in load(dl).items():
        rd = Reading(pages)
        marks = list(rd.mark)
        main = rd.score(marks)
        b = brute(pages)
        res = {"sha256": sha, "pages": len(pages), "runs": rd.nruns, "main": main, "call": call(main),
               "brute_D": float(b["D"]), "brute_SE": math.sqrt(b["SE2"]), "brute_runs": b["runs"],
               "brute_agrees": abs(float(b["D"]) - main["D"]) < 1e-9 and abs(math.sqrt(b["SE2"]) - main["SE"]) < 1e-9
                               and b["runs"] == main["runs"],
               "beside": {
                   "e": rd.score(marks, glyphs="e", placebo=False),
                   "i": rd.score(marks, glyphs="i", placebo=False),
                   "A": rd.score(marks, lang="A", placebo=False),
                   "paragraph_final_B": rd.score(marks, final=True, placebo=False),
                   "B_frames_only": rd.score(marks, frames="B", placebo=False)}}
        main["lower"] = main["D"] - 1.645 * main["SE"]
        res["variants"] = {}
        for key, alt in (("glyphkey", 0), ("midstart", 0), ("langs", "AB"), ("pageplacebo", "all"),
                         ("plantpool", "all"), ("apostrophe", "keep"), ("comma", "join"), ("jackpages", "any")):
            old = dict(OPT)
            OPT[key] = alt
            if key in ("glyphkey", "midstart", "apostrophe", "comma"):
                v = Reading(pages if key in ("glyphkey", "midstart") else read_lines(
                    (Path(dl) / FILES[name]).read_bytes().decode("latin-1").splitlines()))
            else:
                v = rd
            g = v.score(list(v.mark))
            res["variants"][f"{key}={alt}"] = {"D": g["D"], "SE": g["SE"], "p": g.get("p"), "runs": g["runs"],
                                              "unseen": g["unseen"], "placebo_runs": g["placebo"]["runs"],
                                              "placebo_D": g["placebo"]["D"], "call": call(g)}
            OPT.clear()
            OPT.update(old)
        result[name] = res
        print(name, json.dumps(short(main)), "placebo", json.dumps(short(main["placebo"])), res["call"],
              "brute agrees", res["brute_agrees"])
        for k, v in res["beside"].items():
            print("  beside", k, json.dumps(short(v)))
    (out / "score.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", newline="\n")


def main():
    args = sys.argv[1:]
    for i, a in enumerate(args):
        if a == "--set":
            k, v = args[i + 1].split("=")
            OPT[k] = int(v) if v.isdigit() else v
    pos = [a for j, a in enumerate(args) if not a.startswith("--") and (j == 0 or args[j - 1] != "--set")]
    mode, dl, out = pos[0], pos[1], Path(pos[2])
    out.mkdir(parents=True, exist_ok=True)
    set_priority()
    {"fixture": lambda: fixture(out), "gate": lambda: gate(dl, out), "score": lambda: score(dl, out)}[mode]()


if __name__ == "__main__":
    main()
