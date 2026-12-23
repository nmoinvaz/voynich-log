"""T1432 recount under the reviewed code's conventions. Usage: REPO IVTFF_DIR OUT_DIR"""
import csv, json, math, os, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1432_recount import SEC, GLYPH, CACHE, one_off

# each False/alternative value is the blind-pass choice for that step
CODE = {"braces": "keep", "ab_only": True, "numbered_pages": True, "per_line": True, "tilde_splits": False,
        "smooth": True, "word_weights": True, "all_groups": True, "pooled_ratio": True, "glyph_base": True}


def load(path, o):
    pages, cur = {}, None
    for line in open(path, encoding="utf-8"):
        head = re.match(r"<(f\w+)>\s*<!(.*)>", line)
        if head:
            v = dict(re.findall(r"\$(\w)=(\w+)", head.group(2)))
            cur = head.group(1)
            pages[cur] = {"sec": SEC.get(v.get("I")), "hand": v.get("H"), "lang": v.get("L"), "lines": []}
            continue
        m = re.match(r"<(f\w+)\.\w+,[@+*=~&]?P\w?>\s*(.*)", line)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m.group(2)).replace("<->", ".")
        if o["tilde_splits"]:
            t = t.replace("<~>", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if o["braces"] == "keep" else "", t).replace(",", ".")
        words = [w for w in re.split(r"[.\s]+", t) if re.fullmatch("[a-z]+", w)]
        if words:
            pages[m.group(1)]["lines"].append(words)
    keep = [k for k, p in pages.items() if p["lines"]
            and (not o["ab_only"] or p["lang"] in ("A", "B"))
            and (not o["numbered_pages"] or re.fullmatch(r"f\d+[rv]\d?", k))]
    order = sorted(keep, key=lambda k: (int(re.match(r"f(\d+)", k).group(1)) if k[1].isdigit() else 999, k))
    return {k: pages[k] for k in order}


def repeats(line, chars):
    hits = 0
    for i in range(1, len(line)):
        w = line[i]
        if line[i - 1] == w:
            hits += 1
        elif chars:
            hits += any(char_one_off(w, v) for v in line[max(0, i - 3):i])
        else:
            hits += any(one_off(w, v) for v in line[max(0, i - 3):i])
    return hits


def char_one_off(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    s, l = sorted((a, b), key=len)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


def build(pages, o, seed, shuffles=20):
    rng, rows = random.Random(seed), []
    for name, p in pages.items():
        lines = p["lines"] if o["per_line"] else [[w for ln in p["lines"] for w in ln]]
        flat = [w for ln in lines for w in ln]
        n = len(flat)
        obs = sum(repeats(ln, False) for ln in lines) / n
        exp = 0.0
        for _ in range(shuffles):
            rng.shuffle(flat)
            it = iter(flat)
            exp += sum(repeats([next(it) for _ in ln], not o["glyph_base"]) for ln in lines) / n / shuffles
        rows.append({"f": name, "sec": p["sec"], "hand": p["hand"], "n": n, "obs": obs, "exp": exp})
    return rows


def test(rows, o, seed):
    add = .005 if o["smooth"] else 0.0
    use = [r for r in rows if r["exp"] > 0 and (o["smooth"] or r["obs"] > 0)]
    out = {"used": len(use)}
    for key, lab in (("sec", "section"), ("hand", "hand")):
        sel = use
        if not o["all_groups"]:
            sel = [r for r in use if sum(s[key] == r[key] for s in use) >= 5]
        y = [math.log((r["obs"] + add) / (r["exp"] + add)) for r in sel]
        w = [r["n"] if o["word_weights"] else 1 for r in sel]
        g = [str(r[key]) for r in sel]
        total = sum(w)
        mean = sum(a * b for a, b in zip(y, w)) / total
        names = sorted(set(g))

        def between(lbl):
            s, m = dict.fromkeys(names, 0.0), dict.fromkeys(names, 0.0)
            for x, a, b in zip(lbl, y, w):
                s[x] += a * b
                m[x] += b
            return sum(m[x] * (s[x] / m[x] - mean) ** 2 for x in names)

        real, rng, hits = between(g), random.Random(seed), 0
        for _ in range(1000):
            perm = g[:]
            rng.shuffle(perm)
            hits += between(perm) >= real - 1e-12
        out[lab + " p"] = (1 + hits) / 1001
        for x in names:
            ix = [i for i, v in enumerate(g) if v == x]
            if len(ix) < 5:
                continue
            if o["pooled_ratio"]:
                ratio = sum(sel[i]["obs"] * sel[i]["n"] for i in ix) / sum(sel[i]["exp"] * sel[i]["n"] for i in ix)
            else:
                ratio = math.exp(sum(y[i] for i in ix) / len(ix))
            out[f"{lab} {x} ratio"] = ratio
            out[f"{lab} {x} pages"] = len(ix)
    hands = [v for k, v in out.items() if k.startswith("hand ") and k.endswith("ratio")]
    out["hand lowest ratio"], out["hand highest ratio"] = min(hands), max(hands)
    return out


F177 = [("section Herbal ratio", "1.26"), ("section Recipes ratio", "1.37"), ("section Biological ratio", "1.20"),
        ("section p", ".033"), ("hand lowest ratio", "1.24"), ("hand highest ratio", "1.35"), ("hand p", ".054")]


def table(path, heading):
    """Values of the T175 table in a result file, with line numbers."""
    out, inside = [], False
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        if line.startswith("## "):
            inside = line.startswith("## " + heading)
        if not inside:
            continue
        m = re.match(r"\| (section|hand) (.+?) \| (\d+) \| ([\d.]+) \|", line)
        if m:
            out += [(f"{m[1]} {m[2]} pages", m[3], n), (f"{m[1]} {m[2]} ratio", m[4], n)]
        m = re.match(r"\| \*(section|hand): permutation p ([\d.]+)", line)
        if m:
            out.append((f"{m[1]} p", m[2], n))
    return out


def main(repo, ivtff, outdir, reps=200):
    path = os.path.join(ivtff, "ZL3b-n.txt")
    cache = {}

    def rows_for(o, seed):
        key = (o["braces"], o["ab_only"], o["numbered_pages"], o["per_line"], o["tilde_splits"], o["glyph_base"], seed)
        if key not in cache:
            cache[key] = build(load(path, o), o, seed)
        return cache[key]

    def run(o, seed=1, pseed=4):
        return test(rows_for(o, seed), o, pseed)

    committed = run(CODE)
    logged = run(dict(CODE, braces="drop"))
    prefix = run(dict(CODE, glyph_base=False))
    spread = []
    for i in range(reps):
        spread.append(run(CODE, 30000 + i, 40000 + i))
        cache.clear()
    sd = {}
    for k in committed:
        v = [s[k] for s in spread if k in s]
        m = sum(v) / len(v)
        sd[k] = math.sqrt(sum((a - m) ** 2 for a in v) / (len(v) - 1))

    data = {f["f"]: f for f in json.load(open(os.path.join(repo, "artifact/data.json")))["folios"]}
    mine = {r["f"]: r for r in rows_for(CODE, 1)}
    stored = {"stored pages": len(data), "recount pages": len(mine),
              "obs differ": sum(abs(data[k]["repobs"] - mine[k]["obs"]) > 1e-12 for k in data if k in mine),
              "exp differ": sum(abs(data[k]["repexp"] - mine[k]["exp"]) > 1e-12 for k in data if k in mine),
              "word counts differ": sum(data[k]["n"] != mine[k]["n"] for k in data if k in mine),
              "names match": sorted(data) == sorted(mine)}

    checks = []

    def check(name, source, line, value, deciding, got):
        key = name
        own = got[key]
        if name.endswith("pages"):
            tol, ok = "exact", own == int(value)
        else:
            digits = len(value.split(".")[1])
            tol = 4 * math.sqrt(2) * sd[key] + .5 * 10 ** -digits
            ok = abs(own - float(value)) <= tol
        checks.append({"name": name, "file": f"{source}:{line}", "T175": value,
                       "recount": own if isinstance(own, int) else f"{own:.4f}",
                       "tolerance": tol if tol == "exact" else f"{tol:.4f}",
                       "binomial_tolerance": f"{4 * math.sqrt(2 * float(value) * (1 - float(value)) / 1000) + .0005:.4f}"
                       if name.endswith(" p") else "",
                       "braces_deleted": logged[key] if isinstance(logged[key], int) else f"{logged[key]:.4f}",
                       "deciding": deciding, "pass": "yes" if ok else "no"})

    findings = Path(repo, "findings.csv").read_text(encoding="utf-8").splitlines()
    f177 = next(i for i, l in enumerate(findings, 1) if l.startswith("F177,"))
    for name, value in F177:
        check(name, "findings.csv", f177, value, "yes", committed)
    for name, value, n in table(os.path.join(repo, "results/t175_rerun.md"), "T175"):
        check(name, "results/t175_rerun.md", n, value, "yes" if name.endswith("pages") else "no", committed)
    for name, value, n in table(os.path.join(repo, "results/t170_176.md"), "T175"):
        superseded = not name.endswith("pages")
        check(name, "results/t170_176.md", n, value, "no" if superseded else "yes", committed)
        if superseded:
            check(name, "results/t170_176.md", n, value, "no", prefix)
            checks[-1]["name"] += " (character baseline)"
            checks[-1]["braces_deleted"] = ""
    call = committed["section p"] >= .01 and committed["hand p"] >= .01
    checks.append({"name": "call: neither p below .01", "file": f"findings.csv:{f177}", "T175": "refuted",
                   "recount": "refuted" if call else "dependent", "tolerance": "exact", "binomial_tolerance": "",
                   "braces_deleted": "refuted" if min(logged["section p"], logged["hand p"]) >= .01 else "dependent",
                   "deciding": "yes", "pass": "yes" if call else "no"})

    with open(os.path.join(outdir, "checks.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, checks[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(checks)

    steps = [
        ("braces", "drop", "Brace letters", "kept (committed loader)", "letters inside {...} deleted"),
        ("ab_only", False, "Page set", "only pages with Currier language A or B", "all pages with paragraph text"),
        ("numbered_pages", False, "Page names", "f<number> only, so fRos is left out", "fRos kept"),
        ("per_line", False, "Repeat window", "within a line; shuffled words refill the line lengths", "across lines"),
        ("tilde_splits", True, "<~> mark", "removed, joining the two sides", "splits words"),
        ("smooth", False, "Page value", "log((obs+.005)/(exp+.005)); obs 0 kept", "log(obs/exp); zero pages dropped"),
        ("word_weights", False, "Variance weights", "words per page", "one per page"),
        ("all_groups", False, "Small groups", "stay in the permutation, not printed", "left out"),
        ("pooled_ratio", False, "Group ratio", "word-weighted obs over word-weighted exp", "exp of mean page log"),
    ]
    with open(os.path.join(outdir, "unstated.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["step", "code convention", "other reading"] + [n + " (code / other)" for n, _ in F177])
        for key, other, step, code, alt in steps:
            res = run(dict(CODE, **{key: other}))
            w.writerow([step, code, alt] + [f"{committed[n]:.4f} / {res[n]:.4f}" for n, _ in F177])
        for step, code, alt in (("Glyph units", "ch sh cth ckh cph cfh as one", "same as blind reading; no effect"),
                                ("Seeds", "Random(1) over pages in folio order, Random(4) for labels", "own seeds; see tolerance columns"),
                                ("p form", "(hits+1)/1001 with >=", "same as blind reading; no effect")):
            w.writerow([step, code, alt] + [""] * len(F177))

    with open(os.path.join(outdir, "values.json"), "w") as fh:
        json.dump({"committed": committed, "braces_deleted": logged, "character_baseline": prefix,
                   "seed_sd": sd, "stored_map": stored}, fh, indent=1, sort_keys=True)
    bad = [c for c in checks if c["pass"] == "no"]
    print(json.dumps(stored))
    print(len(checks), "checks,", sum(c["deciding"] == "yes" for c in checks), "deciding,",
          sum(c["deciding"] == "yes" for c in bad), "deciding fail,", len(bad), "fail in all")
    for c in bad:
        print("  fail", c["name"], c["file"], c["T175"], c["recount"], c["tolerance"], c["deciding"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
