"""T1133: independent recount of T463's slot-grammar shares. Standard library only.
Usage: t1133_recount.py DL OUT CONV   (CONV: apriori | reviewed)
Plan: results/t1133/plan.md. Writes OUT/counts_CONV.json, controls_CONV.md."""
import sys, re, json, random
from collections import Counter
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

DL, OUT, CONV = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
# conventions for unstated steps; 'reviewed' overrides are set after reading the reviewed code (see README)
CFG = {"tilde": "remove"}
if CONV == "reviewed":
    CFG.update(json.load(open(OUT / "reviewed_convention.json")))

SLOTS = ["qsd", "oy", "lr", "kptf", "SC", "KPTF", "eEB", "sd", "oa", "iJU", "dlrmn", "y"]
READ = set("oeEBCSyadiJUkKlrstTnqpPmfF")
CONV_ORDER = [("ckh", "K"), ("cfh", "F"), ("cth", "T"), ("cph", "P"), ("ch", "C"), ("sh", "S"),
              ("eee", "B"), ("ee", "E"), ("iii", "U"), ("ii", "J")]


def walk(s):
    """one pass over slots 0..11; returns remainder after consuming"""
    i = 0
    for sl in SLOTS:
        if i < len(s) and s[i] in sl:
            i += 1
    return i


def classify(w):
    i = walk(w)
    if i == len(w):
        return "R", None
    rest = w[i:]
    if i > 1 and len(rest) > 1 and walk(rest) == len(rest):
        return "S", (w[:i], rest)
    return "U", None


def eva_to_slot(w):
    for a, b in CONV_ORDER:
        w = w.replace(a, b)
    return w if w and set(w) <= READ else None


TAG = re.compile(r"<[^>]*>")
ALT = re.compile(r"\[([^\[\]:]*):[^\[\]]*\]")


def tokens_of(text):
    """raw locus text -> list of raw EVA-ish words (may hold '@n;' or '?')"""
    t = text
    if CFG["tilde"] == "split":
        t = t.replace("<~>", ".")
    t = t.replace("<->", ".")
    t = re.sub(r"\s+", "", TAG.sub("", t))
    prev = None
    while prev != t:
        prev = t
        t = ALT.sub(r"\1", t)
    t = t.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,]", t) if w]


LOC = re.compile(r"^<(f[^.>\s]+)\.([^,>\s]+),([^>\s]*)>\s*(.*)$")
HDR = re.compile(r"^<(f[^.>\s]+)>\s*<!(.*)>")


def read_ivtff(path):
    lang, loci = {}, []
    for ln in open(path, encoding="utf-8").read().split("\n"):
        if not ln or ln[0] == "#":
            continue
        m = HDR.match(ln)
        if m:
            h = re.search(r"\$L=(\S)", m.group(2))
            lang[m.group(1)] = h.group(1) if h else None
            continue
        m = LOC.match(ln)
        if m:
            loci.append((m.group(1), m.group(2), m.group(3), m.group(4), ln))
    return lang, loci


def gc_to_eva(w, table):
    out = []
    for ch in w:
        e = table.get(ch)
        if e is None or e == "?":
            return None
        out.append(e)
    return "".join(out)


def stats(toks, scope=None):
    """toks: list of readable Slot tokens. scope: counter for verification (default own)."""
    cnt = Counter(toks)
    scope = scope if scope is not None else cnt
    tt = Counter(); ty = Counter(); ver = [0, 0]
    for w, n in cnt.items():
        k, parts = classify(w)
        tt[k] += n; ty[k] += 1
        if k == "S":
            ver[0] += 1
            if min(scope[parts[0]], scope[parts[1]]) >= n:
                ver[1] += 1
    return {"tokens": sum(cnt.values()), "types": len(cnt),
            "tok": {k: tt[k] for k in "RSU"}, "typ": {k: ty[k] for k in "RSU"}, "sep_typ": ver[0], "ver_sep_typ": ver[1]}


def pct(a, b):
    return str((Decimal(a) * 100 / Decimal(b)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)) if b else "n/a"


def read_conc(path, kind):
    out, raw = [], 0
    for ln in open(path, encoding="utf-8").read().split("\n"):
        if ";c>" not in ln.split("\t")[0]:
            continue
        text = ln.split("\t", 1)[1] if "\t" in ln else ""
        for w in tokens_of(text):
            raw += 1
            s = (w if set(w) <= READ else None) if kind == "slot" else eva_to_slot(w.replace("!", ""))
            if s:
                out.append(s)
    return out, raw


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    md, res = [], {"conv": CONV, "cfg": CFG}
    P = md.append
    cdir = DL / "t463_v4j/eclipse/io.github.mzattera.v4j/src/main/resources/Transcriptions"
    # controls
    c_slot, _ = read_conc(cdir / "Interlinear_slot_ivtff_1.5.txt", "slot")
    c_eva, _ = read_conc(cdir / "Interlinear_ivtff_1.5.txt", "eva")
    s1 = stats(c_slot)
    pub = {"tok": {"R": 27114, "S": 3249, "U": 954}, "typ": {"R": 2617, "S": 1892, "U": 596}}
    c1 = s1["tok"] == pub["tok"] and s1["typ"] == pub["typ"]
    c2 = Counter(c_slot) == Counter(c_eva)
    miss = list((Counter(c_slot) - Counter(c_eva)).items())[:5]; extra = list((Counter(c_eva) - Counter(c_slot)).items())[:5]
    rng = random.Random(1133)
    sh = []
    for _ in range(20):
        t2 = []
        for w in c_slot:
            u = list(w); rng.shuffle(u); t2.append("".join(u))
        s = stats(t2)
        sh.append(s["tok"]["R"] * 100 / s["tokens"])
    c3 = (86.6 - sum(sh) / len(sh)) >= 30
    P(f"# T1133 controls ({CONV})\n")
    P(f"C1 tokens {s1['tokens']} types {s1['types']}: tok {s1['tok']} typ {s1['typ']} vs published {pub}: {'pass' if c1 else 'FAIL'}")
    P(f"C2 Slot-file tokens {len(c_slot)}, from EVA {len(c_eva)}; multiset equal: {c2}; only in slot {miss}; only in eva {extra}: {'pass' if c2 else 'FAIL'}")
    P(f"C3 shuffled regular token share mean {sum(sh)/len(sh):.1f} (min {min(sh):.1f}, max {max(sh):.1f}) vs 86.6: {'pass' if c3 else 'FAIL'}")
    res["controls"] = {"c1": c1, "c2": c2, "c3": c3, "c1_stats": s1, "c3_mean": sum(sh) / len(sh)}
    if not (c1 and c2):
        P("\ncontrol-failed: ZL3b and GC2a not scored")
        (OUT / f"controls_{CONV}.md").write_text("\n".join(md) + "\n"); json.dump(res, open(OUT / f"counts_{CONV}.json", "w"), indent=1)
        return
    # texts
    zl_lang, zl_loci = read_ivtff(DL / "ivtff/ZL3b-n.txt")
    gc_lang, gc_loci = read_ivtff(DL / "ivtff/GC2a-n.txt")
    table = json.load(open(Path(sys.argv[0]).resolve().parent.parent / "results/t442/t442b_tables.json"))["GC"]
    lang = zl_lang
    P(f"\nZL3b loci {len(zl_loci)}, headers {len(zl_lang)}; GC2a loci {len(gc_loci)}, headers {len(gc_lang)}")
    P("pages in GC loci without ZL header: " + str(sorted({p for p, *_ in gc_loci if p not in lang})[:10]))
    P("pages with $L differing between ZL and GC headers: " + str(sorted(p for p in gc_lang if p in zl_lang and gc_lang[p] != zl_lang[p])[:10]))
    rows = {}
    for name, loci in (("ZL3b", zl_loci), ("GC2a", gc_loci)):
        split = 0; sets = {"all": [], "A": [], "B": []}
        for page, n, typ, text, ln in loci:
            for w in tokens_of(text):
                split += 1
                if "@" in w:
                    s = None
                elif name == "ZL3b":
                    s = eva_to_slot(w)
                else:
                    e = gc_to_eva(w, table)
                    s = eva_to_slot(e) if e else None
                if not s:
                    continue
                sets["all"].append(s)
                L = lang.get(page)
                if L in ("A", "B"):
                    sets[L].append(s)
        for k, v in sets.items():
            st = stats(v)
            if k != "all":
                st["ver_sep_typ_fullscope"] = stats(v, Counter(sets["all"]))["ver_sep_typ"]
            rows[f"{name} {k}"] = st
        rows[f"{name} all"]["split_tokens"] = split
    res["rows"] = rows
    P("\n| Row | Tokens | Types | Reg tok % | Sep tok % | Uns tok % | Reg typ % | Sep typ % | Uns typ % | Ver sep typ % |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for k, s in rows.items():
        P(f"| {k} | {s['tokens']:,} | {s['types']:,} | " + " | ".join(pct(s['tok'][c], s['tokens']) for c in "RSU") + " | " +
          " | ".join(pct(s['typ'][c], s['types']) for c in "RSU") + f" | {pct(s['ver_sep_typ'], s['sep_typ'])} |")
    for nm in ("ZL3b", "GC2a"):
        s = rows[nm + " all"]
        P(f"{nm}: split tokens {s['split_tokens']:,}, readable {s['tokens']:,} ({pct(s['tokens'], s['split_tokens'])}%)")
    (OUT / f"controls_{CONV}.md").write_text("\n".join(md) + "\n")
    json.dump(res, open(OUT / f"counts_{CONV}.json", "w"), indent=1, sort_keys=True)
    print("\n".join(md))


main()
