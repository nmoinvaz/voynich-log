"""T1781 count step: every s, from type counts alone. Computes no link value."""
import sys
import t1781_lib as C

C.self_test()
T = C.T
vms = T.L.voynich()


def seeds(lines, merge):
    return {str(s): C.counts(lines, merge, s) for s in C.PICKS}


langs = {}
for name in C.languages():
    lines = C.lines_of(name)
    every = [c for w in T.words_of(name) for c in w]
    share = C.az_share(lines)
    whole = sum("a" <= c <= "z" for c in every) / len(every)
    langs[name] = dict(az=share, az_whole=whole, deciding=share >= C.AZ_MIN, seeds=seeds(lines, C.language_merge))
    print(name, file=sys.stderr, flush=True)
words = T.words_of("Latin")
planted = {str(s): C.counts(C.planted_latin(words, s), C.language_merge, s) for s in C.PICKS}
voynich = {k: seeds(vms[k], C.voynich_merge) for k in vms}
dealt = {k: {str(s): C.counts(vms[k], C.random_merge(C.glyphs_of(vms, k[:2]), s), s) for s in C.PICKS} for k in vms}

reach = [n for n, v in langs.items() if all(p["ok"] for p in v["seeds"].values())]
it_ok = all(p["ok"] for k in ("IT A", "IT B") for p in voynich[k].values())
deciding = [n for n, v in langs.items() if v["deciding"]]
deciding_reach = [n for n in deciding if n in reach]
moved = [n for n, v in langs.items() if (v["az_whole"] >= C.AZ_MIN) != v["deciding"]]
ok = len(deciding_reach) >= C.MINLANG and it_ok


def row(name, rows, extra=""):
    v = list(rows.values())
    return (f"| {name} | {extra} | {v[0]['types']} | {min(p['s'] for p in v):.3f} to {max(p['s'] for p in v):.3f} "
            f"| {min(p['share'] for p in v):.2%} to {max(p['share'] for p in v):.2%} "
            f"| {sum(p['ok'] for p in v)} of {len(v)} |")


head = ["| Text | Letters a to z | Types | s | Removed | Seeds in range |", "|---|---:|---:|---|---|---|"]
md = ["# T1781 count step: deciding languages, s and type removal, from letter and type counts only\n",
      f"Deciding languages (at least 90% a to z): **{len(deciding)} of {len(langs)}**. Of them, reaching 60 to 65% in "
      f"every seed: **{len(deciding_reach)}** (needed {C.MINLANG}). All languages reaching it: {len(reach)}. "
      f"IT2a A and B in range: {'yes' if it_ok else 'no'}. Languages whose side of 90% would differ on the whole "
      f"text instead of its first 11,000 tokens: {', '.join(moved) or 'none'}.\n",
      f"Deciding: {', '.join(deciding)}.\n",
      f"Not deciding: {', '.join(n for n in langs if n not in deciding)}.\n", "## Voynich\n", *head]
md += [row(k, v) for k, v in voynich.items()]
md += [row(f"{k}, random classes", v) for k, v in dealt.items()]
md += [row("planted Latin", planted), "\n## Languages\n", *head]
md += [row(n, v["seeds"], f"{v['az']:.1%}") for n, v in langs.items()]
C.write("count", dict(ok=ok, reach=reach, deciding=deciding, voynich=voynich, dealt=dealt, planted=planted,
                      languages=langs), md)
print("\n".join(md[:20]))
sys.exit(0 if ok else 2)
