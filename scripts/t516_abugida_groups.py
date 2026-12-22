"""T516: T480's blind base/mark split after tokenizing glyph groups. Design: results/t516/plan.md.
Usage: t516_abugida_groups.py REPO BIBLES WORK DL OUTDIR"""
import json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t328_gap_junction import lines as ivtff_lines  # noqa: E402
from t480_abugida import plain, syllabify, analyse, purity, pct, row, counts, HEAD, RULE, CFLOOR, PURITY  # noqa: E402

SEED = 516
TOKEN = re.compile(r"cth|ckh|cph|cfh|ch|sh|e+|i+|.")
RUN = re.compile(r"e+|i+")
MENU_FREE = [("run", "e"), ("run", "i"), ("fix", "ch"), ("fix", "sh"), ("fix", "cth")]
MENU_FIXED = [("fix", "e"), ("fix", "ii"), ("fix", "ch"), ("fix", "sh"), ("fix", "cth")]


def tokenize(w, collapse=False):
    t = TOKEN.findall(w)
    return tuple(x[0] + "*" if collapse and RUN.fullmatch(x) else x for x in t)


def render(lang, arm):
    """Brahmi-coded words as glyph strings: upper-case base signs, lower-case mark groups."""
    ws = [syllabify(w) for w in plain(lang)]; signs = sorted({s for w in ws for s in w})
    base = [s for s in signs if s[0] != "M"]; marks = [s for s in signs if s[0] == "M"]
    assert len(base) <= 26, len(base)
    rnd = random.Random(SEED); letters = [chr(65 + i) for i in range(26)]; rnd.shuffle(letters)
    key = dict(zip(base, letters))
    menu = (MENU_FREE if arm == "free" else MENU_FIXED)[:]; rnd.shuffle(menu); gk = dict(zip(marks, menu))
    out = []
    for w in ws:
        parts = []
        for s in w:
            if s[0] != "M": parts.append(key[s]); continue
            kind, g = gk[s]
            parts.append(g * rnd.randint(1, 3) if kind == "run" else g)
        out.append("".join(parts))
    return out


def lines_out(path, ws):
    with open(path, "w") as f:
        for i in range(0, len(ws), 10): f.write(json.dumps(ws[i:i + 10], separators=(",", ":")) + "\n")


def is_mark(sym): return sym.islower() or sym[0].islower()


def ctl_purity(words, M, tot):
    hit = sum(tot[s] for s in M if is_mark(s)); marks = sum(v for s, v in tot.items() if is_mark(s))
    return hit / sum(tot[s] for s in M), hit / marks


def group_table(words):
    """Exploratory: for each group token, share word-initial, after a base, after a group."""
    isg = lambda s: len(s) > 1 or s in "ei"
    cnt = {}
    for w in words:
        for i, s in enumerate(w):
            if not isg(s): continue
            c = cnt.setdefault(s, [0, 0, 0, 0]); c[0] += 1
            if i == 0: c[1] += 1
            elif isg(w[i - 1]): c[3] += 1
            else: c[2] += 1
    return {s: c for s, c in sorted(cnt.items(), key=lambda kv: -kv[1][0]) if c[0] >= 50}


def cls(r): return " ".join(r["class"])


if __name__ == "__main__":
    repo, dl, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    vx.setup(repo, dl); outd.mkdir(parents=True, exist_ok=True)
    res = {"control": {}, "premise": {}, "negative": {}, "voynich": {}, "extra": {}, "groups": {}}
    md = ["# T516: abugida with marks as glyph groups", "",
          "MM and Initial are shares of mark-class tokens. S1 minimizes MM; S2 minimizes MM + Initial. Controls use the first 60,000 words. "
          "Plan: results/t516/plan.md.", "",
          "## Positive control: Brahmi-coded Bibles, marks written as 1-3 glyph groups, after the tokenizer", "",
          HEAD + " Purity | Recall |", RULE + "---:|---:|"]
    ok = True; raw = 0.0
    for arm in ("free", "fixed"):
        for lang in ("Latin", "Italian"):
            strs = render(lang, arm); lines_out(outd / f"control_{lang.lower()}_{arm}.lines.jsonl", strs)
            words = [tokenize(w) for w in strs]; tot = counts(words)[0]; r = analyse(words)
            groups = sorted({s for s in tot if is_mark(s)})
            res["control"][f"{lang}/{arm}"] = r
            md.append(f"| {lang}/{arm} | marks in text | {' '.join(groups)} | | | | | | |")
            for k in ("S1", "S2", "sukhotin"):
                p, rc = ctl_purity(words, r[k]["class"], tot); r[k]["purity"], r[k]["recall"] = p, rc
                md.append(row(f"{lang}/{arm}", k, r[k], None, f" {pct(p)} | {pct(rc)} |"))
                if k != "sukhotin": ok &= p >= PURITY; raw = max(raw, r[k]["mm"])
    c = max(raw, CFLOOR); res.update(control_pass=ok, control_mm=raw, c=c)
    md += ["", f"Control: {'pass' if ok else 'FAIL'}. Control MM share {pct(raw)}; floored c = {pct(c)} (favored <= {pct(2 * c)}, refuted >= {pct(5 * c)})."]

    md += ["", "## Premise check: the same control with every character a separate glyph (no tokenizer)", "", HEAD + " Purity | Recall |", RULE + "---:|---:|"]
    for arm in ("free", "fixed"):
        for lang in ("Latin", "Italian"):
            words = [tuple(w) for w in render(lang, arm)]; tot = counts(words)[0]; r = analyse(words)
            res["premise"][f"{lang}/{arm}"] = r
            for k in ("S1", "S2"):
                p, rc = ctl_purity(words, r[k]["class"], tot); r[k]["purity"], r[k]["recall"] = p, rc
                md.append(row(f"{lang}/{arm} glyphs", k, r[k], None, f" {pct(p)} | {pct(rc)} |"))
    prem = {k: min(v["S1"]["purity"], v["S2"]["purity"]) for k, v in res["premise"].items()}
    res["premise_min_purity"] = prem

    md += ["", "## Negative control: the same Bibles as plain letters, same tokenizer", "", HEAD, RULE]
    for lang in ("Latin", "Italian"):
        words = [tokenize("".join(w)) for w in plain(lang)]; r = res["negative"][lang] = analyse(words)
        md += [row(lang + " letters", k, r[k]) for k in ("S1", "S2", "sukhotin")]
    passes = lambda r: r["S2"]["mm"] <= 2 * c and r["S2"]["initial"] <= 2 * c
    verdict = "control-failed"
    if ok:
        V = {L: [tokenize("".join(w)) for lg, _, ws, _, _ in zl_lines(repo) if lg == L for w in ws] for L in "AB"}
        md += ["", "## Voynich (ZL3b paragraph text), glyph groups tokenized", "", HEAD, RULE]
        for L in "AB":
            r = res["voynich"][L] = analyse(V[L])
            md += [row("Voynich " + L, k, r[k]) for k in ("S1", "S2", "sukhotin")]
        fav = all(passes(res["voynich"][L]) for L in "AB")
        ref = all(res["voynich"][L]["S1"]["mm"] >= 5 * c for L in "AB")
        verdict = "favored" if fav else "refuted" if ref else "undecided"
        if fav and any(passes(r) for r in res["negative"].values()): verdict = "undecided"
        res["pass_by_section"] = {L: passes(res["voynich"][L]) for L in "AB"}
        md += ["", f"S2 passes the 2c line (MM and initial both <= {pct(2 * c)}): A {res['pass_by_section']['A']}, B {res['pass_by_section']['B']}."]

        extra = {f"IT2a {L}": [tokenize("".join(w)) for l in ivtff_lines(repo / "voynich_20261028/data/IT2a-n.txt") if l[0] == L for w in l[2]] for L in "AB"}
        extra.update({f"ZL {L}, runs collapsed (arm B)": [tokenize("".join(w), True) for lg, _, ws, _, _ in zl_lines(repo) if lg == L for w in ws] for L in "AB"})
        md += ["", "## Descriptive: IT2a and collapsed runs", "", HEAD, RULE]
        for name, ws in extra.items():
            r = res["extra"][name] = analyse(ws)
            md += [row(name, k, r[k]) for k in ("S1", "S2")]
        md += ["", "## Exploratory: where each group sits (tokens >= 50)", "", "| Text | Group | Tokens | Word-initial | After a base | After a group |", "|---|---|---:|---:|---:|---:|"]
        for L in "AB":
            g = res["groups"][L] = group_table(V[L])
            md += [f"| Voynich {L} | {s} | {c_[0]} | {pct(c_[1] / c_[0])} | {pct(c_[2] / c_[0])} | {pct(c_[3] / c_[0])} |" for s, c_ in g.items()]
    res["verdict"] = verdict
    md += ["", f"Verdict: {verdict}."]
    (outd / "t516.json").write_text(json.dumps(res, indent=1) + "\n"); (outd / "t516.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
