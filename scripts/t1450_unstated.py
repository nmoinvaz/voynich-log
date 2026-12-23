#!/usr/bin/env python3
"""Effect of each parsing convention, reverted one at a time from the reviewed one (exploratory).
Usage: t1450_unstated.py ZL_FILE"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1450_recount as t  # noqa: E402

base_spaces = t.spaces_reviewed


def k2s_in_ref(words, seps, gapline, final):
    out = base_spaces(words, seps, gapline, final)
    return out + [("ref", i) for pos, i in out if pos == "k2s" and not final
                  and seps[i - 1] != "|"]


def kp_free(words, seps, gapline, final):
    out = [x for x in base_spaces(words, seps, gapline, final) if x[0] != "kp"]
    if gapline:
        out += [("kp", i) for i in range(1, len(seps))
                if seps[i - 1] == "|" and seps[i] in (".", ",")
                and words[i] is not None and words[i + 1] is not None]
    return out


print("step,ref_n,k1m_n,k1m_or,k1s_n,k1s_or,kp_n,kp_or")
for name, alt, fn in (("reviewed", (), base_spaces), ("unread", ("unread",), base_spaces),
                      ("final", ("final",), base_spaces), ("tilde", ("tilde",), base_spaces),
                      ("k2s_in_ref", (), k2s_in_ref), ("kp_free", (), kp_free)):
    t.spaces_reviewed = fn
    sp = t.collect(t.parse_reviewed(sys.argv[1], "keep", alt), t.BASE, True)
    nonfinal = [s for s in sp if not s["final"]]
    ref = [s for s in nonfinal if s["pos"] == "ref"]
    out = [name, str(len(ref))]
    for pos in ("k1m", "k1s", "kp"):
        focal = [s for s in nonfinal if s["pos"] == pos]
        tab = t.strata(focal, ref)
        pages = sorted({s["page"] for s in focal} | {s["page"] for s in ref})
        num, den = t.per_page(tab, pages)
        out += [str(len(focal)), f"{t.ratio(sum(num), sum(den)):.2f}"]
    print(",".join(out))
