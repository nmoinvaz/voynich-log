"""T463: Zattera's 12-slot grammar (v4j SlotAlphabet) reimplemented, run on his concordance (controls), ZL3b and GC2a.

Rules are read from dl/t463_v4j (tag Checkpoint2022.11.19), never run: SlotAlphabet.fromEva, internalDecompose,
decompose, Slots.verify. Plan and decision rule: results/t463/plan.md (written before any share was computed).

Controls (all must pass before ZL3b and GC are scored):
  1 classifier on his concordance (';c' lines of Interlinear_slot_ivtff_1.5.txt): six shares within 1 point of the
    published 86.6/10.4/3.0 (tokens) and 51.3/37.1/11.7 (types)
  2 converter: my EVA->Slot on the ';c' lines of his EVA file gives the same token multiset as his Slot file
  3 floor: unit shuffle inside each word drops the regular token share by >= 30 points
Scored: ZL3b, GC2a (rendered to EVA with the T442b pooled table), IT2a (context row). All, A, B.
Exploratory (labeled): split at '.' only; paragraph loci only; size-matched type shares.
Usage: t463_slots.py REPO BIBLES WORK DL OUT
"""
import json, random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t442_ivtff as V  # noqa: E402

SLOTS = [["q", "s", "d"], ["o", "y"], ["l", "r"], ["k", "p", "t", "f"], ["S", "C"], ["K", "P", "T", "F"],
         ["e", "E", "B"], ["s", "d"], ["o", "a"], ["i", "J", "U"], ["d", "l", "r", "m", "n"], ["y"]]
REG = set("oeEBCSyadiJUkKlrstTnqpPmfF")
PUB = {"tok": {"R": 86.6, "S": 10.4, "U": 3.0}, "typ": {"R": 51.3, "S": 37.1, "U": 11.7}}
PUB_N = {"tok": {"R": 27114, "S": 3249, "U": 954}, "typ": {"R": 2617, "S": 1892, "U": 596}, "N": 31317, "T": 5105}
LOCUS = re.compile(r"<(f\w+)\.(\w+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
HEAD_RE = re.compile(r"<(f\w+)>\s*<!(.*)>")
V.LOCUS = LOCUS  # render() finds loci with it; the stock pattern skips fRos and lettered loci such as f112v.44a
CONC_DIR = Path("t463_v4j/eclipse/io.github.mzattera.v4j/src/main/resources/Transcriptions")


def internal(term):
    """One left-to-right walk over the slots, no backtracking. Returns (consumed part, remainder or None)."""
    s, part = term, ""
    for slot in SLOTS:
        if s is None: break
        for c in slot:
            if s.startswith(c):
                part += c; s = s[len(c):] or None
                break
    return part, s


def classify_word(w):
    """('R'|'S'|'U', part1, part2) as SlotAlphabet.decompose."""
    p1, rest = internal(w)
    if rest is None: return "R", p1, ""
    if len(p1) > 1 and len(rest) > 1:
        q1, r2 = internal(rest)
        if r2 is None: return "S", p1, q1
    return "U", p1, rest


def eva_to_slot(w):
    """SlotAlphabet.fromEva on one word (readable EVA letters only). None if unreadable."""
    if not re.fullmatch(r"[a-z]+", w): return None
    for a, b in (("ckh", "K"), ("cfh", "F"), ("cth", "T"), ("cph", "P"), ("ch", "C"), ("sh", "S"), ("c", "0"), ("h", "0"),
                 ("eee", "B"), ("ee", "E"), ("iii", "U"), ("ii", "J")):
        w = w.replace(a, b)
    if set(w) <= REG: return w
    return None


def stats(cnt):
    """Shares as Slots.process: tokens over readable tokens, types over readable types; verified among separable."""
    cls = {w: classify_word(w) for w in cnt}
    out = {"N": sum(cnt.values()), "T": len(cnt), "tok": Counter(), "typ": Counter(), "ver_typ": 0, "ver_tok": 0}
    for w, (k, p1, p2) in cls.items():
        out["tok"][k] += cnt[w]; out["typ"][k] += 1
        if k == "S" and min(cnt.get(p1, 0), cnt.get(p2, 0)) >= cnt[w]:
            out["ver_typ"] += 1; out["ver_tok"] += cnt[w]
    out["tok"], out["typ"] = dict(out["tok"]), dict(out["typ"])
    for k in "RSU": out["tok"].setdefault(k, 0); out["typ"].setdefault(k, 0)
    out["share"] = {m: {k: 100 * out[m][k] / out["N" if m == "tok" else "T"] for k in "RSU"} for m in ("tok", "typ")}
    out["ver_share_typ"] = 100 * out["ver_typ"] / max(1, out["typ"]["S"])
    out["ver_share_tok"] = 100 * out["ver_tok"] / max(1, out["tok"]["S"])
    out["unstructured_top"] = [(w, cnt[w]) for w in sorted((w for w, c in cls.items() if c[0] == "U"), key=lambda w: -cnt[w])[:10]]
    return out


def clean_units(units):
    return "".join(u for u in units if u != "!").replace("%", "?")


def locus_tokens(text, only_dot=False):
    """Token strings of a locus text (V.tokens); only_dot merges across ',' (uncertain space) separators."""
    toks, seps, _, _ = V.tokens(text)
    out = []
    for t, s in zip(toks, seps):
        w = clean_units(t)
        if only_dot and s == "," and out: out[-1] += w
        else: out.append(w)
    return out


def read_conc(path, kind):
    """';c' lines of his 1.5 file -> tokens (Slot alphabet for kind 'slot', EVA for 'eva'), unreadable counted."""
    cnt, nraw = Counter(), 0
    for raw in open(path, encoding="latin-1"):
        m = re.match(r"<f\w+\.\w+,[^;>]*;c>\s*(.*)", raw.rstrip("\n"))
        if not m: continue
        for w in locus_tokens(m[1]):
            if not w: continue
            nraw += 1
            if kind == "slot": s = w if set(w) <= REG else None
            else: s = eva_to_slot(w)
            if s: cnt[s] += 1
    return cnt, nraw


def read_ivtff(path, only_dot=False, para_only=False):
    """Native EVA IVTFF 2.0 file -> {lang: Counter of Slot tokens}, n raw tokens per lang, and a flat token list."""
    meta, loci = {}, []
    for raw in open(path, encoding="utf-8"):
        h = HEAD_RE.match(raw)
        if h: meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); continue
        m = LOCUS.match(raw.rstrip("\n"))
        if m: loci.append(dict(page=m[1], ltype=m[4], raw=m[5]))
    per, raw_n, flat = {"A": Counter(), "B": Counter(), "all": Counter()}, Counter(), []
    for l in loci:
        if para_only and not l["ltype"].startswith("P"): continue
        lg = meta.get(l["page"], {}).get("L")
        for w in locus_tokens(l["raw"], only_dot):
            if not w: continue
            raw_n["all"] += 1; raw_n[lg] += 1
            s = eva_to_slot(w)
            if s:
                per["all"][s] += 1; flat.append(s)
                if lg in ("A", "B"): per[lg][s] += 1
    return per, raw_n, flat


def fmt_row(name, s, nraw=None):
    sh = s["share"]
    return (f"| {name} | {s['N']:,} | {s['T']:,} | {sh['tok']['R']:.1f} | {sh['tok']['S']:.1f} | {sh['tok']['U']:.1f} | "
            f"{sh['typ']['R']:.1f} | {sh['typ']['S']:.1f} | {sh['typ']['U']:.1f} | {s['ver_share_typ']:.1f} |")


HEAD = ("| Text | Tokens | Types | Reg tok % | Sep tok % | Uns tok % | Reg typ % | Sep typ % | Uns typ % | Verified sep typ % |\n"
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")


def moves(s):
    return {"Reg tokens": s["share"]["tok"]["R"] - PUB["tok"]["R"], "Reg types": s["share"]["typ"]["R"] - PUB["typ"]["R"],
            "Sep tokens": s["share"]["tok"]["S"] - PUB["tok"]["S"], "Sep types": s["share"]["typ"]["S"] - PUB["typ"]["S"]}


def main():
    repo, dl, out = Path(sys.argv[1]), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    out.mkdir(parents=True, exist_ok=True)
    md, js = [], {}
    P = lambda *a: (md.append(" ".join(str(x) for x in a)), print(*a, flush=True))

    P("# T463 results: Zattera's slot grammar on his concordance, ZL3b and GC2a\n")
    P("Rules, controls and decision rule: `plan.md`. Grammar read from v4j tag Checkpoint2022.11.19, reimplemented here.\n")

    # ---- controls
    P("## Controls\n")
    c_slot, n_slot = read_conc(dl / CONC_DIR / "Interlinear_slot_ivtff_1.5.txt", "slot")
    c_eva, n_eva = read_conc(dl / CONC_DIR / "Interlinear_ivtff_1.5.txt", "eva")
    s1 = stats(c_slot)
    P("### Control 1: classifier on his concordance (Slot file, `;c` lines)\n")
    P(HEAD); P(fmt_row("Mine, his concordance", s1))
    P("| Published (note 005) | 31,317 | 5,105 | 86.6 | 10.4 | 3.0 | 51.3 | 37.1 | 11.7 | 68.3 |\n")
    P("| | Reg tok | Sep tok | Uns tok | Reg typ | Sep typ | Uns typ |\n|---|---:|---:|---:|---:|---:|---:|")
    P("| Mine | " + " | ".join(f"{s1[m][k]:,}" for m in ("tok", "typ") for k in "RSU") + " |")
    P("| Published | " + " | ".join(f"{PUB_N[m][k]:,}" for m in ("tok", "typ") for k in "RSU") + " |\n")
    dev1 = max(abs(s1["share"][m][k] - PUB[m][k]) for m in ("tok", "typ") for k in "RSU")
    ok1 = dev1 <= 1.0
    exact = s1["N"] == PUB_N["N"] and s1["T"] == PUB_N["T"] and all(s1[m][k] == PUB_N[m][k] for m in ("tok", "typ") for k in "RSU")
    P(f"Largest deviation from published: {dev1:.2f} points. Verified separable types: {s1['ver_typ']:,} of {s1['typ']['S']:,} "
      f"({s1['ver_share_typ']:.1f}%); his note says both 75.2% (of a count, 2,219, that exceeds the 1,892 separable types) and 68.3%.")
    P(f"Counts equal to his in all eight cells: {exact}.")
    P(f"**Control 1: {'pass' if ok1 else 'FAIL'}**\n")

    miss, extra = (c_slot - c_eva), (c_eva - c_slot)
    ok2 = not miss and not extra
    P("### Control 2: converter (EVA file `;c` lines through my EVA to Slot, against his Slot file)\n")
    P(f"Readable tokens: Slot file {sum(c_slot.values()):,}, mine from EVA {sum(c_eva.values()):,}; token strings in one only: "
      f"{sum(miss.values()):,} / {sum(extra.values()):,}. Examples: {list(miss.items())[:5]} / {list(extra.items())[:5]}")
    P(f"**Control 2: {'pass' if ok2 else 'FAIL'}**\n")

    rnd = random.Random(4630)
    drops = []
    for _ in range(20):
        sh = Counter()
        for w, n in c_slot.items():
            for _ in range(n):
                u = list(w); rnd.shuffle(u); sh["".join(u)] += 1
        drops.append(stats(sh)["share"]["tok"]["R"])
    fall = s1["share"]["tok"]["R"] - sum(drops) / len(drops)
    ok3 = fall >= 30
    P("### Control 3: floor (glyph units shuffled inside each concordance token, 20 seeded reps)\n")
    P(f"Regular token share {sum(drops)/len(drops):.1f}% (range {min(drops):.1f}-{max(drops):.1f}) against {s1['share']['tok']['R']:.1f}%; fall {fall:.1f} points.")
    P(f"**Control 3: {'pass' if ok3 else 'FAIL'}**\n")
    js["controls"] = {"c1": ok1, "c2": ok2, "c3": ok3, "dev1": dev1, "stats_conc": s1, "shuffle_regular_tok": drops}
    if not (ok1 and ok2 and ok3):
        P("## Verdict: control-failed. ZL3b and GC2a not scored.")
        (out / "t463_slots.md").write_text("\n".join(md) + "\n"); (out / "t463_slots.json").write_text(json.dumps(js, indent=1, default=list))
        return

    # ---- test files
    gc_eva = Path("/tmp/t463_gc_eva.txt")
    table = json.loads((Path(__file__).resolve().parent.parent / "results/t442/t442b_tables.json").read_text())["GC"]
    V.render(dl / "ivtff/GC2a-n.txt", table, gc_eva)
    files = {"ZL3b": dl / "ivtff/ZL3b-n.txt", "GC2a": gc_eva, "IT2a": dl / "ivtff/IT2a-n.txt"}
    # page language is ZL's for every file (same page ids)
    res, flats = {}, {}
    P("## Scores\n")
    for name, path in files.items():
        per, raw_n, flat = read_ivtff(path); flats[name] = flat
        res[name] = {lg: stats(per[lg]) for lg in ("all", "A", "B") if per[lg]}
        res[name]["raw"] = dict(raw_n)
        P(f"- {name}: {raw_n['all']:,} tokens split, {sum(per['all'].values()):,} readable ({100*sum(per['all'].values())/raw_n['all']:.1f}%); "
          f"A {sum(per['A'].values()):,}, B {sum(per['B'].values()):,} readable")
    P("")
    P("### Shares, whole text and by Currier language\n")
    P(HEAD)
    P("| Published, concordance | 31,317 | 5,105 | 86.6 | 10.4 | 3.0 | 51.3 | 37.1 | 11.7 | 68.3 |")
    P(fmt_row("His concordance, mine", s1))
    for name in files:
        for lg in ("all", "A", "B"):
            if lg in res[name]: P(fmt_row(f"{name} {lg if lg != 'all' else 'all'}", res[name][lg]))
    P("")
    P("### Move from the published shares, points (rule rows: ZL3b all and GC2a all)\n")
    P("| Text | Reg tokens | Reg types | Sep tokens | Sep types | Largest |\n|---|---:|---:|---:|---:|---:|")
    verdicts = {}
    for name in files:
        for lg in ("all", "A", "B"):
            if lg not in res[name]: continue
            m = moves(res[name][lg]); big = max(abs(v) for v in m.values())
            if lg == "all": verdicts[name] = big
            P(f"| {name} {lg} | " + " | ".join(f"{v:+.1f}" for v in m.values()) + f" | {big:.1f} |")
    P("")
    rule = [verdicts["ZL3b"], verdicts["GC2a"]]
    verdict = "holds" if max(rule) <= 5 else "falsified" if max(rule) > 10 else "undecided"
    P(f"Rule: holds if every move <= 5 in both files; falsified if any move > 10 in either; else undecided. "
      f"Largest move ZL3b {rule[0]:.1f}, GC2a {rule[1]:.1f}. **Verdict on the rule: {verdict}.**\n")
    js["verdict"] = verdict; js["res"] = res

    # ---- exploratory
    P("## Exploratory (chosen after seeing the table; not in the rule)\n")
    P("### Size-matched: random subsample of tokens to the concordance's 31,317, 20 reps, mean (range)\n")
    P("| Text | Reg tok % | Sep tok % | Reg typ % | Sep typ % |\n|---|---:|---:|---:|---:|")
    rs = random.Random(4631)
    for name, flat in flats.items():
        v = {"tok": {"R": [], "S": []}, "typ": {"R": [], "S": []}}
        for _ in range(20):
            s = stats(Counter(rs.sample(flat, PUB_N["N"])))
            for m in v:
                for k in "RS": v[m][k].append(s["share"][m][k])
        P(f"| {name} | " + " | ".join(f"{sum(v[m][k])/20:.1f} ({min(v[m][k]):.1f}-{max(v[m][k]):.1f})" for m in ("tok", "typ") for k in "RS") + " |")
    P("")
    P("### Split at '.' only (uncertain spaces ',' do not split), and paragraph loci only\n")
    P(HEAD)
    for name in ("ZL3b", "GC2a", "IT2a"):
        per, _, _ = read_ivtff(files[name], only_dot=True); P(fmt_row(f"{name} dot-only", stats(per["all"])))
        per, _, _ = read_ivtff(files[name], para_only=True); P(fmt_row(f"{name} paragraphs only", stats(per["all"])))
    P("")
    P("### Commonest unstructured tokens (Slot alphabet, count)\n")
    for name in ("ZL3b", "GC2a"):
        P(f"- {name}: {res[name]['all']['unstructured_top']}")
    P(f"- His concordance: {s1['unstructured_top']}")
    P("")
    (out / "t463_slots.md").write_text("\n".join(md) + "\n")
    (out / "t463_slots.json").write_text(json.dumps(js, indent=1, default=list))


if __name__ == "__main__":
    main()
