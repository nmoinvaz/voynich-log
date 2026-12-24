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
    langs[name] = dict(latin_script=C.latin_script(lines), seeds=seeds(lines, C.language_merge))
    print(name, file=sys.stderr, flush=True)
words = T.words_of("Latin")
planted = {str(s): C.counts(C.planted_latin(words, s), C.language_merge, s) for s in C.PICKS}
voynich = {k: seeds(vms[k], C.voynich_merge) for k in vms}
dealt = {k: {str(s): C.counts(vms[k], C.random_merge(C.glyphs_of(vms, k[:2]), s), s) for s in C.PICKS} for k in vms}

reach = [n for n, v in langs.items() if all(p["ok"] for p in v["seeds"].values())]
it_ok = all(p["ok"] for k in ("IT A", "IT B") for p in voynich[k].values())
ok = len(reach) >= C.MINLANG and it_ok


def row(name, rows, extra=""):
    v = list(rows.values())
    return (f"| {name} | {extra} | {v[0]['types']} | {min(p['s'] for p in v):.3f} to {max(p['s'] for p in v):.3f} "
            f"| {min(p['share'] for p in v):.2%} to {max(p['share'] for p in v):.2%} "
            f"| {sum(p['ok'] for p in v)} of {len(v)} |")


head = ["| Text | Latin script | Types | s | Removed | Seeds in range |", "|---|---|---:|---|---|---|"]
md = ["# T1781 count step: s and type removal, type counts only\n",
      f"Languages that reach 60 to 65% in every seed: **{len(reach)} of {len(langs)}** (needed {C.MINLANG}). "
      f"Of them, Latin script: {sum(langs[n]['latin_script'] for n in reach)}. IT2a A and B in range: "
      f"{'yes' if it_ok else 'no'}.\n", "## Voynich\n", *head]
md += [row(k, v) for k, v in voynich.items()]
md += [row(f"{k}, random classes", v) for k, v in dealt.items()]
md += [row("planted Latin", planted, "yes"), "\n## Languages\n", *head]
md += [row(n, v["seeds"], "yes" if v["latin_script"] else "no") for n, v in langs.items()]
C.write("count", dict(ok=ok, reach=reach, voynich=voynich, dealt=dealt, planted=planted, languages=langs), md)
print("\n".join(md[:18]))
sys.exit(0 if ok else 2)
