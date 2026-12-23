"""T1317: judge the recount against results/t410/t410.md and measure each unstated step."""
import argparse, csv, os, re, shutil, sys, tempfile
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1317_recount as rc  # noqa: E402

REPORT = "results/t410/t410.md"
CODE = "scripts/t410_gap_split.py"
AB = {("ZL", "AB"), ("IT", "AB")}
HALF = {"excess": .00005, "z": .05}
NAMES = {"Voynich %s %s" % (t, n): (t, s) for t in ("ZL", "IT")
         for n, s in (("A+B", "AB"), ("A", "A"), ("B", "B"))}
STEPS = [
    ("pages read", "pages", "f<n>r/v pages with $L A or B (fRos left out)", ["lang"]),
    ("<~> mark", "tilde", "removed with no space, joining its neighbors", ["space", "gap"]),
    ("unreadable word", "unread", "skipped; its neighbors pair, and a gap carries over", ["drop"]),
    ("joining two words", "join", "as glyph sequences (ch, sh, cth, ckh, cph, cfh are units)", ["string"]),
    ("gap null 'per layout'", "gap_group", "layout = Currier language", ["rlast", "page", "page_rlast", "pool"]),
    ("space inside the text", "blank", "stays in the word, which then is unreadable", ["split"]),
    ("comma", "comma", "splits words", ["join"]),
    ("vocabulary scope", "vocab", "the subset tested", ["all"]),
]

def published(path):
    out = {}
    with open(path, encoding="utf-8") as fh:
        for no, line in enumerate(fh, 1):
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) == 7 and c[0] in NAMES:
                out[NAMES[c[0]] + (c[1],)] = {"line": no, "pairs": int(c[2]), "joined": c[3],
                                              "null": c[4], "excess": c[5], "z": c[6]}
    assert len(out) == 12
    return out

def key(r):
    return r["text"], r["subset"], r["kind"]

def checks(main, pub):
    out = []
    for r in main:
        p, k = pub[key(r)], key(r)
        decides = (k[0], k[1]) in AB
        for field in ("pairs", "joined", "null", "excess", "z"):
            row = {"text": k[0], "subset": k[1], "kind": k[2], "field": field,
                   "decides": "yes" if decides and field != "null" else "no",
                   "published": p[field], "tol": "", "tol_without_half_unit": "",
                   "match_without_half_unit": ""}
            if field in ("pairs", "joined"):
                row["mine"] = str(r["pairs"]) if field == "pairs" else f"{r['joined']:.4f}"
                ok = row["mine"] == str(p[field])
            else:
                row["mine"] = f"{r[field]:.6f}"
                se = r["se_z"] if field == "z" else r["se_excess"]
                diff = abs(r[field] - float(p[field]))
                half = HALF["z" if field == "z" else "excess"]
                row["tol"] = f"{3 * se + half:.6f}"
                row["tol_without_half_unit"] = f"{3 * se:.6f}"
                row["match_without_half_unit"] = "yes" if diff <= 3 * se else "no"
                ok = diff <= 3 * se + half
            row["match"] = "yes" if ok else "no"
            row["cases"] = "" if ok else f"{REPORT}:{p['line']}"
            out.append(row)
    return out

def exact_rows(dl, conv):
    return {key(r): r for r in rc.rows(dl, conv, draws=0, only=AB)}

def unstated(dl, pub):
    base, out = exact_rows(dl, rc.ADOPTED), []
    for step, name, adopted, others in STEPS:
        for alt in others:
            got = exact_rows(dl, dict(rc.ADOPTED, **{name: alt}))
            for k, r in got.items():
                out.append({"step": step, "adopted": adopted, "alternative": f"{name}={alt}",
                            "text": k[0], "kind": k[2], "published_pairs": pub[k]["pairs"],
                            "pairs": r["pairs"], "pairs_adopted": base[k]["pairs"],
                            "joined_n": r["joined_n"], "joined_n_adopted": base[k]["joined_n"],
                            "exact_z": f"{r['exact_z']:.3f}",
                            "exact_z_adopted": f"{base[k]['exact_z']:.3f}"})
    return out

def space_200(dl, seeds=20, draws=200):
    out = []
    for text in ("ZL", "IT"):
        lines = rc.parse(os.path.join(dl, rc.TEXTS[text]), rc.ADOPTED)
        vocab, pairs = rc.build(lines, "AB", rc.ADOPTED)
        kp = [p for p in pairs if p[0] == "space"]
        groups = rc.grouped(kp, "page")
        obs = sum((p[1] + p[2]) in vocab for p in kp)
        for seed in range(1, seeds + 1):
            hits = rc.draw(groups, vocab, draws, f"t1317:{text}:AB:space200:{seed}")
            null, ex, z, se_ex, se_z = rc.summarize(obs, hits, len(kp), "pop")
            out.append({"text": text, "seed": seed, "draws": draws, "null": null, "excess": ex,
                        "z": z, "se_excess": se_ex, "se_z": se_z})
    return out

def pair_multiset(path):
    _, pairs = rc.build(rc.parse(path, rc.ADOPTED), "AB", rc.ADOPTED)
    return Counter((p[6], p[0], p[1], p[2]) for p in pairs)

def control(dl):
    """Turn one ZL drawing gap into a space; the gap count must drop by one at that line only."""
    src = os.path.join(dl, rc.TEXTS["ZL"])
    with open(src, encoding="utf-8") as fh:
        text = fh.readlines()
    no = next(i for i, l in enumerate(text) if re.match(r"<f\d+[rv]\d?\.\d+,.P", l) and "<->" in l)
    text[no] = text[no].replace("<->", ".", 1)
    tmp = tempfile.mkdtemp(prefix="t1317_")
    bad = os.path.join(tmp, "planted.txt")
    with open(bad, "w", encoding="utf-8", newline="\n") as fh:
        fh.writelines(text)
    a, b = pair_multiset(src), pair_multiset(bad)
    shutil.move(bad, bad + ".done")
    lost, gained = a - b, b - a
    lines = sorted({k[0] for k in list(lost) + list(gained)})
    gaps = [sum(n for k, n in c.items() if k[1] == "gap") for c in (a, b)]
    ok = lines == [no + 1] and gaps[1] == gaps[0] - 1
    return ok, f"planted dl/ivtff/{rc.TEXTS['ZL']}:{no + 1}, gap pairs {gaps[0]} -> {gaps[1]}, changed lines {lines}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl")
    ap.add_argument("repo")
    ap.add_argument("out")
    args = ap.parse_args()
    rc.low_priority()
    os.makedirs(args.out, exist_ok=True)
    out = lambda n: os.path.join(args.out, n)
    pub = published(os.path.join(args.repo, REPORT))
    main_rows = rc.rows(args.dl, rc.ADOPTED, 1000, 1)
    rc.write_csv(out("main.csv"), main_rows)
    res = checks(main_rows, pub)
    rc.write_csv(out("checks.csv"), res)
    rc.write_csv(out("seed2.csv"), rc.rows(args.dl, rc.ADOPTED, 1000, 2, only=AB))
    rc.write_csv(out("space200.csv"), space_200(args.dl))
    rc.write_csv(out("unstated.csv"), unstated(args.dl, pub))
    ok, msg = control(args.dl)
    deciding = [r for r in res if r["decides"] == "yes"]
    failed = [r for r in deciding if r["match"] == "no"]
    verdict = "undecided" if not ok else "refuted" if failed else "supported"
    with open(out("verdict.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"negative control: {'fired' if ok else 'FAILED'} ({msg})\n")
        fh.write(f"deciding values: {len(deciding)}, failed: {len(failed)}\n")
        for r in failed:
            fh.write(f"  {r['text']} {r['kind']} {r['field']}: published {r['published']}, "
                     f"mine {r['mine']}, tolerance {r['tol']} ({r['cases']})\n")
        fh.write(f"verdict: {verdict}\n")
    print(open(out("verdict.txt"), encoding="utf-8").read())

if __name__ == "__main__":
    main()
