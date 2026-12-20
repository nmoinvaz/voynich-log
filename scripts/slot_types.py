"""Which kind of writing system has word structure like the Voynich's?

Six key-free measures per text (units = words, or syllable blocks for Korean):
pair-order agreement (share of within-word symbol pairs agreeing with one best order), place info
(share of a symbol's information given by its position), two-way pairs, next-symbol bits,
symbols per unit, top-5 share. Symbols under 0.5% are left out of the pair order.
Rule fixed before running: tolerance per measure = 15% of the spread across references; a
reference agrees if it lies within the Voynich A-B range widened by that tolerance. Match = 6 of 6,
near = 5. Positive control: the Timm generator (built to imitate the Voynich) must reach >= 5,
else the rule is too strict and no verdict is drawn.
Usage: slot_types.py REPO BIBLES WORK DL
"""
import html
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import chord_order as co  # noqa: E402
import datatypes_screen as ds  # noqa: E402
import neume_test as nt  # noqa: E402
import repeat_screen as rs  # noqa: E402
import song_check as sc  # noqa: E402

CAP = 20_000


def bible(name, norm="NFC"):
    raw = (rs.BIBLES / f"{name}.xml").read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        cur = []
        for ch in unicodedata.normalize(norm, html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in "LM":
                cur.append(ch)
            elif cur:
                words.append(cur); cur = []
        if cur:
            words.append(cur)
        if len(words) >= CAP * 3:
            break
    return words


def korean_blocks():
    out = []
    for w in bible("Korean"):
        for ch in w:
            if "\uac00" <= ch <= "\ud7a3":
                out.append(list(unicodedata.normalize("NFD", ch)))
    return out


def roman(seed=0):
    r = random.Random(seed); vals = list(range(1, 1001)); wts = [1 / n for n in vals]
    table = [(1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"),
             (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iiij"), (1, "i")]
    out = []
    for n in r.choices(vals, wts, k=CAP):
        s = ""
        for v, t in table:
            while n >= v:
                s += t; n -= v
        out.append(list(s[:-1] + "j" if s.endswith("i") and len(s) > 1 else s))  # medieval final j
    return out


def keep_common(words, share=0.005):
    c = Counter(s for w in words for s in w); n = sum(c.values())
    keep = {s for s, v in c.items() if v / n >= share}
    return [[s for s in w if s in keep] for w in words]


def measures(words):
    words = [w for w in words if w][:CAP]
    p = nt.prints(words)
    agree, _ = co.agreement(keep_common(words))
    return {"pair order": agree, "place info": p["place info"], "two-way pairs": p["two-way pairs"],
            "next-symbol bits": p["next-sign bits"], "symbols per unit": p["signs per word"],
            "top-5 share": p["top-5 share"]}


if __name__ == "__main__":
    repo = Path(sys.argv[1]); ds.DL = Path(sys.argv[4])
    vy = rs.voynich_by_language()
    timm = [sc.TOK.findall(w) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt")
            if not l.startswith("#") for w in l.split()]
    refs = {
        "Latin (inflected)": bible("Latin"), "Italian": bible("Italian"), "German": bible("German"),
        "Turkish (suffix chains)": bible("Turkish"), "Finnish (suffix chains)": bible("Finnish"),
        "Hungarian (suffix chains)": bible("Hungarian"),
        "Hindi (vowel signs)": bible("Hindi"), "Hebrew (final letter forms)": [[c for c in w if unicodedata.category(c)[0] == "L"] for w in bible("Hebrew", "NFD")],
        "Vietnamese (one syllable per word)": bible("Vietnamese", "NFD"),
        "Korean syllable blocks (initial-vowel-final)": korean_blocks(),
        "Korean words": [list(unicodedata.normalize("NFD", "".join(w))) for w in bible("Korean")],
        "Roman numerals, medieval": roman(),
        "Chant notes per sung word": sc.melody_words(ds.chants(), "word"),
        "Timm generator (positive control)": timm,
    }
    vm = {L: measures([sc.TOK.findall(w) for w in vy[L]]) for L in "AB"}
    rm = {}
    for name, words in refs.items():
        rm[name] = measures(words); print(f"done {name}", file=sys.stderr, flush=True)
    keys = list(vm["A"])
    fmt = lambda k, v: f"{v:.2f}" if k in ("next-symbol bits", "symbols per unit") else f"{v:.0%}"
    print("| Text | " + " | ".join(keys) + " | Agrees |\n|---|" + "---:|" * (len(keys) + 1))
    for L in "AB":
        print(f"| **Voynich {L}** | " + " | ".join(f"**{fmt(k, vm[L][k])}**" for k in keys) + " | |")
    tol = {k: 0.15 * (max(m[k] for m in rm.values()) - min(m[k] for m in rm.values())) for k in keys}
    lo = {k: min(vm["A"][k], vm["B"][k]) - tol[k] for k in keys}
    hi = {k: max(vm["A"][k], vm["B"][k]) + tol[k] for k in keys}
    agrees = {}
    for name, m in sorted(rm.items(), key=lambda x: -sum(lo[k] <= x[1][k] <= hi[k] for k in keys)):
        ok = [k for k in keys if lo[k] <= m[k] <= hi[k]]; agrees[name] = len(ok)
        print(f"| {name} | " + " | ".join(fmt(k, m[k]) + ("" if k in ok else " ✗") for k in keys) + f" | {len(ok)}/6 |")
    t = agrees["Timm generator (positive control)"]
    print(f"\npositive control: Timm agrees on {t}/6 -> {'rule usable' if t >= 5 else 'rule too strict, no verdict'}")
    if t >= 5:
        for name, k in agrees.items():
            if name.startswith("Timm"): continue
            if k >= 5:
                print(f"{'match' if k == 6 else 'near'}: {name} ({k}/6)")
        print("no real writing system reaches 5/6" if all(k < 5 for n, k in agrees.items() if not n.startswith("Timm")) else "")
